import logging
from abc import ABC, abstractmethod
from typing import Any

from github import Github, GithubIntegration

logger = logging.getLogger(__name__)


class BaseHandler(ABC):
    """Base class for all GitHub event handlers.

    Subclass this and implement handle() to create a new event handler.
    """

    event_type: str = ""

    def __init__(self, github_client: Github | None, payload: dict[str, Any], delivery_id: str = "unknown"):
        self.github = github_client
        self.payload = payload
        self.delivery_id = delivery_id
        self.action = payload.get("action")
        self.sender = payload.get("sender", {})
        self.repository = payload.get("repository", {})

    @property
    def repo_full_name(self) -> str:
        return self.repository.get("full_name", "")

    @property
    def repo(self):
        """Get PyGithub Repository object."""
        if self.github and self.repo_full_name:
            return self.github.get_repo(self.repo_full_name)
        return None

    @abstractmethod
    def handle(self) -> dict[str, Any]:
        """Handle the event. Implement this in subclasses.

        Returns:
            dict with 'status' and optional 'message' keys.
        """
        pass

    def log(self, message: str) -> None:
        """Simple logging helper with correlation ID."""
        logger.info(f"[{self.delivery_id}] [{self.event_type}] {message}")
