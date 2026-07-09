"""Heuristic NLP model for generating Conventional Commit messages."""

from __future__ import annotations

from dataclasses import dataclass

from app.utils import (
    BUG_PATTERNS,
    CI_PATTERNS,
    DOC_PATTERNS,
    FEATURE_PATTERNS,
    REFACTOR_PATTERNS,
    TEST_PATTERNS,
    collect_added_lines,
    contains_any,
    count_removed_lines,
    extract_changed_files,
    normalize_whitespace,
    paths_match_category,
    summarize_scope,
)


@dataclass
class CommitMessageGenerator:
    """Simple rule-based generator that is easy to understand and extend."""

    max_subject_length: int = 72

    def generate_commit_message(self, diff_text: str) -> str:
        """Generate a Conventional Commit message from a git diff."""
        cleaned_diff = diff_text.strip()
        if not cleaned_diff:
            return "chore: update project files"

        changed_files = extract_changed_files(cleaned_diff)
        added_lines = collect_added_lines(cleaned_diff)
        removed_lines = count_removed_lines(cleaned_diff)
        analysis_text = " ".join(changed_files + added_lines)

        commit_type = self._infer_type(
            analysis_text,
            changed_files,
            removed_lines,
        )
        summary = self._build_summary(commit_type, changed_files, added_lines)
        message = f"{commit_type}: {summary}"
        return self._truncate(message)

    def _infer_type(
        self,
        analysis_text: str,
        changed_files: list[str],
        removed_lines: int,
    ) -> str:
        lowered = analysis_text.lower()

        if paths_match_category(changed_files, DOC_PATTERNS):
            return "docs"

        if paths_match_category(changed_files, CI_PATTERNS):
            return "chore"

        if paths_match_category(changed_files, TEST_PATTERNS):
            return "chore"

        if contains_any(lowered, BUG_PATTERNS):
            return "fix"

        if contains_any(lowered, REFACTOR_PATTERNS) or removed_lines > 20:
            return "refactor"

        if contains_any(lowered, FEATURE_PATTERNS):
            return "feat"

        return "feat"

    def _build_summary(
        self,
        commit_type: str,
        changed_files: list[str],
        added_lines: list[str],
    ) -> str:
        scope = summarize_scope(changed_files)

        if commit_type == "docs":
            return f"update {scope} documentation"

        if commit_type == "chore":
            if paths_match_category(changed_files, TEST_PATTERNS):
                return f"update {scope} tests"
            return f"update {scope} configuration"

        if commit_type == "fix":
            return f"resolve issues in {scope}"

        if commit_type == "refactor":
            return f"refactor {scope} logic"

        action_hint = self._detect_action_hint(added_lines)
        return f"{action_hint} {scope}".strip()

    def _detect_action_hint(self, added_lines: list[str]) -> str:
        combined = " ".join(added_lines).lower()
        if "api" in combined or "endpoint" in combined:
            return "add api support for"
        if "class " in combined or "def " in combined:
            return "implement"
        if "test" in combined:
            return "add"
        return "add"

    def _truncate(self, message: str) -> str:
        if len(message) <= self.max_subject_length:
            return normalize_whitespace(message)

        truncated = message[: self.max_subject_length].rsplit(
            " ",
            maxsplit=1,
        )[0]
        return normalize_whitespace(truncated)


generator = CommitMessageGenerator()
