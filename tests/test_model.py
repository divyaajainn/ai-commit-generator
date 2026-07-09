"""Unit tests for heuristic commit message generation."""

from app.model import CommitMessageGenerator


generator = CommitMessageGenerator()


def test_generator_returns_docs_commit_for_markdown_changes() -> None:
    diff = """
diff --git a/README.md b/README.md
index 1111111..2222222 100644
--- a/README.md
+++ b/README.md
@@ -1 +1,2 @@
+Added setup instructions
"""

    message = generator.generate_commit_message(diff)

    assert message.startswith("docs:")


def test_generator_returns_fix_commit_for_bug_related_changes() -> None:
    diff = """
diff --git a/app/service.py b/app/service.py
index 1111111..2222222 100644
--- a/app/service.py
+++ b/app/service.py
@@ -1,2 +1,3 @@
+# fix null error when input is empty
+return value or "default"
"""

    message = generator.generate_commit_message(diff)

    assert message.startswith("fix:")


def test_generator_returns_feature_commit_for_new_function() -> None:
    diff = """
diff --git a/app/service.py b/app/service.py
new file mode 100644
--- /dev/null
+++ b/app/service.py
@@ -0,0 +1,3 @@
+def create_report():
+    return {"status": "created"}
"""

    message = generator.generate_commit_message(diff)

    assert message.startswith("feat:")


def test_generator_returns_refactor_commit_for_cleanup_changes() -> None:
    diff = """
diff --git a/app/service.py b/app/service.py
index 1111111..2222222 100644
--- a/app/service.py
+++ b/app/service.py
@@ -1,4 +1,4 @@
-def old_name():
+def refactor_name():
     return "value"
"""

    message = generator.generate_commit_message(diff)

    assert message.startswith("refactor:")


def test_generator_returns_chore_commit_for_ci_files() -> None:
    diff = """
diff --git a/.github/workflows/ci.yml b/.github/workflows/ci.yml
index 1111111..2222222 100644
--- a/.github/workflows/ci.yml
+++ b/.github/workflows/ci.yml
@@ -1,2 +1,3 @@
+name: CI Pipeline
"""

    message = generator.generate_commit_message(diff)

    assert message.startswith("chore:")


def test_generator_does_not_misclassify_mixed_docs_and_code_as_docs() -> None:
    diff = """
diff --git a/README.md b/README.md
index 1111111..2222222 100644
--- a/README.md
+++ b/README.md
@@ -1 +1,2 @@
+Documented endpoint
diff --git a/app/main.py b/app/main.py
index 1111111..2222222 100644
--- a/app/main.py
+++ b/app/main.py
@@ -1,2 +1,4 @@
+def create_user():
+    return {"status": "created"}
"""

    message = generator.generate_commit_message(diff)

    assert message.startswith("feat:")


def test_generator_returns_fallback_message_for_empty_diff() -> None:
    assert (
        generator.generate_commit_message("")
        == "chore: update project files"
    )
