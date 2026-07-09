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

