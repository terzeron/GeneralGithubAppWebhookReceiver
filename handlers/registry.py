import logging
from typing import Any, Type

from github import Github

from .base import BaseHandler
from .push import PushHandler
from .pull_request import PullRequestHandler
from .issues import IssuesHandler
from .issue_comment import IssueCommentHandler
from .ping import PingHandler

logger = logging.getLogger(__name__)


class HandlerRegistry:
    """Registry for event handlers.

    Manages handler registration and dispatching events to appropriate handlers.
    """

    def __init__(self):
        self._handlers: dict[str, Type[BaseHandler]] = {}
        self._register_default_handlers()

    def _register_default_handlers(self) -> None:
        """Register built-in handlers."""
        self.register(PushHandler)
        self.register(PullRequestHandler)
        self.register(IssuesHandler)
        self.register(IssueCommentHandler)
        self.register(PingHandler)

    def register(self, handler_class: Type[BaseHandler]) -> None:
        """Register a handler for an event type.

        Args:
            handler_class: Handler class (must have event_type attribute).
        """
        event_type = handler_class.event_type
        if not event_type:
            raise ValueError(f"Handler {handler_class.__name__} has no event_type")
        self._handlers[event_type] = handler_class

    def unregister(self, event_type: str) -> None:
        """Unregister a handler for an event type."""
        self._handlers.pop(event_type, None)

    def get_handler(
        self,
        event_type: str,
        github_client: Github,
        payload: dict[str, Any],
        delivery_id: str = "unknown",
    ) -> BaseHandler | None:
        """Get a handler instance for the given event type.

        Args:
            event_type: GitHub event type (e.g., 'push', 'pull_request').
            github_client: Authenticated PyGithub client.
            payload: Event payload from webhook.
            delivery_id: GitHub delivery ID for correlation.

        Returns:
            Handler instance or None if no handler registered.
        """
        handler_class = self._handlers.get(event_type)
        if handler_class:
            return handler_class(github_client, payload, delivery_id)
        return None

    def dispatch(
        self,
        event_type: str,
        github_client: Github,
        payload: dict[str, Any],
        delivery_id: str = "unknown",
    ) -> dict[str, Any]:
        """Dispatch an event to its handler.

        Args:
            event_type: GitHub event type.
            github_client: Authenticated PyGithub client.
            payload: Event payload from webhook.
            delivery_id: GitHub delivery ID for correlation.

        Returns:
            Handler result or error dict if no handler found.
        """
        handler = self.get_handler(event_type, github_client, payload, delivery_id)
        if handler:
            try:
                return handler.handle()
            except Exception as e:
                logger.exception(f"[{delivery_id}] Handler error for {event_type}: {e}")
                return {"status": "error", "message": str(e)}
        return {
            "status": "ignored",
            "message": f"No handler for event type: {event_type}",
        }

    @property
    def registered_events(self) -> list[str]:
        """List of registered event types."""
        return list(self._handlers.keys())
