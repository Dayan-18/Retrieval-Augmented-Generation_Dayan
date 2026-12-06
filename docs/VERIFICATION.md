# Local verification of the English version

Date: December 6, 2026. Environment: Windows, Python 3.11.9, PyTorch 2.9.1+cpu, Transformers 4.57.3.

## Verified results

- **15 unit and API tests:** passed with `python -m unittest discover -s tests -v` after translating the application and corpus.
- **Real model inference:** passed with `python scripts/smoke_model.py`, without a generator test double.
- **Actual question:** How many days can I borrow library books?
- **Actual answer:** You can borrow up to three library books for seven calendar days.
- **Retrieved source:** `library.md`, chunk 1, cosine similarity `0.3209`.
- **Processing time:** 39.89 seconds in this environment, including model loading with previously downloaded weights. This is not a benchmark or a prediction of cloud performance.
- **Dependencies:** the existing environment passed `pip check`; dependency versions were not changed during translation.
- **English interface:** a 390 px mobile screenshot was inspected; viewport and document widths were both 390 px, with no horizontal overflow.
- **Web form:** a real browser submission with out-of-corpus vocabulary displayed the English insufficient-evidence message and re-enabled the submit button.
- **Language consistency:** the article, title, publishing guide, README, source documents, prompts, API messages, interface, code comments, tests, submission script, and deliverable filenames use English. The requested repository name and account details are preserved.

The model did not include a numbered citation in the actual answer above, although the prompt requests one. The interface displays retrieved evidence separately. Generated citations are not guaranteed to be reliable, and this check does not validate every possible answer.

## Checks required after publication

No remote repository, Space, or article was created or published through the user's accounts. The user will push the repository and configure the Space using [PUBLISH.md](PUBLISH.md).

The Docker container was not built locally because the Docker Desktop engine was inactive during the initial setup. The Dockerfile is prepared, but the Hugging Face build and a real question at the public URL must be checked after deployment is configured.

The lightweight GitHub Actions suite uses a generator test double in API tests. It does not evaluate the LLM or certify a successful cloud deployment.
