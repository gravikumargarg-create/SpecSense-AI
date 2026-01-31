# GitHub submission steps – SpecSense AI

## Step 1: Create the repository on GitHub

1. Go to **https://github.com** and sign in.
2. Click the **+** (top right) → **New repository**.
3. Fill in:
   - **Repository name:** `SpecSense-AI`
   - **Description:** (optional) e.g. `Conversational product insight generator - GenAI project`
   - **Public**
   - **Do not** check "Add a README", ".gitignore", or "License" (you already have these).
4. Click **Create repository**.
5. Copy the repository URL. It will look like:  
   `https://github.com/YOUR_USERNAME/SpecSense-AI.git`

---

## Step 2: Open terminal in the SpecSense-AI folder

- In Cursor/VS Code: **File → Open Folder** → select `SpecSense-AI`, then open Terminal (**Ctrl+`**).
- Or in PowerShell/CMD: run  
  `cd c:\Users\ravikumg\voxelize\SpecSense-AI`

---

## Step 3: Initialize Git and first commit

Run these commands **one by one** in the terminal (replace `YOUR_USERNAME` with your GitHub username when you see it):

```bash
git init
```

```bash
git add .
```

```bash
git status
```
*(Check that only SpecSense-AI files are listed and that `.env` is NOT listed.)*

```bash
git commit -m "SpecSense AI - Coding Ninjas GenAI submission"
```

```bash
git branch -M main
```

```bash
git remote add origin https://github.com/YOUR_USERNAME/SpecSense-AI.git
```
*(Replace YOUR_USERNAME with your actual GitHub username.)*

```bash
git push -u origin main
```

- If prompted to sign in, use your GitHub credentials or a **Personal Access Token** (Settings → Developer settings → Personal access tokens) as the password.

---

## Step 4: Verify

1. Refresh your repository page on GitHub.
2. You should see: `README.md`, `app.py`, `requirements.txt`, `data/`, etc.
3. Confirm **no `.env`** file is in the repo (it must be ignored).
4. Your **public** repo URL for submission:  
   `https://github.com/YOUR_USERNAME/SpecSense-AI`

---

## Step 5: Submit to Coding Ninjas

- Open the Coding Ninjas **“Submit Your GitHub Repository”** form from your course.
- Paste: `https://github.com/YOUR_USERNAME/SpecSense-AI`
- Submit once.

---

## Troubleshooting

| Issue | What to do |
|--------|------------|
| `.env` appears in `git status` | Add `.env` to `.gitignore`, then run `git rm --cached .env` (if it was added), and commit again. |
| "remote origin already exists" | Run `git remote remove origin`, then run the `git remote add origin ...` command again. |
| Push asks for password | Use a Personal Access Token instead of your GitHub password. Create one: GitHub → Settings → Developer settings → Personal access tokens. |
| Wrong folder / wrong files | Make sure you ran `cd c:\Users\ravikumg\voxelize\SpecSense-AI` and that `git status` shows only SpecSense-AI files. |
