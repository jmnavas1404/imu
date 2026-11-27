# JupyterLite — Session 3

This repository is prepared to publish a static JupyterLite site on GitHub Pages. The GitHub Actions workflow builds the site on every push to `main` and sets the Pages base URL from the repository name, so it works both for a project site (`<owner>.github.io/<repo>/`) and an account site (`<owner>.github.io/`).

## Current content

`content/session_3.py` is a desktop application that uses Tkinter, Bluetooth, and the Capture2Go device library. JupyterLite runs Python in a browser through Pyodide; it cannot run those desktop and hardware dependencies. The source file can be included in the site for download/reference, but this repository currently has no executable notebook. Add a notebook written for the browser/Pyodide environment under `content/` to provide an interactive JupyterLite lesson.

## Publish on a new GitHub repository

1. Create the new repository on GitHub and push this project to its `main` branch. For example, after creating the empty repository:

   ```bash
   git remote set-url origin https://github.com/<owner>/<new-repository>.git
   git push -u origin main
   ```

2. In the new repository, open **Settings → Pages** and set the source to **GitHub Actions**.
3. Wait for the **Build and deploy JupyterLite** workflow to finish. The deployment summary and **Settings → Pages** show the new URL. The workflow does not change the repository remote or publish anything until a push is made.

## Build locally

Use Python 3.11, matching the deployment workflow:

```bash
python -m pip install -r requirements.txt
jupyter lite build --contents content --output-dir dist
python -m http.server -d dist 8000
```

Open `http://localhost:8000/lab/`. The workflow supplies the correct repository-specific `--base-url` for GitHub Pages; the local build above uses the root path.
