import re
from app.config import MAX_ROWS

BLOCKED = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|TRUNCATE|CREATE|GRANT|REVOKE|MERGE|CALL|COPY|DO|VACUUM|ANALYZE|REFRESH|SET|RESET)\b",
    re.IGNORECASE,
)

def validate_and_limit_sql(sql: str) -> str:
    if not sql or not sql.strip():
        raise ValueError("The model returned an empty SQL query.")
    cleaned = sql.strip()
    cleaned = re.sub(r"^```(?:sql)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned).strip()
    cleaned = re.sub(r"^SQLQuery:\s*", "", cleaned, flags=re.IGNORECASE).strip()
    query = cleaned[:-1].rstrip() if cleaned.endswith(";") else cleaned
    if ";" in query:
        raise ValueError("Only one SQL statement is allowed.")
    if not re.match(r"^(SELECT|WITH)\b", query, re.IGNORECASE):
        raise ValueError("Only SELECT and read-only CTE queries are allowed.")
    if BLOCKED.search(query):
        raise ValueError("The query contains a blocked SQL operation.")
    if "--" in query or "/*" in query or "*/" in query:
        raise ValueError("SQL comments are not permitted.")
    if not re.search(r"\bLIMIT\s+\d+\b", query, re.IGNORECASE):
        query += f" LIMIT {MAX_ROWS}"
    return query
