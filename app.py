import hashlib
import hmac
import logging
import os

from flask import Flask, request, jsonify
from github import Auth, Github, GithubIntegration

from config import Config
from handlers import HandlerRegistry
from my_handlers import (
    MyPushHandler,
    MyPullRequestHandler,
    MyIssuesHandler,
    MyIssueCommentHandler,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
registry = HandlerRegistry()

# 사용자 핸들러 등록 (기본 핸들러를 덮어씀)
registry.register(MyPushHandler)
registry.register(MyPullRequestHandler)
registry.register(MyIssuesHandler)
registry.register(MyIssueCommentHandler)


def verify_signature(payload_body: bytes, signature: str) -> bool:
    """Verify the webhook signature from GitHub."""
    if not Config.GITHUB_WEBHOOK_SECRET:
        logger.warning("GITHUB_WEBHOOK_SECRET not set - signature verification disabled!")
        return True  # Skip verification if no secret configured

    if not signature:
        return False

    expected = "sha256=" + hmac.new(
        Config.GITHUB_WEBHOOK_SECRET.encode(),
        payload_body,
        hashlib.sha256,
    ).hexdigest()

    return hmac.compare_digest(expected, signature)


def get_github_client(installation_id: int) -> Github:
    """Get an authenticated GitHub client for the installation."""
    integration = GithubIntegration(
        integration_id=int(Config.GITHUB_APP_ID),
        private_key=Config.get_private_key(),
    )
    access_token = integration.get_access_token(installation_id).token
    return Github(auth=Auth.Token(access_token))


@app.route("/webhook", methods=["POST"])
def webhook():
    """Handle incoming GitHub webhooks."""
    delivery_id = request.headers.get("X-GitHub-Delivery", "unknown")
    signature = request.headers.get("X-Hub-Signature-256", "")

    if not verify_signature(request.data, signature):
        logger.warning(f"[{delivery_id}] Invalid signature")
        return jsonify({"error": "Invalid signature"}), 401

    event_type = request.headers.get("X-GitHub-Event", "")
    payload = request.json

    if not payload:
        logger.warning(f"[{delivery_id}] No payload")
        return jsonify({"error": "No payload"}), 400

    logger.info(f"[{delivery_id}] Received {event_type} event")

    # 헤더 출력
    if request.headers:
        logger.info(f"[{delivery_id}] Headers: {dict(request.headers)}")

    # 본문 출력
    if payload:
        logger.info(f"[{delivery_id}] Payload: {payload}")

    # Ping events don't require GitHub client authentication
    if event_type == "ping":
        result = registry.dispatch(event_type, None, payload, delivery_id)
    else:
        installation_id = payload.get("installation", {}).get("id")
        if not installation_id:
            logger.warning(f"[{delivery_id}] No installation ID")
            return jsonify({"error": "No installation ID"}), 400

        github_client = get_github_client(installation_id)
        result = registry.dispatch(event_type, github_client, payload, delivery_id)

    logger.info(f"[{delivery_id}] Completed with status: {result.get('status', 'unknown')}")
    return jsonify(result)


@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    debug_mode = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=3000, debug=debug_mode)
