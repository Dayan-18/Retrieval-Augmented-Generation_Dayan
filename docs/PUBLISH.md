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

## 2. Enable cloud deployment

1. Sign in or create an account at <https://huggingface.co/join>.
2. At <https://huggingface.co/new-space>, create `campusrag` with **Public** visibility, the **Docker** SDK, a blank template, and CPU hardware available to your account. Your Hugging Face username does not need to match `Dayan-18`.
3. Copy the Space identifier, such as `myusername/campusrag`. Use your actual username, not the example.
4. At <https://huggingface.co/settings/tokens>, create a token with write access to your Space. A read-only token cannot deploy it.
5. In your GitHub repository, open **Settings → Secrets and variables → Actions**.
6. Under **Secrets → New repository secret**, use name `HF_TOKEN` and your token as the value. Do not paste it into source code or the article.
7. Under **Variables → New repository variable**, use name `HF_SPACE_ID` and the copied identifier as the value, without `https://`.
8. Open **Actions → Test and deploy CampusRAG → Run workflow → main → Run workflow**.
9. Check that both `test` and `deploy` succeed. Open your Space and wait for **Running**. Test the library question; the first question downloads the model.

Your application URL will be `https://huggingface.co/spaces/YOUR_HF_USERNAME/campusrag`. Confirm that it generates a real answer before sharing it as a working demo.

Future pushes to `main` run the tests and update the Space. Inactive applications may be suspended under the provider's current policies; open and check yours before presenting the activity.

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
**Live demo:** [Try CampusRAG](PASTE_YOUR_ACTUAL_SPACE_URL_HERE)
```

Replace the text in parentheses before pasting that optional line. Preview the article and publish it from your account. Each team member should publish through their own account if the activity requires individual articles.

## 4. Package the submission links

After publishing, this command creates a ZIP containing links to the article, repository, and application. Replace the two example URLs with your actual published URLs:

```powershell
cd "C:\Users\LENOVO\Downloads\Retrieval-Augmented Generation_Dayan"
.\scripts\Prepare-Submission.ps1 -ArticleUrl "https://dev.to/YOUR_USERNAME/YOUR_ARTICLE" -DemoUrl "https://huggingface.co/spaces/YOUR_HF_USERNAME/campusrag"
```

The result is `submission/Retrieval-Augmented-Generation_Dayan-submission.zip`. Share the links and upload the ZIP as required. The final article URL, application URL, and submission ZIP depend on completing publication with your accounts.
