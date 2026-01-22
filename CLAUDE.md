# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

GitHub App built with Flask and PyGithub. Receives webhook events from GitHub and dispatches them to event-specific handlers.

## Build and Development Commands

```bash
# Install dependencies
uv sync

# Install dev dependencies (pytest)
uv sync --extra dev

# Run the app (local)
uv run python app.py

# Build Docker image
docker build -t github-app:latest .

# Deploy to Kubernetes
kubectl apply -f k8s/deployment.yaml
```

## Testing

```bash
# Run pytest (recommended)
uv run pytest

# Run pytest with coverage
uv run pytest --cov=. --cov-report=term-missing

# Run curl-based integration tests (requires running server)
./test.sh                              # localhost:3000, no secret
./test.sh http://localhost:3000        # custom URL
./test.sh http://localhost:3000 secret # with webhook secret
```

## Configuration

Copy `.env.example` to `.env` and set:
- `GITHUB_APP_ID`: Your GitHub App ID
- `GITHUB_PRIVATE_KEY_PATH`: Path to your private key PEM file
- `GITHUB_WEBHOOK_SECRET`: Webhook secret for signature verification

## Architecture

```
app.py              # Flask 웹서버 (수정 불필요)
config.py           # 환경 설정 (수정 불필요)
my_handlers.py      # ⭐ 비즈니스 로직 구현 (이 파일만 수정)
handlers/           # 프레임워크 코드 (수정 불필요)
```

### 비즈니스 로직 구현

`my_handlers.py`에서 필요한 핸들러의 `handle()` 메서드만 구현하면 됩니다.

각 핸들러에서 사용 가능한 속성:
- **공통**: `self.github`, `self.payload`, `self.action`, `self.repo`, `self.sender`
- **PushHandler**: `self.branch`, `self.commits`, `self.before`, `self.after`
- **PullRequestHandler**: `self.pr_number`, `self.pr_title`, `self.get_pr()`
- **IssuesHandler**: `self.issue_number`, `self.issue_title`, `self.get_issue()`
- **IssueCommentHandler**: `self.comment_body`, `self.is_pull_request`, `self.get_issue()`

### 새로운 이벤트 타입 추가

`my_handlers.py`에 새 핸들러 추가 후 `app.py`에서 `registry.register()`로 등록.
