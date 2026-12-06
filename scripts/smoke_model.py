"""Prueba real del LLM; descarga pesos. Ejecutar desde la raíz del repositorio."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient
from app import app


with TestClient(app) as client:
    response = client.post("/api/ask", json={"question": "¿Cuántos días dura el préstamo de libros?"})
    response.raise_for_status()
    result = response.json()
    assert result["generated"] is True
    assert result["sources"][0]["file"] == "biblioteca.md"
    assert result["answer"].strip()
    # Comprobación limitada del hecho central; no certifica toda la salida del LLM.
    assert "siete" in result["answer"].lower() or "7" in result["answer"], result["answer"]
    import json
    print(json.dumps(result, ensure_ascii=False, indent=2))
