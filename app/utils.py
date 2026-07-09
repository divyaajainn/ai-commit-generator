"""Utility helpers for diff analysis and commit message generation."""

from __future__ import annotations

import re
from typing import Iterable


DOC_PATTERNS = (
    "readme",
    ".md",
    "docs/",
    "mkdocs",
    "documentation",
    "comment",
)
TEST_PATTERNS = ("test_", "tests/", "_test.py", ".spec.", ".test.")
CI_PATTERNS = (
    ".github/workflows/",
    "dockerfile",
    "requirements.txt",
    "pyproject.toml",
    "setup.py",
    "package.json",
    "compose.yml",
    "docker-compose",
)
BUG_PATTERNS = (
    "fix",
    "bug",
    "error",
    "exception",
    "null",
    "none",
    "fail",
    "issue",
    "correct",
)
FEATURE_PATTERNS = (
    "add",
    "create",
    "implement",
    "support",
    "introduce",
    "enable",
)
REFACTOR_PATTERNS = (
    "refactor",
    "cleanup",
    "rename",
    "restructure",
    "simplify",
    "optimize",
)


def normalize_whitespace(value: str) -> str:
    """Collapse extra spaces to keep summaries tidy."""
    return re.sub(r"\s+", " ", value).strip()


def extract_changed_files(diff_text: str) -> list[str]:
    """Return changed file paths from a unified git diff."""
    files: list[str] = []
    for line in diff_text.splitlines():
        if line.startswith("diff --git "):
            parts = line.split()
            if len(parts) >= 4:
                path = parts[3].removeprefix("b/").strip()
                if path and path != "/dev/null":
                    files.append(path)
            continue
        if line.startswith("+++ b/"):
            path = line.replace("+++ b/", "", 1).strip()
            if path and path != "/dev/null" and path not in files:
                files.append(path)
    return files


def collect_added_lines(diff_text: str) -> list[str]:
    """Return added lines while skipping diff metadata."""
    added_lines: list[str] = []
    for line in diff_text.splitlines():
        if line.startswith(("+++", "@@")):
            continue
        if line.startswith("+"):
            content = line[1:].strip()
            if content:
                added_lines.append(content)
    return added_lines


def count_removed_lines(diff_text: str) -> int:
    """Count removed lines excluding diff metadata."""
    removed_lines = 0
    for line in diff_text.splitlines():
        if line.startswith(("---", "@@")):
            continue
        if line.startswith("-") and line[1:].strip():
            removed_lines += 1
    return removed_lines


def contains_any(text: str, patterns: Iterable[str]) -> bool:
    """Case-insensitive helper for keyword matching."""
    lowered_text = text.lower()
    return any(pattern in lowered_text for pattern in patterns)


def paths_match_category(paths: list[str], patterns: Iterable[str]) -> bool:
    """Return True when every changed path matches the same category."""
    return bool(paths) and all(
        contains_any(path.lower(), patterns) for path in paths
    )


def summarize_scope(changed_files: list[str]) -> str:
    """Generate a small scope phrase from changed file names."""
    if not changed_files:
        return "codebase"

    first_file = changed_files[0]
    name = first_file.rsplit("/", maxsplit=1)[-1]
    base_name = (
        name.split(".", maxsplit=1)[0]
        .replace("_", " ")
        .replace("-", " ")
    )
    scope = normalize_whitespace(base_name)
    return scope or "codebase"
