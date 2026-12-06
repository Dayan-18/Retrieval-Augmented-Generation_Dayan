---
title: CampusRAG
emoji: 📚
colorFrom: green
colorTo: gray
sdk: docker
app_port: 7860
license: mit
short_description: English RAG assistant with fictional documents and visible sources
---

# Retrieval-Augmented Generation_Dayan

An educational project by **Dayan-18** that implements Retrieval-Augmented Generation with Python and prepares automated deployment to Hugging Face Spaces through GitHub Actions.

The application retrieves Markdown passages using TF-IDF and cosine similarity. **Qwen2.5-0.5B-Instruct** then generates an English answer using the retrieved context. The interface displays the answer and the retrieved passages.

> Campus Demo documents are fictional and do not represent the policies of any real university. The model can make mistakes; inspect the retrieved sources to check its claims.

## Architecture

```text
data/*.md → 120-word chunks with 25-word overlap → TF-IDF index
                                                       ↓
Question → TF-IDF vector → cosine similarity → up to 2 relevant chunks
                                                       ↓
                                  context + question → Qwen → answer
                                                       ↓
                                         web interface + retrieved sources
```

The model is neither trained nor fine-tuned. TF-IDF produces sparse lexical vectors; this version does not use semantic embeddings or an external vector database.

## Run on Windows with PowerShell

Requirements: Python 3.11, Internet access for installing dependencies and downloading the model on first use, and enough memory for a 0.5B-parameter model running on CPU. As a practical starting point, reserve at least 4 GB of available RAM; actual usage depends on the environment.

```powershell
cd "C:\Users\LENOVO\Downloads\Retrieval-Augmented Generation_Dayan"
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install torch==2.9.1 --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 7860
```

Open <http://localhost:7860>. The first question downloads approximately 1 GB of weights and loads the model, which may take several minutes. Files are cached in `.cache/huggingface/`, excluded from Git. Press `Ctrl+C` to stop the server.

No generation API key is required. `HF_TOKEN` is used only by GitHub Actions to publish the Space files. Inference runs on the server hosting the application.

## Run with Docker

```bash
docker build -t campusrag .
docker run --rm -p 7860:7860 campusrag
```

## Example questions

- How many days can I borrow library books?
- What documents do I need for enrollment?
- How do I reset my portal password?
- Astronauts galaxies Pluto (out-of-corpus vocabulary: the model is not called).

The retrieval threshold (`0.08`) is heuristic. An unrelated question that shares words with the documents can still retrieve passages; abstention is not guaranteed in every case.

## Tests

The lightweight suite checks retrieval, chunking, context construction, input validation, and HTTP responses. API tests use a generator test double, so the suite does not download the LLM:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The optional real-model smoke test checks an answer about the book loan period. It requires all dependencies and downloads the model weights if necessary:

```powershell
.\.venv\Scripts\python.exe scripts\smoke_model.py
```

This smoke test checks one key fact and the presence of sources. It is not a comprehensive evaluation of accuracy or resistance to malicious instructions.

## API

- `GET /`: web interface.
- `GET /health`: API and index liveness; it does **not** check whether the model is loaded.
- `GET /docs`: interactive FastAPI documentation.
- `POST /api/ask`: JSON body `{"question": "How many days can I borrow library books?"}`.

Responses contain `answer`, `sources`, `generated`, and `seconds`. `sources` lists retrieved passages; it does not automatically validate every generated claim. The API returns `422` for invalid input, `429` when the model is busy, and `503` when generation fails.

## Automated deployment

1. Create the public GitHub repository **Dayan-18/Retrieval-Augmented-Generation_Dayan** and push this project.
2. Create a public Space at <https://huggingface.co/new-space>, named `campusrag`, with the **Docker** SDK. Choose CPU hardware available to your account and review the provider's current terms and quotas.
3. Create a Hugging Face token with write access to the Space at <https://huggingface.co/settings/tokens>.
4. In GitHub → **Settings → Secrets and variables → Actions**, add the secret `HF_TOKEN` and the variable `HF_SPACE_ID` containing your actual identifier: `YOUR_HF_USERNAME/campusrag`.
5. Go to **Actions → Test and deploy CampusRAG → Run workflow** and run it on `main`. Future pushes to `main` run it automatically.
6. Wait for the Space to reach **Running**, open the application, and test a real question.

The workflow runs tests before synchronizing application files. If `HF_SPACE_ID` is missing, it runs tests and skips deployment. If the variable exists but the token is missing, deployment fails with a clear message. Successful synchronization does not prove that the container build or model inference has succeeded: check the Space itself.

No `origin` remote is configured automatically; the author will create the remote repository. See [docs/PUBLISH.md](docs/PUBLISH.md) for exact commands and article publishing instructions.

## Project structure

```text
app.py                       Web application and API
rag.py                       Chunking, retrieval, and prompt construction
generation.py                LLM loading and inference
data/                        Fictional English documents
static/index.html            English web interface
tests/test_rag.py            Tests without an LLM download
scripts/smoke_model.py       Optional real-model smoke test
scripts/deploy_space.py      Hugging Face synchronization
scripts/Prepare-Submission.ps1 ZIP containing published submission links
.github/workflows/deploy.yml Tests and automated deployment
docs/article-devto.md        Article body ready for Dev.to
docs/PUBLISH.md              Publishing guide
docs/VERIFICATION.md         Local verification results and scope
```

## Limitations and improvements

TF-IDF depends on shared vocabulary and may miss synonyms. A small model can generate incorrect answers or citations. Telling the model to ignore instructions in retrieved content is a basic mitigation, not a complete defense against prompt injection. This demo does not provide authentication, per-user quotas, persistent conversations, or file uploads.

Only one generation runs at a time to limit CPU usage. Adding documents requires an application restart or rebuild to update the index. Possible extensions include multilingual embeddings, hybrid retrieval, reranking, and evaluation against verified question-answer pairs.

## References

- [Lewis et al., Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401).
- [TF-IDF in scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html).
- [Qwen2.5-0.5B-Instruct model card](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct).
- [Docker Spaces](https://huggingface.co/docs/hub/en/spaces-sdks-docker).
- [Uploading files with huggingface_hub](https://huggingface.co/docs/huggingface_hub/guides/upload).

## License

Repository code and documents: MIT. The model is an external dependency with its own [license and model card](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct).
