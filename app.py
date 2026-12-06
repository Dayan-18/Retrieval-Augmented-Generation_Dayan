"""Aplicación web y API de CampusRAG."""

import logging
from threading import Lock
from time import perf_counter

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from generation import MODEL_ID, get_generator
from rag import NO_EVIDENCE, ROOT, Retriever, build_messages, clean_question

app = FastAPI(title="CampusRAG", version="1.0.0")
retriever = Retriever()
generation_lock = Lock()
logger = logging.getLogger(__name__)


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500)


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(ROOT / "static" / "index.html")


@app.get("/health")
def health():
    # Liveness de la API; no descarga ni comprueba los pesos del modelo.
    return {"status": "ok", "chunks": len(retriever.chunks), "model": MODEL_ID}


@app.post("/api/ask")
def ask(payload: Question):
    started = perf_counter()
    question = clean_question(payload.question)
    if len(question) < 3:
        raise HTTPException(422, "Escribe una pregunta de al menos tres caracteres.")
    hits = retriever.search(question)
    if not hits:
        return {"answer": NO_EVIDENCE, "sources": [], "generated": False, "seconds": round(perf_counter() - started, 2)}
    if not generation_lock.acquire(blocking=False):
        raise HTTPException(429, "El modelo está atendiendo otra consulta. Inténtalo nuevamente en unos segundos.")
    try:
        answer = get_generator().generate(build_messages(question, hits))
        if not answer:
            raise RuntimeError("El modelo devolvió una respuesta vacía.")
    except Exception:
        logger.exception("No se pudo generar la respuesta")
        raise HTTPException(503, "No se pudo cargar o ejecutar el modelo. Revisa la conexión y los registros del servidor.") from None
    finally:
        generation_lock.release()
    return {
        "answer": answer,
        "generated": True,
        "seconds": round(perf_counter() - started, 2),
        "sources": [
            {"id": i, "file": hit.chunk.source, "chunk": hit.chunk.number, "score": round(hit.score, 4), "text": hit.chunk.text}
            for i, hit in enumerate(hits, 1)
        ],
    }
