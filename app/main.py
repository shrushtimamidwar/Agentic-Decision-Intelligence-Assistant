from fastapi import FastAPI, HTTPException
from app.models import AskRequest
from app.database import test_connection
from app.services.schema import get_database_schema
from app.services.agent import answer_question

app = FastAPI(title="Agentic Decision Intelligence Assistant", version="1.0.0")

@app.get("/health")
def health():
    try:
        test_connection()
        return {"status": "ok", "database": "connected"}
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Database connection failed: {exc}")

@app.get("/schema")
def schema():
    try:
        return {"schema": get_database_schema()}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

@app.post("/ask")
def ask(request: AskRequest):
    try:
        return answer_question(request.question)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {exc}")
