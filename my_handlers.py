"""
사용자 비즈니스 로직을 여기에 구현하세요.

이 파일만 수정하면 됩니다. 다른 파일은 건드릴 필요 없습니다.
"""

from typing import Any

from handlers import (
    PushHandler,
    PullRequestHandler,
    IssuesHandler,
    IssueCommentHandler,
)


class MyPushHandler(PushHandler):
    """Push 이벤트 처리."""

    def handle(self) -> dict[str, Any]:
        self.log(f"repo={self.repo_full_name}, branch={self.branch}, commits={len(self.commits)}")
        return {"status": "ok"}


class MyPullRequestHandler(PullRequestHandler):
    """PR 이벤트 처리."""

    def handle(self) -> dict[str, Any]:
        self.log(f"repo={self.repo_full_name}, action={self.action}, pr=#{self.pr_number} {self.pr_title}")
        return {"status": "ok"}


class MyIssuesHandler(IssuesHandler):
    """Issue 이벤트 처리."""

    def handle(self) -> dict[str, Any]:
        self.log(f"repo={self.repo_full_name}, action={self.action}, issue=#{self.issue_number} {self.issue_title}")
        return {"status": "ok"}


class MyIssueCommentHandler(IssueCommentHandler):
    """댓글 이벤트 처리."""

    def handle(self) -> dict[str, Any]:
        self.log(f"repo={self.repo_full_name}, action={self.action}, comment on #{self.issue_number}")
        return {"status": "ok"}
