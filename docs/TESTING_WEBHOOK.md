# Testing Webhook Integration

Complete guide for testing the PR Agent Workflow Server's GitHub Actions webhook integration.

## Overview

This guide walks you through the complete testing workflow:

1. Start all required servers
2. Expose webhook endpoint with Cloudflare Tunnel
3. Configure GitHub webhook
4. Trigger test events
5. Verify event storage
6. Test MCP tools in Claude Desktop

## Prerequisites

- PR Agent Workflow Server installed and configured
- GitHub repository with Actions enabled
- Cloudflare Tunnel (cloudflared) installed
- Claude Desktop configured

## Step-by-Step Testing Guide

### Phase 1: Start the Infrastructure

#### 1.1 Start Webhook Server

Open **Terminal 1** (PowerShell):

```powershell
cd "C:\Users\younes.radi\MCP_Course\mcp-pr\PR Agent Workflow Server"
python src/webhook_server.py
```

**Verify startup:**
```
[INFO] Starting webhook server on 0.0.0.0:8080
[INFO] Events will be stored in: C:\...\github_events.json
[INFO] Max events to store: 100
[INFO] Configuration validated successfully
```

**Test health endpoint:**
```powershell
# In another PowerShell window
Invoke-WebRequest http://localhost:8080/health
```

**Expected:**
```json
{
  "status": "healthy",
  "server": "PR Agent Webhook Server",
  "version": "2.0.0",
  "events_stored": 0,
  "webhook_secret_configured": true
}
```

#### 1.2 Start Cloudflare Tunnel

Open **Terminal 2** (PowerShell):

```powershell
cloudflared tunnel --url http://localhost:8080
```

**Expected output:**
```
2024-11-25T10:30:00Z INF Thank you for trying Cloudflare Tunnel. Doing so, without a Cloudflare account, is a quick way to experiment and try it out. However, be aware that these account-less Tunnels have no uptime guarantee. If you intend to use Tunnels in production you should use a pre-created named tunnel by following: https://developers.cloudflare.com/cloudflare-one/connections/connect-apps
2024-11-25T10:30:01Z INF Requesting new quick Tunnel on trycloudflare.com...
2024-11-25T10:30:02Z INF +--------------------------------------------------------------------------------------------+
2024-11-25T10:30:02Z INF |  Your quick Tunnel has been created! Visit it at (it may take some time to be reachable):  |
2024-11-25T10:30:02Z INF |  https://random-words-1234.trycloudflare.com                                               |
2024-11-25T10:30:02Z INF +--------------------------------------------------------------------------------------------+
```

**🔑 Important:** Copy your tunnel URL! Example: `https://random-words-1234.trycloudflare.com`

#### 1.3 Test Tunnel Connection

```powershell
# In Terminal 3
Invoke-WebRequest https://random-words-1234.trycloudflare.com/health
```

**Expected:** Same health response as localhost test.

### Phase 2: Configure GitHub Webhook

#### 2.1 Navigate to GitHub

1. Open your GitHub repository
2. Go to **Settings** → **Webhooks**
3. Click **Add webhook**

#### 2.2 Configure Webhook Settings

**Payload URL:**
```
https://random-words-1234.trycloudflare.com/webhook/github
```
(Replace with your tunnel URL)

**Content type:**
```
application/json
```

**Secret:**
- Copy the value from your `.env` file's `GITHUB_WEBHOOK_SECRET`
- Paste it here

**SSL verification:**
- ✅ Enable SSL verification

**Events:**
- Select **Let me select individual events**
- Check these boxes:
  - ✅ Workflow runs
  - ✅ Workflow jobs  
  - ✅ Check runs
  - ✅ Pushes (optional)

**Active:**
- ✅ Ensure this is checked

Click **Add webhook**

#### 2.3 Verify Initial Ping

GitHub automatically sends a ping event. Check:

1. In the webhook list, click your new webhook
2. Go to **Recent Deliveries** tab
3. Find the `ping` event
4. Click it to see details

**Expected Response:**
- Status code: `200 OK`
- Response body:
```json
{
  "status": "received",
  "event_type": "ping",
  "delivery_id": "12345678-1234-1234-1234-123456789012"
}
```

**Check webhook server logs (Terminal 1):**
```
[INFO] Received ping event (delivery: 12345678-1234-1234-1234-123456789012)
[DEBUG] Stored event. Total events: 1
```

### Phase 3: Trigger Test Events

#### Option A: Trigger via GitHub Actions Workflow

Create a simple test workflow:

**.github/workflows/test-webhook.yml**
```yaml
name: Test Webhook Integration

on:
  workflow_dispatch:  # Manual trigger
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout
        uses: actions/checkout@v4
      
      - name: Run test
        run: echo "Testing webhook integration"
      
      - name: Generate success
        run: exit 0
```

**Trigger it:**
1. Go to **Actions** tab in GitHub
2. Select "Test Webhook Integration"
3. Click **Run workflow** → **Run workflow**

