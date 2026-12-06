from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class SpaceStagingTests(unittest.TestCase):
    def test_publication_includes_runtime_files_without_cache_or_git_history(self):
        with tempfile.TemporaryDirectory() as folder:
            subprocess.run([sys.executable, str(ROOT / "scripts/prepare_space.py"), folder], check=True, capture_output=True)
            files = {str(path.relative_to(folder)).replace("\\", "/") for path in Path(folder).rglob("*") if path.is_file()}
            self.assertIn("space_app.py", files)
            self.assertIn("data/library.md", files)
            self.assertIn("static/index.html", files)
            self.assertNotIn("Dockerfile", files)
            self.assertFalse(any(name.startswith((".git/", ".cache/")) for name in files))
            requirements = (Path(folder) / "requirements.txt").read_text(encoding="utf-8")
            self.assertIn("fastapi==0.123.0", requirements)
            self.assertIn("transformers==4.57.3", requirements)
            self.assertNotIn("-r ", requirements)
            self.assertNotIn("spaces==", requirements)
            self.assertNotIn("gradio==", requirements)
