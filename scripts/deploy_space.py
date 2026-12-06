"""Synchronize only runtime files with an existing Space."""

import os
from pathlib import Path

from huggingface_hub import HfApi

root = Path(__file__).resolve().parents[1]
space_id = os.environ.get("HF_SPACE_ID", "").strip()
token = os.environ.get("HF_TOKEN", "").strip()
if not token or len(space_id.split("/")) != 2 or not all(space_id.split("/")):
    raise SystemExit("Set HF_TOKEN as a secret and HF_SPACE_ID as a username/space variable.")

api = HfApi(token=token)
# The user creates the public Docker Space before deployment.
api.repo_info(repo_id=space_id, repo_type="space")
api.upload_folder(
    repo_id=space_id,
    repo_type="space",
    folder_path=str(root),
    allow_patterns=[
        "README.md", "Dockerfile", ".dockerignore", "requirements*.txt",
        "app.py", "rag.py", "generation.py", "data/*.md", "static/index.html", "LICENSE",
    ],
    # Delete only runtime files that have been removed from the local repository.
    delete_patterns=["data/*.md", "static/*"],
    commit_message="Deploy CampusRAG from GitHub Actions",
)
print(f"Files uploaded: https://huggingface.co/spaces/{space_id}")
print("Wait for the Space to change from Building to Running, then test a question.")