#### Option B: Trigger via Push

```powershell
# Make a simple change
echo "# Test" >> test.md
git add test.md
git commit -m "Test webhook integration"
git push origin main
```

#### Option C: Redeliver Existing Event

In GitHub webhook settings:
1. Go to **Recent Deliveries**
2. Find any `workflow_run` event
3. Click **Redeliver**

### Phase 4: Verify Event Reception

#### 4.1 Check Webhook Server Logs

In **Terminal 1**, you should see:

```
[INFO] Received workflow_run event (delivery: abc123...)
[DEBUG] Stored event. Total events: 2
```

#### 4.2 Check Events Endpoint

```powershell
Invoke-WebRequest http://localhost:8080/events | 
  Select-Object -Expand Content | 
  ConvertFrom-Json | 
  Select-Object -Expand events | 
  Format-Table event_type, workflow_name, status, conclusion
```

**Expected output:**
```
event_type   workflow_name              status     conclusion
----------   -------------              ------     ----------
workflow_run Test Webhook Integration   completed  success
ping         
```

#### 4.3 Check Events File

```powershell
Get-Content github_events.json -Raw | ConvertFrom-Json | 
  Select-Object -Expand events | 
  Select-Object -First 5 event_type, timestamp, workflow_name
```

**Expected output:**
```
event_type   timestamp                  workflow_name
----------   ---------                  -------------
workflow_run 2024-11-25T10:35:00Z      Test Webhook Integration
ping         2024-11-25T10:30:00Z      
```

### Phase 5: Test MCP Tools

#### 5.1 Start MCP Server (if not using Claude Desktop)

Open **Terminal 4**:

```powershell
cd "C:\Users\younes.radi\MCP_Course\mcp-pr\PR Agent Workflow Server"
mcp dev server.py
```

**Expected output:**
```
======================================================================
PR Agent Workflow Server v2.0
======================================================================
Tools available:
  • analyze_file_changes - Git repository analysis
  • get_pr_templates - List PR templates
  • suggest_template - Get template recommendation
  • get_recent_actions_events - GitHub Actions events
  • get_workflow_status - CI/CD workflow analysis
...
```

#### 5.2 Test in Claude Desktop

Open Claude Desktop and start a new conversation.

**Test 1: Get Recent Events**

Ask Claude:
```
Use the get_recent_actions_events tool to show me recent GitHub Actions events
```

**Expected response:**
Claude will show you a formatted list of recent events including:
- Event types
- Timestamps
- Workflow names
- Status and conclusions
- Repository information

**Test 2: Analyze Workflow Status**

Ask Claude:
```
Use get_workflow_status to analyze my CI/CD workflows and identify any failures
```

**Expected response:**
Claude will provide:
- Summary statistics (total, failed, successful)
- Success rate percentage
- Details of any failed workflows
- Recommendations

**Test 3: Use a Prompt**

Ask Claude:
```
Use the analyze_ci_failures prompt to help me investigate workflow issues
```

**Expected response:**
Claude will provide the structured prompt with step-by-step guidance for CI failure analysis.

**Test 4: Combined Workflow**

Ask Claude:
```
Give me a comprehensive PR review for the current changes
```

**Expected response:**
Claude will use multiple tools:
1. `analyze_file_changes` to see code changes
2. `get_workflow_status` to check CI status
3. `suggest_template` to recommend a PR template
4. Provide a comprehensive review

### Phase 6: Test Event Filtering

#### 6.1 Filter by Event Type

In Claude Desktop:
```
Show me only workflow_run events using get_recent_actions_events
```

**Expected:** Only workflow_run events displayed

#### 6.2 Filter by Status

```
Show me only failed workflows using get_workflow_status with include_successful=false
```

**Expected:** Only failed workflows (if any) displayed

#### 6.3 Filter by Repository

```
Show me events for the mcp-pr repository
```

**Expected:** Events filtered by repository name

### Phase 7: Test Error Scenarios

#### 7.1 Invalid Signature

Temporarily change `GITHUB_WEBHOOK_SECRET` in `.env` to something different, restart webhook server, and trigger an event.

**Expected webhook server response:**
```json
{
  "error": "Invalid signature"
}
```

**GitHub webhook delivery:**
- Status: `401 Unauthorized`

#### 7.2 Server Offline

Stop the webhook server and trigger an event.

**GitHub webhook delivery:**
- Status: `Connection failed` or `Timeout`

**Fix:** Restart webhook server

#### 7.3 Tunnel Offline

Stop Cloudflare tunnel and trigger an event.

**GitHub webhook delivery:**
- Status: `Could not connect` or similar

**Fix:** Restart tunnel

## Testing Checklist

Use this checklist to verify complete functionality:

