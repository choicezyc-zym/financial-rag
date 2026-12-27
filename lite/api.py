from functools import lru_cache
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import logging
import urllib.error
from lite.rag import Engine

app = FastAPI(title='Financial RAG learning baseline')
@lru_cache
def engine():
    return Engine()

class Query(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    generate: bool = False

@app.get('/health')
def health():
    return {'status': 'ok', 'chunks': len(engine().chunks), 'facts': len(engine().facts)}

@app.post('/ask')
def ask(query: Query):
    if not query.question.strip():
        raise HTTPException(422, 'Question cannot be blank')
    try:
        return engine().answer(query.question, query.generate)
    except Exception as exc:
        logging.getLogger(__name__).error('Query failed: type=%s provider_status=%s', type(exc).__name__, exc.code if isinstance(exc, urllib.error.HTTPError) else None)
        raise HTTPException(502, 'Query failed. Check local configuration and provider availability.')
