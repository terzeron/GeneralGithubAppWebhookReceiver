#!/bin/bash
# GitHub Webhook Test Suite
# Usage: ./test.sh [BASE_URL] [WEBHOOK_SECRET]
#
# Examples:
#   ./test.sh                           # localhost:3000, no secret
#   ./test.sh http://localhost:3000     # custom URL, no secret
#   ./test.sh http://localhost:3000 mysecret  # with signature verification

set -e

BASE_URL="${1:-http://localhost:3000}"
WEBHOOK_SECRET="${2:-}"
WEBHOOK_ENDPOINT="${BASE_URL}/webhook"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Counters
PASSED=0
FAILED=0

# Generate HMAC-SHA256 signature
generate_signature() {
    local payload="$1"
    if [ -n "$WEBHOOK_SECRET" ]; then
        echo "sha256=$(echo -n "$payload" | openssl dgst -sha256 -hmac "$WEBHOOK_SECRET" | awk '{print $2}')"
    else
        echo ""
    fi
}

# Send webhook request
send_webhook() {
    local event_type="$1"
    local payload="$2"
    local test_name="$3"
    local expected_status="${4:-200}"

    local delivery_id=$(uuidgen 2>/dev/null || cat /proc/sys/kernel/random/uuid 2>/dev/null || echo "test-$(date +%s)")
    local signature=$(generate_signature "$payload")

    echo -n "Testing: $test_name... "

    local headers=(-H "Content-Type: application/json"
                   -H "X-GitHub-Event: $event_type"
                   -H "X-GitHub-Delivery: $delivery_id")

    if [ -n "$signature" ]; then
        headers+=(-H "X-Hub-Signature-256: $signature")
    fi

    local response
    local http_code

    response=$(curl -s -w "\n%{http_code}" -X POST "${headers[@]}" -d "$payload" "$WEBHOOK_ENDPOINT" 2>&1)
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | sed '$d')

    if [ "$http_code" -eq "$expected_status" ]; then
        echo -e "${GREEN}PASS${NC} (HTTP $http_code)"
        ((PASSED++))
        return 0
    else
        echo -e "${RED}FAIL${NC} (Expected $expected_status, got $http_code)"
        echo "  Response: $body"
        ((FAILED++))
        return 1
    fi
}

echo "========================================"
echo " GitHub Webhook Test Suite"
echo "========================================"
echo "Target: $WEBHOOK_ENDPOINT"
echo "Secret: ${WEBHOOK_SECRET:-<not set>}"
echo "========================================"
echo ""

# ========================================
# Test 1: Health Check
# ========================================
echo "--- Health Check ---"
echo -n "Testing: Health endpoint... "
health_response=$(curl -s -w "\n%{http_code}" "$BASE_URL/health")
health_code=$(echo "$health_response" | tail -n1)
if [ "$health_code" -eq 200 ]; then
    echo -e "${GREEN}PASS${NC} (HTTP $health_code)"
    ((PASSED++))
else
    echo -e "${RED}FAIL${NC} (HTTP $health_code)"
    ((FAILED++))
fi
echo ""

# ========================================
# Test 2: Ping Event
# ========================================
echo "--- Ping Event ---"

PING_PAYLOAD='{
  "zen": "Keep it logically awesome.",
  "hook_id": 123456789,
  "hook": {
    "type": "App",
    "id": 123456789,
    "active": true
  },
  "installation": {
    "id": 12345678
  }
}'

send_webhook "ping" "$PING_PAYLOAD" "Ping event"
echo ""

# ========================================
# Test 3: Push Event
# ========================================
echo "--- Push Event ---"

PUSH_PAYLOAD='{
  "ref": "refs/heads/main",
  "before": "0000000000000000000000000000000000000000",
  "after": "abc123def456789",
  "repository": {
    "id": 123456,
    "name": "test-repo",
    "full_name": "test-org/test-repo"
  },
  "pusher": {
    "name": "test-user",
    "email": "test@example.com"
  },
  "sender": {
    "login": "test-user",
    "id": 12345
  },
  "installation": {
    "id": 12345678
  },
  "commits": [
    {
      "id": "abc123def456789",
      "message": "Test commit",
      "author": {
        "name": "Test User",
        "email": "test@example.com"
      }
    }
  ]
}'

send_webhook "push" "$PUSH_PAYLOAD" "Push to main branch"
echo ""

# ========================================
# Test 4: Pull Request Events
# ========================================
echo "--- Pull Request Events ---"

PR_OPENED_PAYLOAD='{
  "action": "opened",
  "number": 42,
  "pull_request": {
    "id": 987654321,
    "number": 42,
    "title": "Add new feature",
    "state": "open",
    "user": {
      "login": "test-user",
      "id": 12345
    },
    "head": {
      "ref": "feature-branch",
      "sha": "abc123"
    },
    "base": {
      "ref": "main",
      "sha": "def456"
    }
  },
  "repository": {
    "id": 123456,
    "name": "test-repo",
    "full_name": "test-org/test-repo"
  },
  "sender": {
    "login": "test-user",
    "id": 12345
  },
  "installation": {
    "id": 12345678
  }
}'

