"""Stage the explicit runtime allowlist for automated Space publication."""

from pathlib import Path
import shutil
import sys

root = Path(__file__).resolve().parents[1]
destination = Path(sys.argv[1]).resolve()
destination.mkdir(parents=True, exist_ok=True)
for relative in ["README.md", "LICENSE", "requirements.txt", "requirements-base.txt",
                 "app.py", "space_app.py", "rag.py", "generation.py"]:
    shutil.copyfile(root / relative, destination / relative)
# The Gradio builder mounts requirements.txt alone under /tmp. Flatten includes
# and let the platform install its own matching gradio/spaces runtime versions.
requirements = (root / "requirements-base.txt").read_text(encoding="utf-8").splitlines()
requirements.extend(
    line for line in (root / "requirements.txt").read_text(encoding="utf-8").splitlines()
    if not line.startswith(("-r ", "gradio==", "spaces=="))
)
(destination / "requirements.txt").write_text("\n".join(requirements) + "\n", encoding="utf-8")
for folder in ["data", "static"]:
    (destination / folder).mkdir(exist_ok=True)
    for source in (root / folder).iterdir():
        if source.is_file():
            shutil.copyfile(source, destination / folder / source.name)
print(f"Staged runtime files in {destination}")
