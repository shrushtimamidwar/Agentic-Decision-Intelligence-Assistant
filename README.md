# Agentic Decision Intelligence Assistant

A runnable learning project: ask business questions in plain English; the backend inspects PostgreSQL, uses LangChain + Gemini to generate SQL, validates it as read-only, executes it, profiles results with Pandas, and returns insights and chart metadata to Streamlit.

## Requirements
- Python 3.10+ (3.11 recommended)
- PostgreSQL 14+
- Gemini API key from Google AI Studio

## Windows setup
1. Create a PostgreSQL database named `decision_intelligence` in pgAdmin or psql:
   `CREATE DATABASE decision_intelligence;`
2. Open PowerShell in this project directory:
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
```
3. Edit `.env` with your PostgreSQL password and Gemini API key. Example:
   `DATABASE_URL=postgresql+psycopg2://postgres:MyPassword@localhost:5432/decision_intelligence`
4. Create demo tables and data:
```powershell
python seed_demo_data.py
```
This script drops/recreates only `customers`, `products`, and `orders`; use a disposable demo database.
5. Terminal 1 — start FastAPI:
```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
6. Terminal 2 — start Streamlit:
```powershell
.\.venv\Scripts\Activate.ps1
streamlit run streamlit_app.py
```
Open `http://localhost:8501`. API docs: `http://127.0.0.1:8000/docs`.

If PowerShell blocks venv activation:
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`

## Example questions
- What is the total revenue?
- Show monthly revenue for 2025.
- Which five products generated the highest revenue?
- Which region has the most orders?
- Show order count by status.
- What is the average order value by region?

## API
- `GET /health`
- `GET /schema`
- `POST /ask` with JSON: `{"question":"Which five products generated the highest revenue?"}`

## Architecture
1. Understand the user's question.
2. Inspect live PostgreSQL table and column metadata.
3. Ask Gemini through LangChain for one read-only PostgreSQL query.
4. Validate query shape and reject blocked operations/multiple statements.
5. Execute with SQLAlchemy.
6. Profile results with Pandas.
7. Ask Gemini for a grounded explanation; use a local fallback if the explanation call fails.
8. Return data and chart metadata; Streamlit renders the table, chart, and CSV download.

## Project layout
```text
app/
  config.py
  database.py
  main.py
  models.py
  services/
    agent.py
    insights.py
    schema.py
    sql_safety.py
seed_demo_data.py
streamlit_app.py
```

## Important security notes
This is a portfolio/learning implementation, not a production security boundary. Use a dedicated PostgreSQL user with SELECT-only grants, never expose the API publicly without authentication/rate limiting, and keep `.env` out of Git. The SQL validator is intentionally conservative but is not a substitute for database permissions or a full SQL parser.

## Resume bullets (only after testing)
- Developed a multi-step natural-language analytics agent that inspects PostgreSQL schemas, generates read-only SQL from business questions, validates queries, and executes them against relational data.
- Built FastAPI endpoints and a Streamlit dashboard to present query results, interactive charts, and AI-generated business insights for non-technical users.
- Integrated Pandas-based result profiling and configurable query row limits to support safer, data-driven business analysis.