send_webhook "pull_request" "$PR_OPENED_PAYLOAD" "PR opened"

PR_CLOSED_PAYLOAD=$(echo "$PR_OPENED_PAYLOAD" | sed 's/"action": "opened"/"action": "closed"/')
send_webhook "pull_request" "$PR_CLOSED_PAYLOAD" "PR closed"

PR_MERGED_PAYLOAD=$(echo "$PR_OPENED_PAYLOAD" | sed 's/"action": "opened"/"action": "closed"/' | sed 's/"state": "open"/"state": "closed", "merged": true/')
send_webhook "pull_request" "$PR_MERGED_PAYLOAD" "PR merged"
echo ""

# ========================================
# Test 5: Issues Events
# ========================================
echo "--- Issues Events ---"

ISSUE_OPENED_PAYLOAD='{
  "action": "opened",
  "issue": {
    "id": 111222333,
    "number": 99,
    "title": "Bug report: Something is broken",
    "state": "open",
    "user": {
      "login": "reporter-user",
      "id": 54321
    },
    "body": "Steps to reproduce..."
  },
  "repository": {
    "id": 123456,
    "name": "test-repo",
    "full_name": "test-org/test-repo"
  },
  "sender": {
    "login": "reporter-user",
    "id": 54321
  },
  "installation": {
    "id": 12345678
  }
}'

send_webhook "issues" "$ISSUE_OPENED_PAYLOAD" "Issue opened"

ISSUE_CLOSED_PAYLOAD=$(echo "$ISSUE_OPENED_PAYLOAD" | sed 's/"action": "opened"/"action": "closed"/' | sed 's/"state": "open"/"state": "closed"/')
send_webhook "issues" "$ISSUE_CLOSED_PAYLOAD" "Issue closed"
echo ""

# ========================================
# Test 6: Issue Comment Events
# ========================================
echo "--- Issue Comment Events ---"

COMMENT_CREATED_PAYLOAD='{
  "action": "created",
  "issue": {
    "id": 111222333,
    "number": 99,
    "title": "Bug report: Something is broken",
    "state": "open"
  },
  "comment": {
    "id": 444555666,
    "body": "Thanks for reporting! Looking into this.",
    "user": {
      "login": "maintainer-user",
      "id": 11111
    }
  },
  "repository": {
    "id": 123456,
    "name": "test-repo",
    "full_name": "test-org/test-repo"
  },
  "sender": {
    "login": "maintainer-user",
    "id": 11111
  },
  "installation": {
    "id": 12345678
  }
}'

send_webhook "issue_comment" "$COMMENT_CREATED_PAYLOAD" "Comment created"
echo ""

# ========================================
# Test 7: Error Cases
# ========================================
echo "--- Error Cases ---"

# Invalid signature (only test if secret is set)
if [ -n "$WEBHOOK_SECRET" ]; then
    echo -n "Testing: Invalid signature... "
    response=$(curl -s -w "\n%{http_code}" -X POST \
        -H "Content-Type: application/json" \
        -H "X-GitHub-Event: ping" \
        -H "X-Hub-Signature-256: sha256=invalid" \
        -d "$PING_PAYLOAD" \
        "$WEBHOOK_ENDPOINT")
    http_code=$(echo "$response" | tail -n1)
    if [ "$http_code" -eq 401 ]; then
        echo -e "${GREEN}PASS${NC} (HTTP 401 - rejected as expected)"
        ((PASSED++))
    else
        echo -e "${RED}FAIL${NC} (Expected 401, got $http_code)"
        ((FAILED++))
    fi
fi

# No payload
echo -n "Testing: Empty payload... "
response=$(curl -s -w "\n%{http_code}" -X POST \
    -H "Content-Type: application/json" \
    -H "X-GitHub-Event: push" \
    "$WEBHOOK_ENDPOINT")
http_code=$(echo "$response" | tail -n1)
if [ "$http_code" -eq 400 ]; then
    echo -e "${GREEN}PASS${NC} (HTTP 400 - rejected as expected)"
    ((PASSED++))
else
    echo -e "${RED}FAIL${NC} (Expected 400, got $http_code)"
    ((FAILED++))
fi

# Unknown event type
UNKNOWN_PAYLOAD='{
  "action": "test",
  "installation": {
    "id": 12345678
  }
}'
send_webhook "unknown_event" "$UNKNOWN_PAYLOAD" "Unknown event type (should be ignored)" 200
echo ""

# ========================================
# Summary
# ========================================
echo "========================================"
echo " Test Summary"
echo "========================================"
echo -e "Passed: ${GREEN}$PASSED${NC}"
echo -e "Failed: ${RED}$FAILED${NC}"
echo "========================================"

if [ $FAILED -gt 0 ]; then
    exit 1
fi
exit 0
