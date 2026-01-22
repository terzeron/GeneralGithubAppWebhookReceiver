from typing import Any

from .base import BaseHandler


class PingHandler(BaseHandler):
    """Handler for ping events.

    Triggered when a webhook is first created to verify it's working.
    """

    event_type = "ping"

    @property
    def zen(self) -> str:
        """GitHub Zen message."""
        return self.payload.get("zen", "")

    @property
    def hook_id(self) -> int:
        """Webhook ID."""
        return self.payload.get("hook_id", 0)

    def handle(self) -> dict[str, Any]:
        """Handle ping event."""
        self.log(f"Webhook configured: hook_id={self.hook_id}, zen='{self.zen}'")
        return {
            "status": "ok",
            "message": f"Pong! Webhook {self.hook_id} is configured correctly.",
        }
