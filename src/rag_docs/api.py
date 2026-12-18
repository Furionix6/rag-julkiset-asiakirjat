from functools import lru_cache

from fastapi import FastAPI
from pydantic import BaseModel, Field

from .answer import answer
from .config import Settings
from .store import VectorStore

app = FastAPI(title="rag-julkiset-asiakirjat")


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=1000)
    k: int = Field(default=5, ge=1, le=20)


@lru_cache
def _state() -> tuple[Settings, VectorStore]:
    settings = Settings.from_env()
    return settings, VectorStore.load(settings.index_dir)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/ask")
def ask(q: Question) -> dict:
    settings, store = _state()
    return answer(q.question, store, settings, q.k)
