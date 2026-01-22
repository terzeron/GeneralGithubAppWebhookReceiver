"""Tests for GitHub webhook handlers."""

import json
from unittest.mock import patch, MagicMock

import pytest


class TestHealthCheck:
    """Tests for health check endpoint."""

    def test_health_returns_ok(self, client):
        """Health endpoint should return 200 OK."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json == {"status": "ok"}


class TestWebhookValidation:
    """Tests for webhook request validation."""

    def test_empty_payload_returns_400(self, client):
        """Empty payload should return 400 Bad Request."""
        response = client.post(
            "/webhook",
            headers={
                "Content-Type": "application/json",
                "X-GitHub-Event": "push",
            },
            data="",  # Empty body
        )
        assert response.status_code == 400

    def test_missing_installation_id_returns_400(self, client):
        """Payload without installation ID should return 400."""
        response = client.post(
            "/webhook",
            headers={
                "Content-Type": "application/json",
                "X-GitHub-Event": "push",
            },
            json={"ref": "refs/heads/main"},  # No installation field
        )
        assert response.status_code == 400
        assert "installation" in response.json.get("error", "").lower()

    @patch("app.Config.GITHUB_WEBHOOK_SECRET", "test-secret")
    def test_invalid_signature_returns_401(self, client, push_payload):
        """Invalid signature should return 401 Unauthorized."""
        response = client.post(
            "/webhook",
            headers={
                "Content-Type": "application/json",
                "X-GitHub-Event": "push",
                "X-Hub-Signature-256": "sha256=invalid",
            },
            json=push_payload,
        )
        assert response.status_code == 401
        assert "signature" in response.json.get("error", "").lower()

    @patch("app.Config.GITHUB_WEBHOOK_SECRET", "test-secret")
    def test_missing_signature_returns_401(self, client, push_payload):
        """Missing signature when secret is set should return 401."""
        response = client.post(
            "/webhook",
            headers={
                "Content-Type": "application/json",
                "X-GitHub-Event": "push",
            },
            json=push_payload,
        )
        assert response.status_code == 401


class TestPingEvent:
    """Tests for ping event handler."""

    def test_ping_event_success(self, client, ping_payload):
        """Ping event should return success."""
        response = client.post(
            "/webhook",
            headers={
                "Content-Type": "application/json",
                "X-GitHub-Event": "ping",
                "X-GitHub-Delivery": "test-delivery-123",
            },
            json=ping_payload,
        )
        assert response.status_code == 200
        assert response.json["status"] == "ok"
        assert "pong" in response.json.get("message", "").lower()

    def test_ping_without_installation_id(self, client):
        """Ping event without installation ID should still work."""
        response = client.post(
            "/webhook",
            headers={
                "Content-Type": "application/json",
                "X-GitHub-Event": "ping",
            },
            json={
                "zen": "Test zen",
                "hook_id": 123,
            },
        )
        # Ping events are handled specially without installation ID
        assert response.status_code == 200


class TestPushEvent:
    """Tests for push event handler."""

    @patch("app.get_github_client")
    def test_push_event_success(self, mock_get_client, client, push_payload):
        """Push event should be handled successfully."""
        mock_get_client.return_value = MagicMock()

        response = client.post(
            "/webhook",
            headers={
                "Content-Type": "application/json",
                "X-GitHub-Event": "push",
                "X-GitHub-Delivery": "test-delivery-456",
            },
            json=push_payload,
        )
        assert response.status_code == 200
        assert response.json["status"] == "ok"

    @patch("app.get_github_client")
    def test_push_to_feature_branch(self, mock_get_client, client, push_payload):
        """Push to feature branch should work."""
        mock_get_client.return_value = MagicMock()
        push_payload["ref"] = "refs/heads/feature/test-branch"

        response = client.post(
            "/webhook",
            headers={
                "Content-Type": "application/json",
                "X-GitHub-Event": "push",
            },
            json=push_payload,
        )
        assert response.status_code == 200


class TestPullRequestEvent:
    """Tests for pull_request event handler."""

    @patch("app.get_github_client")
    def test_pr_opened(self, mock_get_client, client, pull_request_payload):
        """PR opened event should be handled."""
        mock_get_client.return_value = MagicMock()

        response = client.post(
            "/webhook",
            headers={
                "Content-Type": "application/json",
                "X-GitHub-Event": "pull_request",
            },
            json=pull_request_payload,
        )
        assert response.status_code == 200
        assert response.json["status"] == "ok"

    @patch("app.get_github_client")
    def test_pr_closed(self, mock_get_client, client, pull_request_payload):
        """PR closed event should be handled."""
        mock_get_client.return_value = MagicMock()
        pull_request_payload["action"] = "closed"

        response = client.post(
            "/webhook",
            headers={
                "Content-Type": "application/json",
                "X-GitHub-Event": "pull_request",
            },
            json=pull_request_payload,
        )
        assert response.status_code == 200

    @patch("app.get_github_client")
    def test_pr_synchronize(self, mock_get_client, client, pull_request_payload):
        """PR synchronize (new commits) event should be handled."""
        mock_get_client.return_value = MagicMock()
        pull_request_payload["action"] = "synchronize"

        response = client.post(
            "/webhook",
            headers={
                "Content-Type": "application/json",
                "X-GitHub-Event": "pull_request",
            },
            json=pull_request_payload,
        )
        assert response.status_code == 200


class TestIssuesEvent:
    """Tests for issues event handler."""

    @patch("app.get_github_client")
    def test_issue_opened(self, mock_get_client, client, issues_payload):
        """Issue opened event should be handled."""
        mock_get_client.return_value = MagicMock()

        response = client.post(
            "/webhook",
            headers={
                "Content-Type": "application/json",
                "X-GitHub-Event": "issues",
            },
            json=issues_payload,
        )
        assert response.status_code == 200
        assert response.json["status"] == "ok"

    @patch("app.get_github_client")
    def test_issue_closed(self, mock_get_client, client, issues_payload):
        """Issue closed event should be handled."""
        mock_get_client.return_value = MagicMock()
        issues_payload["action"] = "closed"
        issues_payload["issue"]["state"] = "closed"

        response = client.post(
            "/webhook",
            headers={
                "Content-Type": "application/json",
                "X-GitHub-Event": "issues",
            },
            json=issues_payload,
        )
        assert response.status_code == 200


class TestIssueCommentEvent:
    """Tests for issue_comment event handler."""

    @patch("app.get_github_client")
    def test_comment_created(self, mock_get_client, client, issue_comment_payload):
        """Comment created event should be handled."""
        mock_get_client.return_value = MagicMock()

        response = client.post(
            "/webhook",
            headers={
                "Content-Type": "application/json",
                "X-GitHub-Event": "issue_comment",
            },
            json=issue_comment_payload,
        )
        assert response.status_code == 200
        assert response.json["status"] == "ok"

    @patch("app.get_github_client")
    def test_comment_on_pr(self, mock_get_client, client, issue_comment_payload):
        """Comment on PR (not issue) should be handled."""
        mock_get_client.return_value = MagicMock()
        issue_comment_payload["issue"]["pull_request"] = {
            "url": "https://api.github.com/repos/test-org/test-repo/pulls/42"
        }

        response = client.post(
            "/webhook",
            headers={
                "Content-Type": "application/json",
                "X-GitHub-Event": "issue_comment",
            },
            json=issue_comment_payload,
        )
        assert response.status_code == 200


class TestUnknownEvent:
    """Tests for unknown event types."""

    @patch("app.get_github_client")
    def test_unknown_event_ignored(self, mock_get_client, client):
        """Unknown event types should be ignored gracefully."""
        mock_get_client.return_value = MagicMock()

        response = client.post(
            "/webhook",
            headers={
                "Content-Type": "application/json",
                "X-GitHub-Event": "unknown_event_type",
            },
            json={"action": "test", "installation": {"id": 12345678}},
        )
        assert response.status_code == 200
        assert response.json["status"] == "ignored"


class TestCorrelationId:
    """Tests for correlation ID (X-GitHub-Delivery) handling."""

    @patch("app.get_github_client")
    def test_delivery_id_logged(self, mock_get_client, client, push_payload, caplog):
        """Delivery ID should be included in logs."""
        mock_get_client.return_value = MagicMock()
        delivery_id = "unique-delivery-id-xyz"

        with caplog.at_level("INFO"):
            response = client.post(
                "/webhook",
                headers={
                    "Content-Type": "application/json",
                    "X-GitHub-Event": "push",
                    "X-GitHub-Delivery": delivery_id,
                },
                json=push_payload,
            )

        assert response.status_code == 200
        # Check that delivery ID appears in logs
        assert any(delivery_id in record.message for record in caplog.records)


class TestHandlerExceptionHandling:
    """Tests for handler exception handling in registry.dispatch()."""

    def test_dispatch_catches_handler_exception(self):
        """Registry.dispatch should catch handler exceptions and return error status."""
        from handlers import HandlerRegistry, BaseHandler

        class FailingHandler(BaseHandler):
            event_type = "test_fail"

            def handle(self):
                raise ValueError("Intentional test failure")

        registry = HandlerRegistry()
        registry.register(FailingHandler)

        result = registry.dispatch(
            "test_fail",
            None,  # github_client
            {"installation": {"id": 123}},  # payload
            "test-delivery-id",
        )

        assert result["status"] == "error"
        assert "Intentional test failure" in result["message"]
