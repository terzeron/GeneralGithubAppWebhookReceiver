from typing import Any

from .base import BaseHandler


class PushHandler(BaseHandler):
    """Handler for push events.

    Triggered when commits are pushed to a repository.
    """

    event_type = "push"

    @property
    def ref(self) -> str:
        return self.payload.get("ref", "")

    @property
    def branch(self) -> str:
        """Extract branch name from ref."""
        ref = self.ref
        if ref.startswith("refs/heads/"):
            return ref[len("refs/heads/"):]
        return ref

    @property
    def commits(self) -> list[dict]:
        return self.payload.get("commits", [])

    @property
    def before(self) -> str:
        return self.payload.get("before", "")

    @property
    def after(self) -> str:
        return self.payload.get("after", "")

    def handle(self) -> dict[str, Any]:
        """Handle push event. Override this method to implement your logic."""
        self.log(f"Push to {self.branch}: {len(self.commits)} commit(s)")
        return {
            "status": "ok",
            "message": f"Received push to {self.branch}",
        }
