# GitHub App Webhook Receiver Framework

A Flask-based framework for building GitHub App webhook receivers with easy Kubernetes deployment.

GitHub App 웹훅 수신기를 쉽게 개발하고 Kubernetes에 배포할 수 있는 Flask 기반 프레임워크입니다.

---

## Table of Contents / 목차

- [English](#english)
- [한국어](#한국어)

---

# English

## Overview

This project provides a **framework-like structure** for developers who are new to building GitHub App webhook receivers. It includes:

- Pre-built event handlers (push, pull_request, issues, issue_comment)
- Simple business logic customization (edit only `my_handlers.py`)
- Ready-to-use Kubernetes manifests
- Docker containerization support

## Architecture

```
.
├── app.py              # Flask web server (no modification needed)
├── config.py           # Environment configuration (no modification needed)
├── my_handlers.py      # ⭐ YOUR BUSINESS LOGIC GOES HERE
├── handlers/           # Framework handlers (no modification needed)
│   ├── base.py         # Base handler class
│   ├── push.py         # Push event handler
│   ├── pull_request.py # PR event handler
│   ├── issues.py       # Issues event handler
│   ├── issue_comment.py# Comment event handler
│   └── registry.py     # Handler registry
├── k8s/
│   ├── deployment.yaml.example  # K8s manifest template
│   └── gateway.yaml    # Gateway/Ingress configuration (Traefik)
└── Dockerfile
```

## Prerequisites

- Python 3.13+
- [uv](https://github.com/astral-sh/uv) package manager
- Docker
- Kubernetes cluster (for deployment)
- GitHub App (see [Creating a GitHub App](#1-create-a-github-app))

### Installing uv

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# Or via pip
pip install uv
```

## Quick Start

### 1. Create a GitHub App

1. Go to https://github.com/settings/apps (for personal) or `https://github.com/organizations/YOUR-ORG/settings/apps` (for organization)

2. Click **"New GitHub App"** button

3. Fill in the required fields:
   - **GitHub App name**: Your app name (must be unique across GitHub)
   - **Homepage URL**: Your website or repository URL (e.g., `https://github.com/your-username/your-repo`)
   - **Webhook URL**: Your server URL + `/webhook`
     - For production: `https://your-domain.com/webhook`
     - For local development: Use ngrok or smee.io (see [Local Development with Webhook Tunneling](#local-development-with-webhook-tunneling))
   - **Webhook secret**: Generate a secure random string:
     ```bash
     # Generate a random secret (run in terminal)
     openssl rand -hex 32
     ```
     Copy the output and paste it here. **Save this value** - you'll need it later.

4. Set **Permissions** (Repository permissions section):
   - `Contents`: Read-only (for push events)
   - `Issues`: Read & write (for issues events)
   - `Pull requests`: Read & write (for PR events)
   - `Metadata`: Read-only (required, auto-selected)

5. **Subscribe to events** (at the bottom of permissions):
   - Check: `Push`, `Pull request`, `Issues`, `Issue comment`

6. Select **"Only on this account"** for "Where can this GitHub App be installed?"

7. Click **"Create GitHub App"**

8. After creation, you'll see the app settings page. **Note down these values**:
   - **App ID**: Displayed at the top of the page, under "About" section (e.g., `App ID: 123456`)

9. **Generate a Private Key**:
   - Scroll down to "Private keys" section
   - Click **"Generate a private key"** button
   - A `.pem` file will be automatically downloaded (e.g., `your-app-name.2024-01-01.private-key.pem`)
   - **Keep this file safe** - you cannot download it again!

10. **Install the App on your repository**:
    - Go to the left sidebar, click **"Install App"**
    - Select your account or organization
    - Choose **"Only select repositories"** and select the repositories you want
    - Click **"Install"**

### 2. Local Development Setup

#### Clone and install dependencies

```bash
git clone https://github.com/your-username/GeneralGithubAppWebhookReceiver.git
cd GeneralGithubAppWebhookReceiver

# Install dependencies
uv sync
```

#### Security: Update .gitignore

Make sure sensitive files are not committed:

```bash
# Check .gitignore includes these patterns
cat .gitignore
```

Your `.gitignore` should contain:
```
.env
*.pem
```

If not, add them:
```bash
echo ".env" >> .gitignore
echo "*.pem" >> .gitignore
```

#### Create `.env` file

1. Copy your downloaded `.pem` file to the project root:
   ```bash
   cp ~/Downloads/your-app-name.2024-01-01.private-key.pem ./
   ```

2. Create a `.env` file in the project root:
   ```bash
   # .env
   GITHUB_APP_ID=123456                                    # Your App ID from step 8
   GITHUB_PRIVATE_KEY_PATH=your-app-name.2024-01-01.private-key.pem  # Your .pem filename
   GITHUB_WEBHOOK_SECRET=abc123...your-secret...def456    # The secret from step 3
   ```

| Variable | Description | Where to find |
|----------|-------------|---------------|
| `GITHUB_APP_ID` | Your GitHub App's numeric ID | App settings page → "About" section |
| `GITHUB_PRIVATE_KEY_PATH` | Filename of your `.pem` file in project root | Downloaded file from step 9 |
| `GITHUB_WEBHOOK_SECRET` | Webhook secret for signature verification | The value you generated in step 3 |

> **Note**: `GITHUB_WEBHOOK_SECRET` is optional. If not set, signature verification is disabled. This is useful for local testing but **not recommended for production**.

#### Run locally

```bash
uv run python app.py
```

The server starts at `http://localhost:3000`.

#### Local Development with Webhook Tunneling

GitHub cannot send webhooks to `localhost`. Use one of these tunneling services:

**Option A: Using smee.io (Recommended for beginners)**

1. Go to https://smee.io and click "Start a new channel"
2. Copy the webhook proxy URL (e.g., `https://smee.io/abcd1234`)
3. Update your GitHub App's Webhook URL to this smee.io URL
4. Install and run smee client:
   ```bash
   npm install -g smee-client
   smee -u https://smee.io/abcd1234 -t http://localhost:3000/webhook
   ```

**Option B: Using ngrok**

1. Install ngrok: https://ngrok.com/download
2. Run ngrok:
   ```bash
   ngrok http 3000
   ```
3. Copy the HTTPS URL (e.g., `https://abc123.ngrok.io`)
4. Update your GitHub App's Webhook URL to `https://abc123.ngrok.io/webhook`

### 3. Customize Your Handlers

Edit `my_handlers.py` to implement your business logic:

```python
class MyPushHandler(PushHandler):
    """Handle push events."""

    def handle(self) -> dict[str, Any]:
        # Available properties:
        # - self.github: PyGithub client
        # - self.repo: Repository object
        # - self.branch: Branch name
        # - self.commits: List of commits
        # - self.sender: User who triggered the event

        self.log(f"Push to {self.branch} with {len(self.commits)} commits")

        # Example: Add a comment to the latest commit
        # commit = self.repo.get_commit(self.after)
        # commit.create_comment("Thanks for the contribution!")

        return {"status": "ok"}
```

#### Available Handler Properties

| Handler | Properties |
|---------|------------|
| **All Handlers** | `self.github`, `self.payload`, `self.action`, `self.repo`, `self.sender` |
| **PushHandler** | `self.branch`, `self.commits`, `self.before`, `self.after` |
| **PullRequestHandler** | `self.pr_number`, `self.pr_title`, `self.get_pr()` |
| **IssuesHandler** | `self.issue_number`, `self.issue_title`, `self.get_issue()` |
| **IssueCommentHandler** | `self.comment_body`, `self.is_pull_request`, `self.get_issue()` |

#### Real-World Examples

**Example 1: Auto-label PRs based on files changed**

```python
class MyPullRequestHandler(PullRequestHandler):
    def handle(self) -> dict[str, Any]:
        if self.action != "opened":
            return {"status": "skipped"}

        pr = self.get_pr()
        files = [f.filename for f in pr.get_files()]

        labels = []
        if any(f.endswith('.py') for f in files):
            labels.append('python')
        if any(f.startswith('docs/') for f in files):
            labels.append('documentation')
        if any(f.startswith('tests/') for f in files):
            labels.append('tests')

        if labels:
            pr.add_to_labels(*labels)
            self.log(f"Added labels: {labels}")

        return {"status": "ok"}
```

**Example 2: Welcome first-time contributors**

```python
class MyIssuesHandler(IssuesHandler):
    def handle(self) -> dict[str, Any]:
        if self.action != "opened":
            return {"status": "skipped"}

        issue = self.get_issue()
        author = issue.user.login

        # Check if this is their first issue
        issues = self.repo.get_issues(creator=author, state='all')
        if issues.totalCount == 1:
            issue.create_comment(
                f"Welcome @{author}! Thanks for opening your first issue. "
                "We'll review it shortly."
            )
            self.log(f"Welcomed first-time contributor: {author}")

        return {"status": "ok"}
```

#### Adding New Event Types

To handle a new event type (e.g., `release`):

1. Create a new handler in `my_handlers.py`:
   ```python
   from handlers import BaseHandler

   class MyReleaseHandler(BaseHandler):
       event_type = "release"

       def handle(self) -> dict[str, Any]:
           release_name = self.payload.get("release", {}).get("name")
           self.log(f"Release: {release_name}")
           return {"status": "ok"}
   ```

2. Register it in `app.py`:
   ```python
   from my_handlers import MyReleaseHandler
   registry.register(MyReleaseHandler)
   ```

3. Subscribe to the `release` event in your GitHub App settings.

### 4. Docker Build and Push

#### Build the image

```bash
# Build with tag
docker build -t your-registry.com/github-app:latest .

# Example with version tag
docker build -t your-registry.com/github-app:v1.0.0 .
```

#### Push to registry

**Private Registry:**
```bash
docker login your-registry.com
docker push your-registry.com/github-app:latest
```

**Docker Hub:**
```bash
docker login
docker tag github-app:latest your-dockerhub-username/github-app:latest
docker push your-dockerhub-username/github-app:latest
```

**GitHub Container Registry (ghcr.io):**
```bash
# Create a Personal Access Token with write:packages permission
echo $GITHUB_TOKEN | docker login ghcr.io -u your-username --password-stdin
docker tag github-app:latest ghcr.io/your-username/github-app:latest
docker push ghcr.io/your-username/github-app:latest
```

### 5. Kubernetes Deployment

#### Step 1: Copy and edit the manifest

```bash
cp k8s/deployment.yaml.example k8s/deployment.yaml
```

#### Step 2: Edit `k8s/deployment.yaml`

Replace the following values:

```yaml
# 1. Secret section - Update these values
apiVersion: v1
kind: Secret
metadata:
  name: github-app-secret
  namespace: github
stringData:
  GITHUB_APP_ID: "123456"                    # ← Your GitHub App ID
  GITHUB_WEBHOOK_SECRET: "your-secret-here"  # ← Your webhook secret
  private-key.pem: |
    -----BEGIN RSA PRIVATE KEY-----
    MIIEpAIBAAKCAQEA...                      # ← Paste ENTIRE content of your .pem file
    ...
    -----END RSA PRIVATE KEY-----

---
# 2. Deployment section - Update image
spec:
  containers:
    - name: github-app
      image: your-registry.com/github-app:latest  # ← Your image URL
```

| Field to Replace | Location | Description |
|-----------------|----------|-------------|
| `GITHUB_APP_ID` | Secret.stringData | Your GitHub App's numeric ID |
| `GITHUB_WEBHOOK_SECRET` | Secret.stringData | Your webhook secret |
| `private-key.pem` | Secret.stringData | **Full content** of your `.pem` file (including BEGIN/END lines) |
| `image` | Deployment.spec.containers | Your Docker image URL |

#### Step 3: Deploy to Kubernetes

```bash
# Apply the deployment (namespace is created automatically)
kubectl apply -f k8s/deployment.yaml

# Check if namespace was created
kubectl get namespace github

# Check deployment status
kubectl get pods -n github

# Wait for pod to be ready
kubectl wait --for=condition=ready pod -l app=github-app -n github --timeout=60s
```

#### Step 4: Configure Ingress/Gateway

> **Note**: The included `gateway.yaml` is configured for **Traefik** with cert-manager. If you use nginx-ingress or another ingress controller, you'll need to create your own Ingress resource.

**For Traefik users:**

Edit `k8s/gateway.yaml` and update:

```yaml
# Update hostname to your domain (appears in multiple places)
hostname: your-domain.com

# Update certificate issuer if you use a different one
issuerRef:
  name: letsencrypt-prod  # or your ClusterIssuer name
  kind: ClusterIssuer
```

```bash
kubectl apply -f k8s/gateway.yaml
```

**For nginx-ingress users:**

Create a new file `k8s/ingress-nginx.yaml`:

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: github-app-ingress
  namespace: github
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt-prod
spec:
  ingressClassName: nginx
  tls:
    - hosts:
        - your-domain.com
      secretName: github-app-tls
  rules:
    - host: your-domain.com
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: github-app
                port:
                  number: 80
```

```bash
kubectl apply -f k8s/ingress-nginx.yaml
```

#### Step 5: Update GitHub App Webhook URL

After deployment, update your GitHub App's Webhook URL to your production domain:
1. Go to your GitHub App settings
2. Change Webhook URL to `https://your-domain.com/webhook`
3. Click "Save changes"

### 6. Operations

#### View logs

```bash
# Stream logs in real-time
kubectl logs -f deployment/github-app -n github

# View last 100 lines
kubectl logs deployment/github-app -n github --tail=100

# View logs from all pods (if replicas > 1)
kubectl logs -f -l app=github-app -n github
```

#### Restart/Update deployment

```bash
# Restart pods (after config change)
kubectl rollout restart deployment/github-app -n github

# Watch rollout status
kubectl rollout status deployment/github-app -n github

# Rollback if needed
kubectl rollout undo deployment/github-app -n github
```

#### Scale replicas

```bash
kubectl scale deployment/github-app -n github --replicas=3
```

#### Update to new image version

```bash
# After pushing a new image
kubectl set image deployment/github-app -n github github-app=your-registry.com/github-app:v1.1.0

# Or edit and apply the manifest
kubectl apply -f k8s/deployment.yaml
```

### 7. Testing

#### Run unit tests

```bash
# Install dev dependencies first
uv sync --extra dev

# Run tests
uv run pytest

# Run with coverage
uv run pytest --cov=. --cov-report=term-missing
```

#### Integration test (with running server)

```bash
# Basic test (localhost:3000, no signature verification)
./test.sh

# Custom URL
./test.sh http://localhost:3000

# With webhook secret
./test.sh http://localhost:3000 your-webhook-secret
```

#### Verify webhook delivery in GitHub

1. Go to your GitHub App settings
2. Click **"Advanced"** in the left sidebar
3. View **"Recent Deliveries"** to see webhook history
4. Click on any delivery to see request/response details

---

# 한국어

## 개요

이 프로젝트는 **GitHub App 웹훅 수신기를 처음 개발하는 분들**을 위한 프레임워크입니다. 다음을 제공합니다:

- 미리 구현된 이벤트 핸들러 (push, pull_request, issues, issue_comment)
- 간단한 비즈니스 로직 커스터마이징 (`my_handlers.py`만 수정)
- 바로 사용 가능한 Kubernetes 매니페스트
- Docker 컨테이너화 지원

## 아키텍처

```
.
├── app.py              # Flask 웹서버 (수정 불필요)
├── config.py           # 환경 설정 (수정 불필요)
├── my_handlers.py      # ⭐ 비즈니스 로직 구현 (이 파일만 수정!)
├── handlers/           # 프레임워크 핸들러 (수정 불필요)
│   ├── base.py         # 기본 핸들러 클래스
│   ├── push.py         # Push 이벤트 핸들러
│   ├── pull_request.py # PR 이벤트 핸들러
│   ├── issues.py       # Issue 이벤트 핸들러
│   ├── issue_comment.py# 댓글 이벤트 핸들러
│   └── registry.py     # 핸들러 레지스트리
├── k8s/
│   ├── deployment.yaml.example  # K8s 매니페스트 템플릿
│   └── gateway.yaml    # Gateway/Ingress 설정 (Traefik용)
└── Dockerfile
```

## 사전 요구사항

- Python 3.13+
- [uv](https://github.com/astral-sh/uv) 패키지 매니저
- Docker
- Kubernetes 클러스터 (배포용)
- GitHub App (아래 가이드 참조)

### uv 설치

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# 또는 pip으로 설치
pip install uv
```

## 빠른 시작

### 1. GitHub App 생성

1. https://github.com/settings/apps (개인) 또는 `https://github.com/organizations/조직명/settings/apps` (조직)으로 이동

2. **"New GitHub App"** 버튼 클릭

3. 필수 필드 입력:
   - **GitHub App name**: 앱 이름 (GitHub 전체에서 고유해야 함)
   - **Homepage URL**: 웹사이트 또는 저장소 URL (예: `https://github.com/your-username/your-repo`)
   - **Webhook URL**: 서버 URL + `/webhook`
     - 운영 환경: `https://your-domain.com/webhook`
     - 로컬 개발: ngrok 또는 smee.io 사용 ([로컬 개발 웹훅 터널링](#로컬-개발-웹훅-터널링) 참조)
   - **Webhook secret**: 보안 랜덤 문자열 생성:
     ```bash
     # 터미널에서 랜덤 시크릿 생성
     openssl rand -hex 32
     ```
     출력값을 복사해서 붙여넣으세요. **이 값을 저장해두세요** - 나중에 필요합니다.

4. **권한 설정** (Repository permissions 섹션):
   - `Contents`: Read-only (push 이벤트용)
   - `Issues`: Read & write (issues 이벤트용)
   - `Pull requests`: Read & write (PR 이벤트용)
   - `Metadata`: Read-only (필수, 자동 선택됨)

5. **이벤트 구독** (권한 설정 아래):
   - 체크: `Push`, `Pull request`, `Issues`, `Issue comment`

6. "Where can this GitHub App be installed?"에서 **"Only on this account"** 선택

7. **"Create GitHub App"** 클릭

8. 생성 후 앱 설정 페이지가 표시됩니다. **다음 값들을 기록하세요**:
   - **App ID**: 페이지 상단 "About" 섹션에 표시됨 (예: `App ID: 123456`)

9. **Private Key 생성**:
   - 페이지 아래로 스크롤하여 "Private keys" 섹션 찾기
   - **"Generate a private key"** 버튼 클릭
   - `.pem` 파일이 자동으로 다운로드됨 (예: `your-app-name.2024-01-01.private-key.pem`)
   - **이 파일을 안전하게 보관하세요** - 다시 다운로드할 수 없습니다!

10. **저장소에 앱 설치**:
    - 왼쪽 사이드바에서 **"Install App"** 클릭
    - 계정 또는 조직 선택
    - **"Only select repositories"** 선택 후 원하는 저장소 선택
    - **"Install"** 클릭

### 2. 로컬 개발 환경 설정

#### 클론 및 의존성 설치

```bash
git clone https://github.com/your-username/GeneralGithubAppWebhookReceiver.git
cd GeneralGithubAppWebhookReceiver

# 의존성 설치
uv sync
```

#### 보안: .gitignore 확인

민감한 파일이 커밋되지 않도록 확인:

```bash
# .gitignore에 다음 패턴이 있는지 확인
cat .gitignore
```

`.gitignore`에 다음이 포함되어야 합니다:
```
.env
*.pem
```

없다면 추가:
```bash
echo ".env" >> .gitignore
echo "*.pem" >> .gitignore
```

#### `.env` 파일 생성

1. 다운로드한 `.pem` 파일을 프로젝트 루트로 복사:
   ```bash
   cp ~/Downloads/your-app-name.2024-01-01.private-key.pem ./
   ```

2. 프로젝트 루트에 `.env` 파일 생성:
   ```bash
   # .env
   GITHUB_APP_ID=123456                                    # 8단계에서 확인한 App ID
   GITHUB_PRIVATE_KEY_PATH=your-app-name.2024-01-01.private-key.pem  # .pem 파일명
   GITHUB_WEBHOOK_SECRET=abc123...your-secret...def456    # 3단계에서 생성한 시크릿
   ```

| 변수 | 설명 | 찾는 위치 |
|------|------|----------|
| `GITHUB_APP_ID` | GitHub App의 숫자 ID | 앱 설정 페이지 → "About" 섹션 |
| `GITHUB_PRIVATE_KEY_PATH` | 프로젝트 루트에 있는 `.pem` 파일명 | 9단계에서 다운로드한 파일 |
| `GITHUB_WEBHOOK_SECRET` | 서명 검증용 Webhook secret | 3단계에서 생성한 값 |

> **참고**: `GITHUB_WEBHOOK_SECRET`은 선택사항입니다. 설정하지 않으면 서명 검증이 비활성화됩니다. 로컬 테스트에는 유용하지만 **운영 환경에서는 권장하지 않습니다**.

#### 로컬 실행

```bash
uv run python app.py
```

서버가 `http://localhost:3000`에서 시작됩니다.

#### 로컬 개발 웹훅 터널링

GitHub는 `localhost`로 웹훅을 보낼 수 없습니다. 다음 터널링 서비스 중 하나를 사용하세요:

**방법 A: smee.io 사용 (초보자 권장)**

1. https://smee.io 접속 후 "Start a new channel" 클릭
2. 웹훅 프록시 URL 복사 (예: `https://smee.io/abcd1234`)
3. GitHub App의 Webhook URL을 이 smee.io URL로 변경
4. smee 클라이언트 설치 및 실행:
   ```bash
   npm install -g smee-client
   smee -u https://smee.io/abcd1234 -t http://localhost:3000/webhook
   ```

**방법 B: ngrok 사용**

1. ngrok 설치: https://ngrok.com/download
2. ngrok 실행:
   ```bash
   ngrok http 3000
   ```
3. HTTPS URL 복사 (예: `https://abc123.ngrok.io`)
4. GitHub App의 Webhook URL을 `https://abc123.ngrok.io/webhook`으로 변경

### 3. 핸들러 커스터마이징

`my_handlers.py`를 수정하여 비즈니스 로직 구현:

```python
class MyPushHandler(PushHandler):
    """Push 이벤트 처리."""

    def handle(self) -> dict[str, Any]:
        # 사용 가능한 속성:
        # - self.github: PyGithub 클라이언트
        # - self.repo: Repository 객체
        # - self.branch: 브랜치 이름
        # - self.commits: 커밋 목록
        # - self.sender: 이벤트를 트리거한 사용자

        self.log(f"{self.branch} 브랜치에 {len(self.commits)}개 커밋 푸시됨")

        # 예시: 최신 커밋에 코멘트 추가
        # commit = self.repo.get_commit(self.after)
        # commit.create_comment("기여해주셔서 감사합니다!")

        return {"status": "ok"}
```

#### 핸들러별 사용 가능한 속성

| 핸들러 | 속성 |
|--------|------|
| **모든 핸들러** | `self.github`, `self.payload`, `self.action`, `self.repo`, `self.sender` |
| **PushHandler** | `self.branch`, `self.commits`, `self.before`, `self.after` |
| **PullRequestHandler** | `self.pr_number`, `self.pr_title`, `self.get_pr()` |
| **IssuesHandler** | `self.issue_number`, `self.issue_title`, `self.get_issue()` |
| **IssueCommentHandler** | `self.comment_body`, `self.is_pull_request`, `self.get_issue()` |

#### 실제 사용 예시

**예시 1: 변경된 파일에 따라 PR에 자동 라벨 추가**

```python
class MyPullRequestHandler(PullRequestHandler):
    def handle(self) -> dict[str, Any]:
        if self.action != "opened":
            return {"status": "skipped"}

        pr = self.get_pr()
        files = [f.filename for f in pr.get_files()]

        labels = []
        if any(f.endswith('.py') for f in files):
            labels.append('python')
        if any(f.startswith('docs/') for f in files):
            labels.append('documentation')
        if any(f.startswith('tests/') for f in files):
            labels.append('tests')

        if labels:
            pr.add_to_labels(*labels)
            self.log(f"라벨 추가됨: {labels}")

        return {"status": "ok"}
```

**예시 2: 첫 기여자 환영 메시지**

```python
class MyIssuesHandler(IssuesHandler):
    def handle(self) -> dict[str, Any]:
        if self.action != "opened":
            return {"status": "skipped"}

        issue = self.get_issue()
        author = issue.user.login

        # 첫 번째 이슈인지 확인
        issues = self.repo.get_issues(creator=author, state='all')
        if issues.totalCount == 1:
            issue.create_comment(
                f"환영합니다 @{author}! 첫 번째 이슈를 열어주셔서 감사합니다. "
                "곧 검토하겠습니다."
            )
            self.log(f"첫 기여자 환영: {author}")

        return {"status": "ok"}
```

#### 새로운 이벤트 타입 추가

새 이벤트 타입(예: `release`)을 처리하려면:

1. `my_handlers.py`에 새 핸들러 생성:
   ```python
   from handlers import BaseHandler

   class MyReleaseHandler(BaseHandler):
       event_type = "release"

       def handle(self) -> dict[str, Any]:
           release_name = self.payload.get("release", {}).get("name")
           self.log(f"릴리스: {release_name}")
           return {"status": "ok"}
   ```

2. `app.py`에 등록:
   ```python
   from my_handlers import MyReleaseHandler
   registry.register(MyReleaseHandler)
   ```

3. GitHub App 설정에서 `release` 이벤트 구독 추가

### 4. Docker 빌드 및 푸시

#### 이미지 빌드

```bash
# 태그와 함께 빌드
docker build -t your-registry.com/github-app:latest .

# 버전 태그 예시
docker build -t your-registry.com/github-app:v1.0.0 .
```

#### 레지스트리에 푸시

**프라이빗 레지스트리:**
```bash
docker login your-registry.com
docker push your-registry.com/github-app:latest
```

**Docker Hub:**
```bash
docker login
docker tag github-app:latest your-dockerhub-username/github-app:latest
docker push your-dockerhub-username/github-app:latest
```

**GitHub Container Registry (ghcr.io):**
```bash
# write:packages 권한이 있는 Personal Access Token 생성 필요
echo $GITHUB_TOKEN | docker login ghcr.io -u your-username --password-stdin
docker tag github-app:latest ghcr.io/your-username/github-app:latest
docker push ghcr.io/your-username/github-app:latest
```

### 5. Kubernetes 배포

#### 단계 1: 매니페스트 복사 및 수정

```bash
cp k8s/deployment.yaml.example k8s/deployment.yaml
```

#### 단계 2: `k8s/deployment.yaml` 수정

아래 값들을 교체하세요:

```yaml
# 1. Secret 섹션 - 이 값들을 수정
apiVersion: v1
kind: Secret
metadata:
  name: github-app-secret
  namespace: github
stringData:
  GITHUB_APP_ID: "123456"                    # ← 실제 GitHub App ID
  GITHUB_WEBHOOK_SECRET: "your-secret-here"  # ← 실제 webhook secret
  private-key.pem: |
    -----BEGIN RSA PRIVATE KEY-----
    MIIEpAIBAAKCAQEA...                      # ← .pem 파일 전체 내용 붙여넣기
    ...
    -----END RSA PRIVATE KEY-----

---
# 2. Deployment 섹션 - 이미지 수정
spec:
  containers:
    - name: github-app
      image: your-registry.com/github-app:latest  # ← 실제 이미지 URL
```

| 교체할 필드 | 위치 | 설명 |
|------------|------|------|
| `GITHUB_APP_ID` | Secret.stringData | GitHub App의 숫자 ID |
| `GITHUB_WEBHOOK_SECRET` | Secret.stringData | Webhook secret |
| `private-key.pem` | Secret.stringData | `.pem` 파일의 **전체 내용** (BEGIN/END 줄 포함) |
| `image` | Deployment.spec.containers | Docker 이미지 URL |

#### 단계 3: Kubernetes에 배포

```bash
# 배포 적용 (namespace가 자동으로 생성됨)
kubectl apply -f k8s/deployment.yaml

# namespace 생성 확인
kubectl get namespace github

# 배포 상태 확인
kubectl get pods -n github

# Pod 준비 대기
kubectl wait --for=condition=ready pod -l app=github-app -n github --timeout=60s
```

#### 단계 4: Ingress/Gateway 설정

> **참고**: 포함된 `gateway.yaml`은 **Traefik**과 cert-manager용으로 구성되어 있습니다. nginx-ingress나 다른 인그레스 컨트롤러를 사용한다면 직접 Ingress 리소스를 만들어야 합니다.

**Traefik 사용자:**

`k8s/gateway.yaml`을 수정:

```yaml
# 도메인을 실제 값으로 변경 (여러 곳에 있음)
hostname: your-domain.com

# 다른 발급자를 사용한다면 변경
issuerRef:
  name: letsencrypt-prod  # 또는 사용하는 ClusterIssuer 이름
  kind: ClusterIssuer
```

```bash
kubectl apply -f k8s/gateway.yaml
```

**nginx-ingress 사용자:**

새 파일 `k8s/ingress-nginx.yaml` 생성:

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: github-app-ingress
  namespace: github
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt-prod
spec:
  ingressClassName: nginx
  tls:
    - hosts:
        - your-domain.com
      secretName: github-app-tls
  rules:
    - host: your-domain.com
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: github-app
                port:
                  number: 80
```

```bash
kubectl apply -f k8s/ingress-nginx.yaml
```

#### 단계 5: GitHub App Webhook URL 업데이트

배포 후 GitHub App의 Webhook URL을 운영 도메인으로 업데이트:
1. GitHub App 설정으로 이동
2. Webhook URL을 `https://your-domain.com/webhook`으로 변경
3. "Save changes" 클릭

### 6. 운영

#### 로그 확인

```bash
# 실시간 로그 스트리밍
kubectl logs -f deployment/github-app -n github

# 최근 100줄 확인
kubectl logs deployment/github-app -n github --tail=100

# 모든 Pod 로그 보기 (replicas > 1인 경우)
kubectl logs -f -l app=github-app -n github
```

#### 재시작/업데이트

```bash
# Pod 재시작 (설정 변경 후)
kubectl rollout restart deployment/github-app -n github

# 롤아웃 상태 확인
kubectl rollout status deployment/github-app -n github

# 롤백 (필요한 경우)
kubectl rollout undo deployment/github-app -n github
```

#### 레플리카 스케일링

```bash
kubectl scale deployment/github-app -n github --replicas=3
```

#### 새 이미지 버전으로 업데이트

```bash
# 새 이미지 푸시 후
kubectl set image deployment/github-app -n github github-app=your-registry.com/github-app:v1.1.0

# 또는 매니페스트 수정 후 적용
kubectl apply -f k8s/deployment.yaml
```

### 7. 테스트

#### 단위 테스트 실행

```bash
# dev 의존성 먼저 설치
uv sync --extra dev

# 테스트 실행
uv run pytest

# 커버리지와 함께 실행
uv run pytest --cov=. --cov-report=term-missing
```

#### 통합 테스트 (서버 실행 중)

```bash
# 기본 테스트 (localhost:3000, 서명 검증 없음)
./test.sh

# 커스텀 URL
./test.sh http://localhost:3000

# Webhook secret 사용
./test.sh http://localhost:3000 your-webhook-secret
```

#### GitHub에서 웹훅 전송 확인

1. GitHub App 설정으로 이동
2. 왼쪽 사이드바에서 **"Advanced"** 클릭
3. **"Recent Deliveries"**에서 웹훅 기록 확인
4. 각 전송을 클릭하여 요청/응답 상세 정보 확인

---

## Troubleshooting / 문제 해결

### Common Issues / 자주 발생하는 문제

| Issue / 문제 | Solution / 해결 |
|--------------|-----------------|
| `Invalid signature` | `GITHUB_WEBHOOK_SECRET`이 GitHub App 설정과 일치하는지 확인. 복사할 때 공백이 들어가지 않았는지 확인 |
| `No installation ID` | 앱이 저장소에 설치되었는지 확인. GitHub App 설정 → Install App에서 설치 상태 확인 |
| `Private key not found` | `.pem` 파일이 프로젝트 루트에 있고 `GITHUB_PRIVATE_KEY_PATH`가 올바른지 확인 |
| `GITHUB_APP_ID: 0` | `.env` 파일에 `GITHUB_APP_ID`가 올바르게 설정되었는지 확인 |
| Pod `CrashLoopBackOff` | `kubectl logs deployment/github-app -n github`로 로그 확인 |
| `401 Bad credentials` | Private key가 올바른지, App이 설치되었는지 확인 |
| Webhook not received | GitHub App Advanced 탭에서 Recent Deliveries 확인. URL이 올바른지 확인 |

### Debugging Tips / 디버깅 팁

```bash
# Pod 상태 상세 확인
kubectl describe pod -l app=github-app -n github

# Secret 확인 (민감 정보 주의)
kubectl get secret github-app-secret -n github -o yaml

# 컨테이너 쉘 접속
kubectl exec -it deployment/github-app -n github -- /bin/sh

# 서비스 엔드포인트 확인
kubectl get endpoints github-app -n github
```

---

## License

MIT License
