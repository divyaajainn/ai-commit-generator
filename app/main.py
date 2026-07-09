"""FastAPI entry point for the AI commit generator service."""

from __future__ import annotations

import logging

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.model import generator


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("ai_commit_generator")
MAX_DIFF_LENGTH = 200_000

app = FastAPI(
    title="AI Git Commit Message Generator",
    description="Generate Conventional Commit messages from git diff text.",
    version="1.0.0",
)


class DiffRequest(BaseModel):
    """Request payload containing raw git diff text."""

    diff: str = Field(
        ...,
        min_length=1,
        max_length=MAX_DIFF_LENGTH,
        description="Git diff content as text",
    )


class CommitMessageResponse(BaseModel):
    """API response with the generated commit message."""

    commit_message: str


@app.get("/")
def read_root() -> dict[str, str]:
    """Health-style root endpoint for quick checks."""
    return {"message": "AI Git Commit Message Generator is running"}


@app.post("/generate-commit-message", response_model=CommitMessageResponse)
def generate_commit_message(payload: DiffRequest) -> CommitMessageResponse:
    """Generate a commit message using rule-based NLP heuristics."""
    diff_text = payload.diff.strip()
    if not diff_text:
        raise HTTPException(
            status_code=400,
            detail="Diff text cannot be empty",
        )

    logger.info(
        "Generating commit message for diff with %s characters",
        len(diff_text),
    )
    commit_message = generator.generate_commit_message(diff_text)
    return CommitMessageResponse(commit_message=commit_message)
