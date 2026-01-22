from typing import Any

from .base import BaseHandler


class IssueCommentHandler(BaseHandler):
    """Handler for issue_comment events.

    Triggered when a comment is created, edited, or deleted on an issue or PR.
    """

    event_type = "issue_comment"

    @property
    def issue(self) -> dict:
        return self.payload.get("issue", {})

    @property
    def comment(self) -> dict:
        return self.payload.get("comment", {})

    @property
    def issue_number(self) -> int:
        return self.issue.get("number", 0)

    @property
    def comment_body(self) -> str:
        return self.comment.get("body", "")

    @property
    def comment_id(self) -> int:
        return self.comment.get("id", 0)

    @property
    def is_pull_request(self) -> bool:
        """Check if the comment is on a PR (not a regular issue)."""
        return "pull_request" in self.issue

    def get_issue(self):
        """Get PyGithub Issue object."""
        if self.repo and self.issue_number:
            return self.repo.get_issue(self.issue_number)
        return None

    def handle(self) -> dict[str, Any]:
        """Handle issue_comment event. Override this method to implement your logic."""
        target = "PR" if self.is_pull_request else "Issue"
        self.log(f"Comment {self.action} on {target} #{self.issue_number}")
        return {
            "status": "ok",
            "message": f"Received comment {self.action} event",
        }
