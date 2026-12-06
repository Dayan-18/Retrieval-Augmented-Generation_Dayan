"""Sincroniza únicamente los archivos de ejecución con un Space existente."""

import os
from pathlib import Path

from huggingface_hub import HfApi

root = Path(__file__).resolve().parents[1]
space_id = os.environ.get("HF_SPACE_ID", "").strip()
token = os.environ.get("HF_TOKEN", "").strip()
if not token or len(space_id.split("/")) != 2 or not all(space_id.split("/")):
    raise SystemExit("Configura HF_TOKEN como secreto y HF_SPACE_ID como variable usuario/space.")

api = HfApi(token=token)
# El usuario crea previamente el Space público con SDK Docker.
api.repo_info(repo_id=space_id, repo_type="space")
api.upload_folder(
    repo_id=space_id,
    repo_type="space",
    folder_path=str(root),
    allow_patterns=[
        "README.md", "Dockerfile", ".dockerignore", "requirements*.txt",
        "app.py", "rag.py", "generation.py", "data/*.md", "static/index.html", "LICENSE",
    ],
    # Elimina solo archivos de ejecución que se hayan retirado del repositorio local.
    delete_patterns=["data/*.md", "static/*"],
    commit_message="Deploy CampusRAG from GitHub Actions",
)
print(f"Archivos enviados: https://huggingface.co/spaces/{space_id}")
print("Espera a que el estado del Space cambie de Building a Running y prueba una consulta.")
