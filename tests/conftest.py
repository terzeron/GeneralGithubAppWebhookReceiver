"""Pytest fixtures for GitHub App webhook tests."""

import hashlib
import hmac
import os
import sys

import pytest

# Set test environment variables before importing app
os.environ["GITHUB_APP_ID"] = "123456"
os.environ["GITHUB_WEBHOOK_SECRET"] = ""
os.environ["GITHUB_PRIVATE_KEY_PATH"] = ""

from app import app as flask_app


@pytest.fixture
def app():
    """Create Flask app for testing."""
    flask_app.config["TESTING"] = True
    return flask_app


@pytest.fixture
def client(app):
    """Create Flask test client."""
    return app.test_client()


@pytest.fixture
def webhook_secret():
    """Test webhook secret."""
    return "test-webhook-secret"


def generate_signature(payload: bytes, secret: str) -> str:
    """Generate HMAC-SHA256 signature for payload."""
    return "sha256=" + hmac.new(
        secret.encode(),
        payload,
        hashlib.sha256,
    ).hexdigest()


@pytest.fixture
def make_webhook_headers(webhook_secret):
    """Factory for creating webhook headers."""

    def _make_headers(event_type: str, payload: bytes, delivery_id: str = "test-delivery-123"):
        headers = {
            "Content-Type": "application/json",
            "X-GitHub-Event": event_type,
            "X-GitHub-Delivery": delivery_id,
        }
        if webhook_secret:
            headers["X-Hub-Signature-256"] = generate_signature(payload, webhook_secret)
        return headers

    return _make_headers


# ========================================
# Sample Payloads
# ========================================

@pytest.fixture
def ping_payload():
    """Sample ping event payload."""
    return {
        "zen": "Keep it logically awesome.",
        "hook_id": 123456789,
        "hook": {"type": "App", "id": 123456789, "active": True},
        "installation": {"id": 12345678},
    }


@pytest.fixture
def push_payload():
    """Sample push event payload."""
    return {
        "ref": "refs/heads/main",
        "before": "0000000000000000000000000000000000000000",
        "after": "abc123def456789",
        "repository": {
            "id": 123456,
            "name": "test-repo",
            "full_name": "test-org/test-repo",
        },
        "pusher": {"name": "test-user", "email": "test@example.com"},
        "sender": {"login": "test-user", "id": 12345},
        "installation": {"id": 12345678},
        "commits": [
            {
                "id": "abc123def456789",
                "message": "Test commit",
                "author": {"name": "Test User", "email": "test@example.com"},
            }
        ],
    }


@pytest.fixture
def pull_request_payload():
    """Sample pull_request event payload."""
    return {
        "action": "opened",
        "number": 42,
        "pull_request": {
            "id": 987654321,
            "number": 42,
            "title": "Add new feature",
            "state": "open",
            "user": {"login": "test-user", "id": 12345},
            "head": {"ref": "feature-branch", "sha": "abc123"},
            "base": {"ref": "main", "sha": "def456"},
        },
        "repository": {
            "id": 123456,
            "name": "test-repo",
            "full_name": "test-org/test-repo",
        },
        "sender": {"login": "test-user", "id": 12345},
        "installation": {"id": 12345678},
    }


@pytest.fixture
def issues_payload():
    """Sample issues event payload."""
    return {
        "action": "opened",
        "issue": {
            "id": 111222333,
            "number": 99,
            "title": "Bug report: Something is broken",
            "state": "open",
            "user": {"login": "reporter-user", "id": 54321},
            "body": "Steps to reproduce...",
        },
        "repository": {
            "id": 123456,
            "name": "test-repo",
            "full_name": "test-org/test-repo",
        },
        "sender": {"login": "reporter-user", "id": 54321},
        "installation": {"id": 12345678},
    }


@pytest.fixture
def issue_comment_payload():
    """Sample issue_comment event payload."""
    return {
        "action": "created",
        "issue": {
            "id": 111222333,
            "number": 99,
            "title": "Bug report: Something is broken",
            "state": "open",
        },
        "comment": {
            "id": 444555666,
            "body": "Thanks for reporting! Looking into this.",
            "user": {"login": "maintainer-user", "id": 11111},
        },
        "repository": {
            "id": 123456,
            "name": "test-repo",
            "full_name": "test-org/test-repo",
        },
        "sender": {"login": "maintainer-user", "id": 11111},
        "installation": {"id": 12345678},
    }
