"""
app.py — FastAPI wrapper around the Airline Customer Support pipeline.

Run inside the GitHub Codespace:

    uvicorn app:app --host 0.0.0.0 --port 8000

Exposes:
    GET  /          -> service banner
    GET  /health    -> health check
    POST /query     -> {"query": "..."} -> {query, category, response}
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from pipeline import guarded_airline_pipeline

app = FastAPI(
    title="AI-Powered Airline Customer Support API",
    version="1.0.0",
    description="POST a passenger query and receive an AI-generated answer.",
)


class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=2000, description="Passenger's question")


class QueryResponse(BaseModel):
    query:    str
    category: str
    response: str


@app.get("/")
def root():
    return {"status": "ok", "service": "airline-customer-support"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/query", response_model=QueryResponse)
def handle_query(req: QueryRequest):
    try:
        result = guarded_airline_pipeline(req.query)
        return QueryResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
