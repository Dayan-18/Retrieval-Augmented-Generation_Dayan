# Local verification of the English version

Date: December 6, 2026. Environment: Windows, Python 3.11.9, PyTorch 2.9.1+cpu, Transformers 4.57.3.

## Verified results

- **16 unit, API, and publication-staging tests:** passed locally and in GitHub Actions after adapting the application for public hosting.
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

## Public deployment

The source repository is public on GitHub and the article has been published on Dev.to. The public Space has been created at https://huggingface.co/spaces/DayanJahuira/Retrieval-Augmented-Generation_Dayan. The author approved a trusted publisher restricted to repository `Dayan-18/Retrieval-Augmented-Generation_Dayan`, branch `main`, workflow `deploy.yml`.

The provider restricts Docker and CPU Basic hosting on this account. The public entry point therefore uses Gradio 6.0.2 and ZeroGPU Free, while the original FastAPI/CPU interface and Dockerfile remain available locally. All 16 lightweight tests and the Gradio/retrieval integration check passed before publication.

The remote build completed and Hugging Face reported **RUNNING**. Anonymous public API inference returned: **“You can borrow up to three library books for seven calendar days.”** The retrieved source was `library.md`, with similarity `0.3209`. An out-of-corpus question returned the English insufficient-evidence message and an empty source list. The live browser interface was also tested with an enrollment question and displayed the retrieved `enrollment.md` passage.

The enrollment response added examples not explicitly stated in the document. This confirms the documented limitation of the small model: retrieved sources help users check claims, but generation is not guaranteed to stay within the evidence. The verified library response matched the source fact.

- **Successful automated publication:** [GitHub Actions run](https://github.com/Dayan-18/Retrieval-Augmented-Generation_Dayan/actions/runs/47626369259).
- **Public Space:** https://huggingface.co/spaces/DayanJahuira/Retrieval-Augmented-Generation_Dayan.
- **Direct application:** https://dayanjahuira-retrieval-augmented-generation-dayan.hf.space.

The first remote build exposed a dependency-file include issue. The staging script now flattens runtime requirements and leaves platform-managed Gradio/Spaces packages to the SDK builder. The staging test covers this packaging requirement.

The lightweight GitHub Actions suite uses a generator test double in API tests. It does not evaluate the LLM or certify a successful cloud deployment.
