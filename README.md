# AI Git Commit Message Generator with DevOps Pipeline

This project generates meaningful Git commit messages from raw `git diff` text. It uses a simple AI-inspired heuristic approach based on keyword matching and diff analysis, then formats the result using the Conventional Commits style.

The goal is to keep the project production-style but beginner-friendly for a college DevOps + AI submission.

## Features

- FastAPI backend with a clean API endpoint
- Commit message generation from Git diff input
- Conventional Commit output:
  - `feat:`
  - `fix:`
  - `refactor:`
  - `docs:`
  - `chore:`
- Simple CLI tool for local usage
- Dockerized application
- GitHub Actions CI pipeline for linting, testing, and Docker image build
- Logging for request visibility
- Beginner-friendly structure and explainable heuristics

## Project Structure

```text
ai-commit-generator/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── model.py
│   └── utils.py
├── tests/
│   ├── test_api.py
│   └── test_model.py
├── .dockerignore
├── .github/workflows/ci.yml
├── .gitignore
├── cli.py
├── Dockerfile
├── README.md
├── requirements.txt
└── tests/test_cli.py
```

## Architecture

```text
Client / CLI / curl
        |
        v
 FastAPI app (`app/main.py`)
        |
        v
 Heuristic generator (`app/model.py`)
        |
        v
 Diff parsing helpers (`app/utils.py`)
```

## How It Works

1. The API receives a Git diff as text.
2. The generator analyzes:
   - changed file names
   - added lines
   - removed lines
   - keywords such as `fix`, `add`, `refactor`, and documentation-related paths
3. The system chooses a Conventional Commit type.
4. It generates a short readable commit summary.

This is a simple NLP + heuristics approach, which is easier to understand than a transformer model and does not require downloading large ML files.

## Installation

### macOS and Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Windows (PowerShell)

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## API Endpoint

### `GET /`

Simple health check:

```json
{
  "message": "AI Git Commit Message Generator is running"
}
```

### `POST /generate-commit-message`

Request body:

```json
{
  "diff": "diff --git a/app/main.py b/app/main.py\n..."
}
```

Response:

```json
{
  "commit_message": "feat: implement main"
}
```

Validation behavior:

- Returns `200` for valid requests
- Returns `400` when `diff` is blank after trimming whitespace
- Returns `422` for missing or invalid request fields

## Run the FastAPI Server

```bash
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Interactive docs:

```text
http://127.0.0.1:8000/docs
```

Swagger UI is available at `/docs`.

## Run the CLI Tool

The CLI reads the current repository diff and prints a suggested commit
message. It works for both normal repositories and brand-new repositories
that do not have a first commit yet, including untracked files.

```bash
python cli.py
```

If there are no changes, the CLI exits with a clear error instead of printing
a misleading commit message.

If Git is not installed or the folder is not a repository, the CLI prints
an actionable error message.

## Run Tests

```bash
pytest
```

## Run Lint Checks

```bash
flake8 app tests cli.py
```

## Docker Setup

### Build the Docker image

```bash
docker build -t ai-commit-generator .
```

### Run the container

```bash
docker run -p 8000:8000 ai-commit-generator
```

Then open:

```text
http://127.0.0.1:8000/docs
```

The container exposes port `8000`, which matches the FastAPI server port.

## GitHub Actions CI/CD Pipeline

The workflow is defined in `.github/workflows/ci.yml`.

It runs automatically on every `push` and `pull_request` and performs:

1. Python setup
2. Dependency installation
3. Lint check with `flake8`
4. Test execution with `pytest`
5. Docker image build

This gives a simple but complete DevOps pipeline for validating the project before deployment.

## Portability Notes

- Works on macOS, Linux, and Windows for local Python execution
- Uses `Path.as_posix()` when generating synthetic diffs for untracked files
- Avoids shell-specific logic inside Python application code
- Docker image uses Python 3.10 to match local and CI runtime

## Publish to GitHub

```bash
git init
git add .
git commit -m "feat: add AI commit message generator"
git branch -M main
git remote add origin <your-github-repo-url>
git push -u origin main
```

## Sample Request and Response

### Sample Request

```bash
curl -X POST "http://127.0.0.1:8000/generate-commit-message" \
  -H "Content-Type: application/json" \
  -d '{
    "diff": "diff --git a/app/main.py b/app/main.py\n--- a/app/main.py\n+++ b/app/main.py\n@@ -0,0 +1,2 @@\n+def create_user():\n+    return {\"status\": \"created\"}"
  }'
```

### Sample Response

```json
{
  "commit_message": "feat: implement main"
}
```

## Screenshots

- Add Swagger UI screenshot here
- Add CLI output screenshot here
- Add GitHub Actions success screenshot here

## Testing Scope

The automated tests cover:

- valid API requests
- blank and invalid API payloads
- docs, feat, fix, refactor, and chore generation
- CLI behavior inside and outside Git repositories
- clean repository and missing Git edge cases

## Future Improvements

- Add optional commit scopes such as `feat(api): ...`
- Improve summaries for multi-file changes
- Support binary-file-aware descriptions in the CLI
- Add a lightweight release workflow after the first deployment target is chosen

## Notes for Submission

- The project is intentionally simple and readable.
- The commit generation uses heuristic NLP instead of a heavy AI model.
- This makes it easier to explain during a viva or classroom demonstration.
