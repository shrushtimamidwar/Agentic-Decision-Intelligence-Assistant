from sqlalchemy import create_engine
from app.config import DATABASE_URL

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is missing. Copy .env.example to .env and configure it.")

engine = create_engine(DATABASE_URL, pool_pre_ping=True, future=True)

def test_connection():
    with engine.connect() as conn:
        return conn.exec_driver_sql("SELECT 1").scalar_one()
