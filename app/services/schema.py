from sqlalchemy import inspect
from app.database import engine

def get_database_schema() -> str:
    inspector = inspect(engine)
    parts = []
    for table in inspector.get_table_names():
        columns = inspector.get_columns(table)
        col_text = ", ".join(f"{c['name']} ({c['type']})" for c in columns)
        parts.append(f"Table {table}: {col_text}")
    return "\n".join(parts) if parts else "No tables found."
