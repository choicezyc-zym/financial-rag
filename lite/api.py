from functools import lru_cache
import logging
import os
from pathlib import Path
import urllib.error

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from lite.rag import Engine

app = FastAPI(title='金融研报助手')
WEB = Path(__file__).with_name('web')
app.mount('/assets', StaticFiles(directory=WEB), name='assets')


@app.get('/', include_in_schema=False)
def home():
    return FileResponse(WEB / 'index.html')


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
    if query.generate and not all(os.getenv(name) for name in ('RAG_API_KEY', 'RAG_BASE_URL', 'RAG_MODEL')):
        raise HTTPException(503, '请先在 .env 配置模型服务，或切换到本地检索。')
    try:
        return engine().answer(query.question, query.generate)
    except Exception as exc:
        logging.getLogger(__name__).error('Query failed: type=%s provider_status=%s', type(exc).__name__, exc.code if isinstance(exc, urllib.error.HTTPError) else None)
        raise HTTPException(502, 'Query failed. Check local configuration and provider availability.')
