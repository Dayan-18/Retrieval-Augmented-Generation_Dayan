---
title: CampusRAG
emoji: 📚
colorFrom: green
colorTo: gray
sdk: gradio
sdk_version: 6.0.2
app_file: space_app.py
python_version: 3.12.12
license: mit
short_description: English RAG assistant with Qwen and visible document sources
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

No generation API key is required. The local FastAPI application runs on CPU. The public Space uses `space_app.py`, a Gradio interface backed by free ZeroGPU inference. Its model is placed on CUDA during startup and GPU resources are requested only for generation. GitHub Actions publishes through short-lived, repository-scoped OIDC credentials; no stored `HF_TOKEN` is required.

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

The target Space is [DayanJahuira/Retrieval-Augmented-Generation_Dayan](https://huggingface.co/spaces/DayanJahuira/Retrieval-Augmented-Generation_Dayan), owned by the author's existing `DayanJahuira` account. This account's free hosting option is Gradio with ZeroGPU. Docker and CPU Basic are restricted by the provider's current account policy; the `Dockerfile` remains available for local use or eligible paid hosting.

The workflow tests the application, stages an explicit allowlist of runtime files, and uploads them using Hugging Face Trusted Publishers. Only the GitHub repository `Dayan-18/Retrieval-Augmented-Generation_Dayan`, branch `main`, workflow `deploy.yml` is authorized for the Space.

Set repository variable `HF_SPACE_ID` to `DayanJahuira/Retrieval-Augmented-Generation_Dayan`. Configure the matching trusted publisher in the Space settings. GitHub Actions requests an OIDC identity with `id-token: write`; the `hf` CLI exchanges it for a short-lived credential scoped to this Space. Future pushes to `main` run the tests and publication automatically. Pull requests only run tests.

A successful upload starts the remote build; check that the Space reaches **Running** and generates a real answer. Free GPU calls can queue and are subject to per-user quotas. See [docs/PUBLISH.md](docs/PUBLISH.md) for exact settings.

## Project structure

```text
app.py                       Web application and API
rag.py                       Chunking, retrieval, and prompt construction
generation.py                LLM loading and inference
data/                        Fictional English documents
static/index.html            English web interface
tests/test_rag.py            Tests without an LLM download
scripts/smoke_model.py       Optional real-model smoke test
space_app.py                 Gradio / ZeroGPU public entry point
scripts/prepare_space.py     Runtime file staging for publication
scripts/Prepare-Submission.ps1 ZIP containing published submission links
.github/workflows/deploy.yml Tests and automated deployment
docs/article-devto.md        Article body ready for Dev.to
docs/PUBLISH.md              Publishing guide
docs/VERIFICATION.md         Local verification results and scope
```

## Limitations and improvements

TF-IDF depends on shared vocabulary and may miss synonyms. A small model can generate incorrect answers or citations. Telling the model to ignore instructions in retrieved content is a basic mitigation, not a complete defense against prompt injection. This demo does not provide authentication, per-user quotas, persistent conversations, or file uploads.

The local API permits one generation at a time; the public Gradio interface queues generation requests. Adding documents requires an application restart or rebuild to update the index. Possible extensions include multilingual embeddings, hybrid retrieval, reranking, and evaluation against verified question-answer pairs.

## References

- [Lewis et al., Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401).
- [TF-IDF in scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html).
- [Qwen2.5-0.5B-Instruct model card](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct).
- [ZeroGPU Spaces](https://huggingface.co/docs/hub/spaces-zerogpu).
- [Trusted Publishers](https://huggingface.co/docs/hub/trusted-publishers).
- [Uploading files with huggingface_hub](https://huggingface.co/docs/huggingface_hub/guides/upload).

## License

Repository code and documents: MIT. The model is an external dependency with its own [license and model card](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct).
