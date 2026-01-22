from typing import Any

from .base import BaseHandler


class IssuesHandler(BaseHandler):
    """Handler for issues events.

    Triggered when an issue is opened, closed, labeled, etc.
    """

    event_type = "issues"

    @property
    def issue(self) -> dict:
        return self.payload.get("issue", {})

    @property
    def issue_number(self) -> int:
        return self.issue.get("number", 0)

    @property
    def issue_title(self) -> str:
        return self.issue.get("title", "")

    @property
    def issue_body(self) -> str:
        return self.issue.get("body", "")

    @property
    def labels(self) -> list[dict]:
        return self.issue.get("labels", [])

    def get_issue(self):
        """Get PyGithub Issue object."""
        if self.repo and self.issue_number:
            return self.repo.get_issue(self.issue_number)
        return None

    def handle(self) -> dict[str, Any]:
        """Handle issues event. Override this method to implement your logic."""
        self.log(f"Issue #{self.issue_number} {self.action}: {self.issue_title}")
        return {
            "status": "ok",
            "message": f"Received issue {self.action} event",
        }
