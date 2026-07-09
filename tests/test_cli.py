"""CLI tests for git diff collection and user-facing behavior."""

from __future__ import annotations

import subprocess
from pathlib import Path

import cli


def make_completed_process(
    returncode: int = 0,
    stdout: str = "",
    stderr: str = "",
) -> subprocess.CompletedProcess[str]:
    """Build a small completed process object for command mocking."""
    return subprocess.CompletedProcess(
        args=["git"],
        returncode=returncode,
        stdout=stdout,
        stderr=stderr,
    )


def test_get_git_diff_uses_head_when_repository_has_commits(
    monkeypatch,
) -> None:
    responses = {
        ("rev-parse", "--is-inside-work-tree"): make_completed_process(
            stdout="true\n"
        ),
        ("rev-parse", "--verify", "HEAD"): make_completed_process(
            stdout="abc123\n"
        ),
        ("diff", "HEAD"): make_completed_process(stdout="diff --git a b"),
    }

    def fake_run_git_command(*args: str) -> subprocess.CompletedProcess[str]:
        return responses[args]

    monkeypatch.setattr(cli, "run_git_command", fake_run_git_command)

    assert cli.get_git_diff() == "diff --git a b"


def test_get_git_diff_combines_diffs_for_new_repository(monkeypatch) -> None:
    responses = {
        ("rev-parse", "--is-inside-work-tree"): make_completed_process(
            stdout="true\n"
        ),
        ("rev-parse", "--verify", "HEAD"): make_completed_process(
            returncode=128,
            stderr="fatal: Needed a single revision",
        ),
        ("diff", "--cached"): make_completed_process(stdout="staged diff"),
        ("diff",): make_completed_process(stdout="working diff"),
        (
            "ls-files",
            "--others",
            "--exclude-standard",
        ): make_completed_process(),
    }

    def fake_run_git_command(*args: str) -> subprocess.CompletedProcess[str]:
        return responses[args]

    monkeypatch.setattr(cli, "run_git_command", fake_run_git_command)

    assert cli.get_git_diff() == "staged diff\nworking diff"


def test_get_git_diff_returns_error_outside_git_repository(
    monkeypatch,
) -> None:
    def fake_run_git_command(*args: str) -> subprocess.CompletedProcess[str]:
        assert args == ("rev-parse", "--is-inside-work-tree")
        return make_completed_process(
            returncode=128,
            stderr="fatal: not a git repository",
        )

    monkeypatch.setattr(cli, "run_git_command", fake_run_git_command)

    try:
        cli.get_git_diff()
    except RuntimeError as exc:
        assert str(exc) == "Current directory is not a Git repository"
    else:
        raise AssertionError("Expected RuntimeError for non-git directory")


def test_build_untracked_file_diff_reads_text_files(tmp_path: Path) -> None:
    file_path = tmp_path / "notes.md"
    file_path.write_text("hello\nworld\n", encoding="utf-8")

    diff = cli.build_untracked_file_diff(str(file_path))

    assert "diff --git" in diff
    assert "+++ b/" in diff
    assert "+hello" in diff


def test_main_returns_error_when_git_is_missing(monkeypatch, capsys) -> None:
    monkeypatch.setattr(
        cli,
        "get_git_diff",
        lambda: (_ for _ in ()).throw(
            RuntimeError("Git is not installed or not available in PATH")
        ),
    )

    assert cli.main() == 1
    captured = capsys.readouterr()

    assert "Git is not installed" in captured.err


def test_main_returns_error_when_no_changes_found(monkeypatch, capsys) -> None:
    monkeypatch.setattr(cli, "get_git_diff", lambda: "")

    assert cli.main() == 1
    captured = capsys.readouterr()

    assert "no staged or unstaged changes found" in captured.err


def test_main_prints_commit_message_on_success(monkeypatch, capsys) -> None:
    monkeypatch.setattr(cli, "get_git_diff", lambda: "diff --git a b")
    monkeypatch.setattr(
        cli.generator,
        "generate_commit_message",
        lambda diff_text: "feat: add sample",
    )

    assert cli.main() == 0
    captured = capsys.readouterr()

    assert captured.out.strip() == "feat: add sample"
