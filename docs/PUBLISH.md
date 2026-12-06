# Publish CampusRAG and the article

## 1. Push to GitHub

The local project folder is named `Retrieval-Augmented Generation_Dayan`. For GitHub, use `Retrieval-Augmented-Generation_Dayan`: [repository names allow letters, digits, periods, hyphens, and underscores](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-new-repository).

The local repository has a `main` branch, committed changes, and a Git identity configured only for this project:

- Username: `Dayan-18`
- Email: `dj2022075749@virtual.upt.pe`

Create a **public** repository at <https://github.com/new> named **Retrieval-Augmented-Generation_Dayan**. Leave it empty: do not add a README, license, or `.gitignore` through GitHub.

Then paste these commands into PowerShell:

```powershell
cd "C:\Users\LENOVO\Downloads\Retrieval-Augmented Generation_Dayan"
git remote add origin https://github.com/Dayan-18/Retrieval-Augmented-Generation_Dayan.git
git push -u origin main
```

If GitHub asks you to sign in, use your `Dayan-18` account. Setting the commit author does not sign you in to GitHub.

If you have already configured `origin`, skip the `git remote add` command. If you choose a different repository name, update the URL above and the article's “Project source code” link before publishing.

## 2. Public Space and automated deployment

The public Space has been created at [https://huggingface.co/spaces/DayanJahuira/Retrieval-Augmented-Generation_Dayan](https://huggingface.co/spaces/DayanJahuira/Retrieval-Augmented-Generation_Dayan). It uses the **Gradio** SDK and **ZeroGPU Free** hardware available to this account. The local FastAPI interface and Dockerfile are also retained in the repository.

The GitHub repository variable `HF_SPACE_ID` must be `DayanJahuira/Retrieval-Augmented-Generation_Dayan`.

In **Space Settings → Trusted Publishers**, the publisher configuration is:

- Provider: **GitHub Actions**.
- Repository: `Dayan-18/Retrieval-Augmented-Generation_Dayan`.
- Branch: `main`.
- Workflow: `deploy.yml`.
- Read-only: **off**, because publication writes the application files.

This grants only the named workflow permission to publish to this Space. It does not grant access to other repositories or require a long-lived personal access token. GitHub Actions obtains a short-lived, Space-scoped credential through OIDC on each deployment.

Run **Actions → Test and deploy CampusRAG → Run workflow** to redeploy, or push a new commit to `main`. Verify that both `test` and `deploy` succeed, then wait for the Space to reach **Running** and test a question. Free GPU requests can queue and have usage quotas; no paid hardware is configured.

## 3. Copy and paste into Dev.to

Open <https://dev.to/new>.

**Title** — paste into the title field, separately from the body:

```text
Building a RAG App with Python and Automated Deployment to Hugging Face
```

**Tags** — add these four tags in the tags field:

```text
python, ai, beginners, tutorial
```

**Body:** copy the entire contents of `docs/article-devto.md` and paste them into the editor. The file contains only the article body, with no front matter or private publishing instructions. It explains the implementation and deployment process without claiming that publication has already happened.

Once the demo works, you can optionally add your actual link at the start of the article:

```markdown
**Live demo:** [Try CampusRAG](https://huggingface.co/spaces/DayanJahuira/Retrieval-Augmented-Generation_Dayan)
```

Replace the text in parentheses before pasting that optional line. Preview the article and publish it from your account. Each team member should publish through their own account if the activity requires individual articles.

## 4. Package the submission links

After publishing, this command creates a ZIP containing links to the article, repository, and application. Replace the two example URLs with your actual published URLs:

```powershell
cd "C:\Users\LENOVO\Downloads\Retrieval-Augmented Generation_Dayan"
.\scripts\Prepare-Submission.ps1 -ArticleUrl "https://dev.to/YOUR_USERNAME/YOUR_ARTICLE" -DemoUrl "https://huggingface.co/spaces/DayanJahuira/Retrieval-Augmented-Generation_Dayan"
```

The result is `submission/Retrieval-Augmented-Generation_Dayan-submission.zip`. Share the links and upload the ZIP as required. Use the actual published article URL and the Space URL above when packaging the submission.
