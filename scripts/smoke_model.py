"""Real LLM smoke test; downloads weights. Run from the repository root."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient
from app import app


with TestClient(app) as client:
    response = client.post("/api/ask", json={"question": "How many days can I borrow library books?"})
    response.raise_for_status()
    result = response.json()
    assert result["generated"] is True
    assert result["sources"][0]["file"] == "library.md"
    assert result["answer"].strip()
    # Limited check of the key fact; does not validate the entire model output.
    assert "seven" in result["answer"].lower() or "7" in result["answer"], result["answer"]
    import json
    print(json.dumps(result, ensure_ascii=False, indent=2))
