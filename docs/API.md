# API Reference - PR Agent Workflow Server

Complete reference documentation for all MCP tools and prompts.

## Table of Contents

- [Tools](#tools)
  - [Git Analysis](#git-analysis-tools)
  - [PR Templates](#pr-template-tools)
  - [CI/CD Monitoring](#cicd-monitoring-tools)
- [Prompts](#prompts)
- [Webhook Endpoints](#webhook-endpoints)
- [Configuration](#configuration)
- [Data Schemas](#data-schemas)

---

## Tools

### Git Analysis Tools

#### `analyze_file_changes`

Analyzes git repository changes between the current HEAD and a base branch.

**Parameters:**

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `base_branch` | string | No | `"main"` | Base branch to compare against |
| `include_diff` | boolean | No | `true` | Include full diff content in response |
| `max_diff_lines` | integer | No | `500` | Maximum number of diff lines to include |
| `repository_path` | string | No | Config value | Full path to git repository |

**Returns:** JSON string with structure:

```json
{
  "base_branch": "main",
  "files_changed": "A\tsrc/new_file.py\nM\tsrc/existing_file.py",
  "statistics": " 2 files changed, 145 insertions(+), 23 deletions(-)",
  "commits": "abc1234 Add new feature\ndef5678 Fix bug",
  "diff": "diff --git a/src/new_file.py...",
  "truncated": false,
  "total_diff_lines": 168,
  "repository_path": "C:\\path\\to\\repo"
}
```

**Example Usage:**

```javascript
// Get changes with full diff
await analyze_file_changes({
  base_branch: "develop",
  include_diff: true,
  max_diff_lines: 1000
})

// Get summary without diff
await analyze_file_changes({
  base_branch: "main",
  include_diff: false
})
```

**Error Responses:**

```json
// Not a git repository
{
  "error": "Not a git repository",
  "current_directory": "C:\\path",
  "suggestion": "Change the repository_path parameter..."
}

// Timeout
{
  "error": "Git command timed out",
  "suggestion": "The repository might be very large..."
}
```

---

### PR Template Tools

#### `get_pr_templates`

Lists all available PR templates with their content.

**Parameters:** None

**Returns:** JSON array of templates:

```json
[
  {
    "filename": "bug.md",
    "type": "Bug Fix",
    "content": "## Bug Description\n..."
  },
  {
    "filename": "feature.md",
    "type": "Feature",
    "content": "## Feature Description\n..."
  }
  // ... 5 more templates
]
```

**Available Templates:**

| Filename | Type | Use Case |
|----------|------|----------|
| `bug.md` | Bug Fix | Fixing bugs or issues |
| `feature.md` | Feature | New features or enhancements |
| `docs.md` | Documentation | Documentation updates |
| `refactor.md` | Refactor | Code restructuring |
| `test.md` | Test | Adding or updating tests |
| `performance.md` | Performance | Performance improvements |
| `security.md` | Security | Security fixes or updates |

**Example Usage:**

```javascript
// Get all templates
const templates = await get_pr_templates()
```

---

#### `suggest_template`

Suggests the most appropriate PR template based on change analysis.

**Parameters:**

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `changes_summary` | string | Yes | Summary of what changed |
| `change_type` | string | Yes | Type of change (see below) |

**Valid Change Types:**

| Type | Maps To | Description |
|------|---------|-------------|
| `bug`, `fix` | bug.md | Bug fixes |
| `feature`, `enhancement` | feature.md | New features |
| `docs`, `documentation` | docs.md | Documentation |
| `refactor`, `cleanup` | refactor.md | Code refactoring |
| `test`, `testing` | test.md | Tests |
| `performance`, `optimization`, `perf` | performance.md | Performance |
| `security` | security.md | Security |

**Returns:** JSON with recommendation:

```json
{
  "recommended_template": {
    "filename": "feature.md",
    "type": "Feature",
    "content": "## Feature Description\n..."
  },
  "reasoning": "Based on your analysis: 'Added user authentication', this appears to be a feature change.",
  "template_content": "## Feature Description\n...",
  "usage_hint": "Claude can help you fill out this template...",
  "change_type_mapping": {
    "provided": "feature",
    "mapped_to": "feature.md",
    "available_types": ["bug", "fix", "feature", ...]
  }
}
```

**Example Usage:**

```javascript
await suggest_template({
  changes_summary: "Added user authentication with OAuth2",
  change_type: "feature"
})

await suggest_template({
  changes_summary: "Fixed null pointer exception in login",
  change_type: "bug"
})
```

---

### CI/CD Monitoring Tools

#### `get_recent_actions_events`

Retrieves recent GitHub Actions events from webhook storage.

**Parameters:**

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `event_type` | string | No | None | Filter by event type |
| `status` | string | No | None | Filter by status |
| `repository` | string | No | None | Filter by repository name |
| `limit` | integer | No | `20` | Maximum events to return |

**Event Types:**
- `workflow_run` - Complete workflow execution
- `workflow_job` - Individual job within workflow
- `check_run` - Check run events
- `push` - Push events

**Status Values:**
- `completed`, `in_progress`, `queued` (for workflow runs)
- `success`, `failure`, `cancelled` (for conclusions)

**Returns:** JSON with filtered events:

```json
{
  "events": [
    {
      "delivery_id": "12345-67890",
      "event_type": "workflow_run",
      "timestamp": "2024-11-25T10:30:00Z",
      "repository": "owner/repo",
      "workflow_name": "CI",
      "workflow_id": 123456,
      "status": "completed",
      "conclusion": "success",
      "branch": "main",
      "commit_sha": "abc1234",
      "commit_message": "Add feature",
      "actor": "username",
      "html_url": "https://github.com/owner/repo/actions/runs/123",
      "run_number": 42,
      "run_attempt": 1
    }
  ],
  "total_count": 15,
  "returned_count": 15,
  "filters_applied": {
    "event_type": null,
    "status": null,
    "repository": null,
    "limit": 20
  },
  "events_file": "C:\\path\\to\\github_events.json"
}
```

**Example Usage:**

```javascript
// Get all recent events
await get_recent_actions_events({ limit: 50 })

// Get only workflow runs
await get_recent_actions_events({ event_type: "workflow_run" })

// Get only failures
await get_recent_actions_events({ status: "failure" })

// Get events for specific repository
await get_recent_actions_events({ repository: "my-org/my-repo" })

// Combined filters
await get_recent_actions_events({
  event_type: "workflow_run",
  status: "failure",
  repository: "my-org/my-repo",
  limit: 10
})
```

---

#### `get_workflow_status`

Analyzes workflow runs to identify failures and track CI/CD health.

**Parameters:**

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `workflow_name` | string | No | None | Filter by workflow name |
| `branch` | string | No | None | Filter by branch |
| `include_successful` | boolean | No | `false` | Include successful runs |
| `limit` | integer | No | `10` | Maximum workflows to analyze |

**Returns:** JSON with analysis:

```json
{
  "workflows": [
    {
      "workflow_name": "CI",
      "status": "completed",
      "conclusion": "failure",
      "branch": "main",
      "repository": "owner/repo",
      "timestamp": "2024-11-25T10:30:00Z",
      "commit_sha": "abc1234",
      "commit_message": "Add feature",
      "actor": "username",
      "html_url": "https://github.com/...",
      "failure_details": {
        "conclusion": "failure",
        "needs_attention": true,
        "suggestion": "Check workflow logs for error details"
      }
    }
  ],
  "summary": {
    "total_analyzed": 10,
    "failed": 2,
    "successful": 7,
    "in_progress": 1,
    "cancelled": 0
  },
  "success_rate": "77.8%",
  "filters_applied": {
    "workflow_name": null,
    "branch": null,
    "include_successful": false,
    "limit": 10
  },
  "recommendations": [
    "⚠️ 2 workflow(s) failed. Check logs and consider fixing issues.",
    "📉 Success rate is 77.8%. Consider investigating recurring failures."
  ]
}
```

**Example Usage:**

```javascript
// Get failed workflows only (default)
await get_workflow_status({ limit: 20 })

// Get all workflows including successful
await get_workflow_status({ include_successful: true })

// Filter by workflow name
await get_workflow_status({ workflow_name: "CI" })

// Filter by branch
await get_workflow_status({ branch: "main", include_successful: true })

// Combined filters
await get_workflow_status({
  workflow_name: "Deploy",
  branch: "production",
  include_successful: true,
  limit: 5
})
```

---

## Prompts

### `analyze_ci_failures`

Step-by-step guide for systematically investigating CI/CD failures.

**Parameters:** None

**Returns:** Markdown-formatted prompt with:
- 6-step investigation workflow
- Tool usage guidance
- Pro tips for monitoring and resolution

**Use Case:** When workflows are failing and you need a structured debugging approach.

**Example:**
```javascript
const guide = await analyze_ci_failures()
// Returns multi-step investigation guide
```

---

### `deployment_status_report`

Template for generating professional deployment status reports.

**Parameters:** None

**Returns:** Markdown-formatted template with sections for:
- Executive Summary
- Workflow Performance
- Recent Deployments
- Failed Deployments Analysis
- Recommendations
- Metrics Dashboard

**Use Case:** Creating regular status reports for stakeholders.

**Example:**
```javascript
const template = await deployment_status_report()
// Returns comprehensive report template
```

---

### `comprehensive_pr_review`

Complete PR review workflow combining code analysis and CI validation.

**Parameters:** None

**Returns:** Markdown-formatted workflow with:
- Phase 1: Code Changes Analysis
- Phase 2: CI/CD Validation
- Phase 3: PR Template Selection
- Phase 4: Final Review Checklist
- Phase 5: Approval Decision

**Use Case:** Performing thorough PR reviews with both code and CI checks.

**Example:**
```javascript
const workflow = await comprehensive_pr_review()
// Returns 5-phase review workflow
```

---

### `troubleshoot_failed_workflow`

Systematic debugging guide for failed GitHub Actions workflows.

**Parameters:** None

**Returns:** Markdown-formatted troubleshooting guide with:
- 7-step debugging methodology
- Common failure patterns
- Quick reference for common issues

**Use Case:** Debugging specific workflow failures.

**Example:**
```javascript
const guide = await troubleshoot_failed_workflow()
// Returns detailed troubleshooting guide
```

---

## Webhook Endpoints

### `POST /webhook/github`

Receives GitHub webhook events.

**Headers Required:**
- `X-GitHub-Event`: Event type (e.g., "workflow_run")
- `X-GitHub-Delivery`: Unique delivery ID
- `X-Hub-Signature-256`: HMAC signature (if secret configured)

**Request Body:** GitHub webhook payload (JSON)

**Response:**
```json
{
  "status": "received",
  "event_type": "workflow_run",
  "delivery_id": "12345-67890"
}
```

**Status Codes:**
- `200` - Event received and stored successfully
- `400` - Invalid JSON payload
- `401` - Invalid signature
- `500` - Internal server error

---

### `GET /health`

Health check endpoint.

**Parameters:** None

**Response:**
```json
{
  "status": "healthy",
  "server": "PR Agent Webhook Server",
  "version": "2.0.0",
  "events_stored": 42,
  "events_file": "C:\\path\\to\\github_events.json",
  "webhook_secret_configured": true
}
```

---

### `GET /events`

Debug endpoint to view stored events.

**Query Parameters:**
- `limit` (integer): Number of events to return (default: 20)

**Response:**
```json
{
  "events": [...],
  "total_count": 100,
  "returned_count": 20
}
```

---

## Configuration

### Environment Variables

See `.env.example` for all configuration options.

**Key Settings:**

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `GIT_EXECUTABLE` | string | System git | Path to git executable |
| `DEFAULT_BASE_BRANCH` | string | `"main"` | Default comparison branch |
| `MAX_DIFF_LINES` | integer | `500` | Max diff lines in response |
| `WEBHOOK_PORT` | integer | `8080` | Webhook server port |
| `GITHUB_WEBHOOK_SECRET` | string | None | Webhook signature secret |
| `MAX_EVENTS_STORED` | integer | `100` | Max events in storage |

---

## Data Schemas

### Event Storage Schema

**File:** `github_events.json`

```json
{
  "events": [
    {
      "delivery_id": "string",
      "event_type": "string",
      "timestamp": "ISO 8601 datetime",
      "repository": "string",
      // Event-specific fields...
    }
  ]
}
```

**Event Rotation:** When `MAX_EVENTS_STORED` is reached, oldest events are removed.

### Workflow Run Event

```json
{
  "delivery_id": "uuid",
  "event_type": "workflow_run",
  "timestamp": "2024-11-25T10:30:00Z",
  "repository": "owner/repo",
  "workflow_name": "CI",
  "workflow_id": 123456,
  "status": "completed",
  "conclusion": "success",
  "branch": "main",
  "commit_sha": "abc123...",
  "commit_message": "Commit message",
  "actor": "username",
  "html_url": "https://github.com/...",
  "run_number": 42,
  "run_attempt": 1
}
```

---

## Rate Limits

- **Webhook Endpoint:** No built-in rate limiting (relies on GitHub's webhook delivery rate)
- **MCP Tools:** No rate limiting (local operations)
- **Event Storage:** Capped at `MAX_EVENTS_STORED` events

## Error Handling

All tools return JSON responses. Errors follow this schema:

```json
{
  "error": "Human-readable error message",
  "type": "ErrorTypeName",
  "suggestion": "How to fix it"
}
```

Common error types:
- `subprocess.TimeoutExpired` - Git command timeout
- `FileNotFoundError` - Missing template or events file
- `JSONDecodeError` - Corrupted events file
- `ValueError` - Invalid parameters

---

## Best Practices

1. **Use appropriate `max_diff_lines`** - Large diffs can overwhelm token limits
2. **Filter events** - Use `event_type` and `status` filters to reduce noise
3. **Monitor success rate** - Use `get_workflow_status` regularly
4. **Leverage prompts** - Use structured prompts for consistency
5. **Secure webhooks** - Always set `GITHUB_WEBHOOK_SECRET`

---

## Version History

- **v2.0.0** - Added GitHub Actions monitoring, CI tools, prompts, modular architecture
- **v1.0.0** - Initial release with git analysis and PR templates

---

For implementation examples, see [TESTING_WEBHOOK.md](TESTING_WEBHOOK.md).
