"""API tests for the commit message generator service."""

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_root_endpoint_returns_health_message() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["message"]


def test_generate_commit_message_endpoint_returns_success() -> None:
    diff = """
diff --git a/app/main.py b/app/main.py
index 1111111..2222222 100644
--- a/app/main.py
+++ b/app/main.py
@@ -1,2 +1,4 @@
+def create_user():
+    return {"status": "created"}
"""

    response = client.post("/generate-commit-message", json={"diff": diff})

    assert response.status_code == 200
    assert "commit_message" in response.json()
    assert response.json()["commit_message"].startswith(
        ("feat:", "fix:", "refactor:", "docs:", "chore:")
    )


def test_generate_commit_message_endpoint_rejects_blank_diff() -> None:
    response = client.post("/generate-commit-message", json={"diff": "   "})

    assert response.status_code == 400
    assert response.json()["detail"] == "Diff text cannot be empty"


def test_generate_commit_message_endpoint_rejects_missing_diff() -> None:
    response = client.post("/generate-commit-message", json={})

    assert response.status_code == 422


def test_generate_commit_message_endpoint_rejects_invalid_diff_type() -> None:
    response = client.post("/generate-commit-message", json={"diff": 123})

    assert response.status_code == 422
