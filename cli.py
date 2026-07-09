"""Simple CLI that reads git diff and prints a commit message."""

from __future__ import annotations

import difflib
import subprocess
import sys
from pathlib import Path

from app.model import generator


def run_git_command(*args: str) -> subprocess.CompletedProcess[str]:
    """Run a git command and capture its output."""
    try:
        return subprocess.run(
            ["git", *args],
            check=False,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError as exc:
        raise RuntimeError(
            "Git is not installed or not available in PATH",
        ) from exc


def get_untracked_files() -> list[str]:
    """Return untracked files so new files can be included in the summary."""
    completed = run_git_command("ls-files", "--others", "--exclude-standard")
    if completed.returncode != 0:
        raise RuntimeError(
            completed.stderr.strip() or "Unable to read untracked files",
        )
    return [
        line.strip()
        for line in completed.stdout.splitlines()
        if line.strip()
    ]


def build_untracked_file_diff(file_path: str) -> str:
    """Create a lightweight synthetic diff for an untracked file."""
    path = Path(file_path)
    git_path = path.as_posix()

    try:
        content = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return "\n".join(
            [
                f"diff --git a/{git_path} b/{git_path}",
                "new file mode 100644",
                "--- /dev/null",
                f"+++ b/{git_path}",
                "+[binary content omitted]",
            ]
        )

    diff_lines = list(
        difflib.unified_diff(
            [],
            content.splitlines(),
            fromfile=f"a/{git_path}",
            tofile=f"b/{git_path}",
            lineterm="",
        )
    )
    if not diff_lines:
        diff_lines = [
            f"--- a/{git_path}",
            f"+++ b/{git_path}",
        ]

    return "\n".join(
        [f"diff --git a/{git_path} b/{git_path}", *diff_lines]
    )


def build_untracked_diff() -> str:
    """Combine synthetic diffs for all untracked files."""
    diffs = [build_untracked_file_diff(path) for path in get_untracked_files()]
    return "\n".join(diff_text for diff_text in diffs if diff_text)


def get_git_diff() -> str:
    """Read the current repository diff in a git-safe way."""
    repo_check = run_git_command("rev-parse", "--is-inside-work-tree")
    if repo_check.returncode != 0:
        raise RuntimeError(
            "Current directory is not a Git repository",
        )

    head_check = run_git_command("rev-parse", "--verify", "HEAD")
    if head_check.returncode == 0:
        completed = run_git_command("diff", "HEAD")
        if completed.returncode != 0:
            raise RuntimeError(
                completed.stderr.strip() or "Unable to read git diff",
            )
        return completed.stdout

    staged_diff = run_git_command("diff", "--cached")
    working_diff = run_git_command("diff")
    if staged_diff.returncode != 0 or working_diff.returncode != 0:
        error_message = (
            staged_diff.stderr.strip()
            or working_diff.stderr.strip()
            or "Unable to read git diff"
        )
        raise RuntimeError(error_message)

    untracked_diff = build_untracked_diff()
    return "\n".join(
        part
        for part in (
            staged_diff.stdout,
            working_diff.stdout,
            untracked_diff,
        )
        if part
    )


def main() -> int:
    """CLI entry point."""
    try:
        diff_text = get_git_diff()
        if not diff_text.strip():
            print(
                "Error: no staged or unstaged changes found",
                file=sys.stderr,
            )
            return 1
        message = generator.generate_commit_message(diff_text)
        print(message)
        return 0
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
