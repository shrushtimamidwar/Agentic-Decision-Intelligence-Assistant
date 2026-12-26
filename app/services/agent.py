import pandas as pd
from sqlalchemy import text
from app.config import GEMINI_API_KEY, GEMINI_MODEL, MAX_ROWS
from app.database import engine
from app.services.schema import get_database_schema
from app.services.sql_safety import validate_and_limit_sql
from app.services.insights import create_insight, suggest_chart

def generate_sql(question: str, schema: str) -> str:
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is missing. Add your key to .env.")
    from langchain_google_genai import ChatGoogleGenerativeAI
    from langchain_core.messages import HumanMessage, SystemMessage
    llm = ChatGoogleGenerativeAI(
        model=GEMINI_MODEL, google_api_key=GEMINI_API_KEY,
        temperature=0, max_output_tokens=800
    )
    system = (
        "Translate business questions into PostgreSQL. Return ONLY one SQL query. "
        "Generate read-only SELECT statements only; no writes, DDL, procedures, or multiple statements. "
        "Use only supplied tables and columns. Use explicit joins. Never invent schema fields. "
        f"Add LIMIT {MAX_ROWS} to detail queries. If impossible, return "
        "SELECT 'Insufficient schema information' AS message."
    )
    result = llm.invoke([SystemMessage(content=system),
                         HumanMessage(content=f"Schema:\n{schema}\n\nQuestion:\n{question}")])
    content = result.content
    return content if isinstance(content, str) else str(content)

def answer_question(question: str) -> dict:
    steps = []
    schema = get_database_schema()
    steps.append("Inspected PostgreSQL tables and columns")
    draft = generate_sql(question, schema)
    steps.append("Generated SQL with LangChain and Gemini")
    safe_sql = validate_and_limit_sql(draft)
    steps.append("Validated query as a single read-only statement")
    with engine.connect() as conn:
        result = conn.execute(text(safe_sql))
        columns = list(result.keys())
        rows = [dict(row._mapping) for row in result.fetchall()]
    df = pd.DataFrame(rows, columns=columns)
    steps.append("Executed SQL and loaded results into Pandas")
    insight = create_insight(question, safe_sql, df)
    chart = suggest_chart(df)
    steps.append("Profiled results and prepared chart metadata")
    safe_rows = df.astype(object).where(pd.notna(df), None).to_dict(orient="records")
    for row in safe_rows:
        for key, value in row.items():
            if hasattr(value, "isoformat"):
                row[key] = value.isoformat()
            elif hasattr(value, "item"):
                row[key] = value.item()
            elif value is not None and not isinstance(value, (str, int, float, bool)):
                row[key] = str(value)
    return {"question": question, "sql": safe_sql, "columns": columns,
            "rows": safe_rows, "row_count": len(safe_rows),
            "insight": insight, "chart": chart, "steps": steps}
