import json
import pandas as pd
from app.config import GEMINI_API_KEY, GEMINI_MODEL

def create_insight(question: str, sql: str, df: pd.DataFrame) -> str:
    if df.empty:
        return "The query ran successfully but returned no rows. Try broadening the filters."
    profile = {
        "row_count": len(df),
        "columns": list(df.columns),
        "sample_rows": df.head(8).to_dict(orient="records"),
    }
    numeric = df.select_dtypes(include="number")
    if not numeric.empty:
        profile["numeric_summary"] = numeric.describe().round(2).to_dict()
    if GEMINI_API_KEY:
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
            from langchain_core.messages import HumanMessage
            llm = ChatGoogleGenerativeAI(
                model=GEMINI_MODEL, google_api_key=GEMINI_API_KEY,
                temperature=0.2, max_output_tokens=500
            )
            prompt = (
                "Explain only what is supported by these query results. Do not invent causes. "
                "Mention limitations and be concise.\n"
                f"Question: {question}\nSQL: {sql}\n"
                f"Result profile: {json.dumps(profile, default=str)}"
            )
            answer = llm.invoke([HumanMessage(content=prompt)]).content
            return answer if isinstance(answer, str) else str(answer)
        except Exception as exc:
            note = f" AI explanation unavailable ({type(exc).__name__})."
    else:
        note = " Add GEMINI_API_KEY to enable AI explanations."
    summary = [f"The query returned {len(df)} row(s)."]
    for col in numeric.columns[:3]:
        summary.append(f"{col} ranges from {numeric[col].min():,.2f} to {numeric[col].max():,.2f}.")
    return " ".join(summary) + note

def suggest_chart(df: pd.DataFrame):
    if df.empty or len(df.columns) < 2:
        return None
    numeric = list(df.select_dtypes(include="number").columns)
    if not numeric:
        return None
    categorical = [c for c in df.columns if c not in numeric]
    x = categorical[0] if categorical else df.columns[0]
    y = numeric[0]
    return {"type": "bar" if len(df) <= 30 else "line", "x": x, "y": y, "title": f"{y} by {x}"}