- [ ] Webhook server starts without errors
- [ ] Health endpoint returns 200 OK
- [ ] Cloudflare tunnel generates public URL
- [ ] Tunnel health check works from external access
- [ ] GitHub webhook configuration saved
- [ ] Ping event received and stored
- [ ] Workflow run events received
- [ ] Events appear in github_events.json
- [ ] Events endpoint returns data
- [ ] MCP server starts without errors
- [ ] Claude Desktop shows MCP connection
- [ ] `get_recent_actions_events` tool works
- [ ] `get_workflow_status` tool works
- [ ] Event filtering works correctly
- [ ] Prompts load and display correctly
- [ ] Multiple tools can be used in sequence
- [ ] Invalid signature is rejected
- [ ] Error handling works correctly

## Automated Testing Script

Create `test-webhook.ps1`:

```powershell
# Test webhook integration
Write-Host "Testing PR Agent Webhook Integration" -ForegroundColor Cyan

# Test 1: Webhook server health
Write-Host "`n1. Testing webhook server..." -ForegroundColor Yellow
try {
    $health = Invoke-WebRequest http://localhost:8080/health -ErrorAction Stop
    Write-Host "✓ Webhook server is healthy" -ForegroundColor Green
} catch {
    Write-Host "✗ Webhook server is not responding" -ForegroundColor Red
    exit 1
}

# Test 2: Events endpoint
Write-Host "`n2. Testing events endpoint..." -ForegroundColor Yellow
try {
    $events = Invoke-WebRequest http://localhost:8080/events -ErrorAction Stop
    $eventData = $events.Content | ConvertFrom-Json
    Write-Host "✓ Events endpoint accessible. Events stored: $($eventData.total_count)" -ForegroundColor Green
} catch {
    Write-Host "✗ Events endpoint failed" -ForegroundColor Red
    exit 1
}

# Test 3: Events file exists
Write-Host "`n3. Testing events file..." -ForegroundColor Yellow
if (Test-Path "github_events.json") {
    $fileEvents = Get-Content github_events.json -Raw | ConvertFrom-Json
    Write-Host "✓ Events file exists. Events: $($fileEvents.events.Count)" -ForegroundColor Green
} else {
    Write-Host "✗ Events file not found" -ForegroundColor Red
    exit 1
}

# Test 4: MCP server
Write-Host "`n4. Testing MCP server..." -ForegroundColor Yellow
try {
    $mcp = python server.py --help 2>&1
    Write-Host "✓ MCP server can start" -ForegroundColor Green
} catch {
    Write-Host "✗ MCP server failed" -ForegroundColor Red
    exit 1
}

Write-Host "`n✓ All tests passed!" -ForegroundColor Green
```

Run it:
```powershell
.\test-webhook.ps1
```

## Troubleshooting Test Issues

### Events Not Appearing

**Check:**
1. Webhook server logs for errors
2. GitHub webhook delivery status
3. Signature verification (match secrets)
4. Events file permissions

**Debug:**
```powershell
# Watch events file in real-time
Get-Content github_events.json -Wait
```

### MCP Tools Return Empty Results

**Check:**
1. `github_events.json` exists and has events
2. File path in config.py matches actual file
3. JSON file is valid (not corrupted)

**Fix:**
```powershell
# Validate JSON
Get-Content github_events.json -Raw | ConvertFrom-Json
```

### Tunnel URL Changes

**Problem:** Temporary tunnel URL changes on restart

**Solutions:**
1. Use named tunnel for persistent URL
2. Update GitHub webhook URL after each restart
3. Use webhook management script

## Performance Testing

### Load Test

```powershell
# Simulate 100 webhook events
1..100 | ForEach-Object {
    Invoke-WebRequest `
        -Uri http://localhost:8080/webhook/github `
        -Method POST `
        -Body '{"test": true}' `
        -ContentType "application/json"
}

# Check storage
$events = Get-Content github_events.json -Raw | ConvertFrom-Json
Write-Host "Events stored: $($events.events.Count)"
Write-Host "Should be capped at 100: $($events.events.Count -le 100)"
```

### Concurrency Test

```powershell
# Send multiple events simultaneously
$jobs = 1..10 | ForEach-Object {
    Start-Job -ScriptBlock {
        Invoke-WebRequest `
            -Uri http://localhost:8080/webhook/github `
            -Method POST `
            -Body '{"test": true}' `
            -ContentType "application/json"
    }
}

$jobs | Wait-Job
$jobs | Receive-Job
```

## Next Steps

After successful testing:

1. **Production Setup:** Create named Cloudflare tunnel
2. **Monitoring:** Set up logging and alerts
3. **Documentation:** Document your specific workflow configurations
4. **Integration:** Add to your team's workflow documentation

## Resources

- [GitHub Webhooks Documentation](https://docs.github.com/en/webhooks)
- [Cloudflare Tunnel Documentation](https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/)
- [MCP Protocol Documentation](https://modelcontextprotocol.io/)

---

**Testing Complete!** 🎉 Your webhook integration is working correctly!
