from typing import Any

from .base import BaseHandler


class PullRequestHandler(BaseHandler):
    """Handler for pull_request events.

    Triggered when a PR is opened, closed, synchronized, etc.
    """

    event_type = "pull_request"

    @property
    def pull_request(self) -> dict:
        return self.payload.get("pull_request", {})

    @property
    def pr_number(self) -> int:
        return self.pull_request.get("number", 0)

    @property
    def pr_title(self) -> str:
        return self.pull_request.get("title", "")

    @property
    def pr_body(self) -> str:
        return self.pull_request.get("body", "")

    @property
    def head_branch(self) -> str:
        return self.pull_request.get("head", {}).get("ref", "")

    @property
    def base_branch(self) -> str:
        return self.pull_request.get("base", {}).get("ref", "")

    def get_pr(self):
        """Get PyGithub PullRequest object."""
        if self.repo and self.pr_number:
            return self.repo.get_pull(self.pr_number)
        return None

    def handle(self) -> dict[str, Any]:
        """Handle pull_request event. Override this method to implement your logic."""
        self.log(f"PR #{self.pr_number} {self.action}: {self.pr_title}")
        return {
            "status": "ok",
            "message": f"Received PR {self.action} event",
        }
