# Setup Guide - PR Agent Workflow Server

Complete guide for installing and configuring the PR Agent Workflow Server with GitHub Actions monitoring.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Installation](#installation)
3. [Configuration](#configuration)
4. [Cloudflare Tunnel Setup](#cloudflare-tunnel-setup)
5. [GitHub Webhook Configuration](#github-webhook-configuration)
6. [Starting the Servers](#starting-the-servers)
7. [Claude Desktop Integration](#claude-desktop-integration)
8. [Verification](#verification)

## Prerequisites

### Required Software

- **Python 3.10+** - [Download](https://www.python.org/downloads/)
- **Git** - [Download](https://git-scm.com/downloads)
- **Claude Desktop** - [Download](https://claude.ai/download)
- **uv** (recommended) or pip - [Install uv](https://github.com/astral-sh/uv)

### Required Accounts

- **GitHub Account** - For webhook configuration
- **Cloudflare Account** (optional but recommended) - For tunnel setup

## Installation

### Step 1: Clone or Navigate to Project

```powershell
cd "C:\Users\younes.radi\MCP_Course\mcp-pr\PR Agent Workflow Server"
```

### Step 2: Install Python Dependencies

Using **uv** (recommended):
```powershell
uv sync
```

Using **pip**:
```powershell
pip install -e .
```

### Step 3: Verify Installation

```powershell
python -c "import mcp; import aiohttp; print('Dependencies installed successfully!')"
```

## Configuration

### Step 1: Create Environment File

```powershell
cp .env.example .env
```

### Step 2: Edit .env File

Open `.env` in your text editor and configure:

```bash
# Git Configuration
GIT_EXECUTABLE=C:\Users\younes.radi\AppData\Local\Programs\Git\cmd\git.exe
DEFAULT_BASE_BRANCH=main
DEFAULT_REPOSITORY_PATH=C:\Users\younes.radi\MCP_Course\mcp-pr\PR Agent Workflow Server

# Webhook Server
WEBHOOK_HOST=0.0.0.0
WEBHOOK_PORT=8080

# Generate a webhook secret (run this in PowerShell):
# -join ((48..57) + (65..90) + (97..122) | Get-Random -Count 32 | % {[char]$_})
GITHUB_WEBHOOK_SECRET=your_generated_secret_here

# Event Storage
MAX_EVENTS_STORED=100
EVENTS_FILE_PATH=github_events.json

# MCP Server
MCP_SERVER_NAME=pr-agent-workflow
```

### Step 3: Verify Git Executable Path

```powershell
# Find your git executable
Get-Command git | Select-Object Source
```

Update `GIT_EXECUTABLE` in `.env` with the path.

## Cloudflare Tunnel Setup

### Option 1: Quick Testing (Temporary URL)

Perfect for development and testing:

```powershell
# Install cloudflared
winget install --id Cloudflare.cloudflared

# Start tunnel (generates temporary URL)
cloudflared tunnel --url http://localhost:8080
```

**Output:**
```
Your quick tunnel has been created! Visit it:
  https://random-words-1234.trycloudflare.com
```

**Note:** This URL changes each time you restart the tunnel.

### Option 2: Production (Named Tunnel)

For persistent URL that survives restarts:

#### 1. Login to Cloudflare

```powershell
cloudflared tunnel login
```

This opens a browser - select your domain.

#### 2. Create a Named Tunnel

```powershell
cloudflared tunnel create pr-agent-webhook
```

**Output:**
```
Tunnel credentials written to: C:\Users\younes.radi\.cloudflared\<UUID>.json
```

#### 3. Configure the Tunnel

Create `config.yml` in `C:\Users\younes.radi\.cloudflared\`:

```yaml
tunnel: pr-agent-webhook
credentials-file: C:\Users\younes.radi\.cloudflared\<UUID>.json

ingress:
  - hostname: pr-agent.yourdomain.com
    service: http://localhost:8080
  - service: http_status:404
```

#### 4. Create DNS Record

```powershell
cloudflared tunnel route dns pr-agent-webhook pr-agent.yourdomain.com
```

#### 5. Run the Tunnel

```powershell
cloudflared tunnel run pr-agent-webhook
```

### Alternative: ngrok (If not using Cloudflare)

```powershell
# Install ngrok
winget install --id ngrok.ngrok

# Authenticate (get auth token from ngrok.com)
ngrok authtoken YOUR_AUTH_TOKEN

# Start tunnel
ngrok http 8080
```

## GitHub Webhook Configuration

### Step 1: Navigate to Repository Settings

1. Go to your GitHub repository
2. Click **Settings** → **Webhooks** → **Add webhook**

### Step 2: Configure Webhook

**Payload URL:**
```
https://your-tunnel-url.trycloudflare.com/webhook/github
```

**Content type:**
```
application/json
```

**Secret:**
- Use the same secret from your `.env` file (`GITHUB_WEBHOOK_SECRET`)

**Which events would you like to trigger this webhook?**

Select **Let me select individual events** and choose:
- ✅ Workflow runs
- ✅ Workflow jobs
- ✅ Check runs
- ✅ Pushes (optional)

**Active:**
- ✅ Ensure this is checked

Click **Add webhook**

### Step 3: Verify Webhook

GitHub will send a test ping event. Check:
1. Recent Deliveries tab shows green checkmark
2. Response code is `200`
3. Response body shows `{"status": "received", ...}`

## Starting the Servers

You need to run **three processes** simultaneously:

### Terminal 1: Webhook Server

```powershell
cd "C:\Users\younes.radi\MCP_Course\mcp-pr\PR Agent Workflow Server"
python src/webhook_server.py
```

**Expected output:**
```
======================================================================
PR Agent Webhook Server
======================================================================
Listening on: http://0.0.0.0:8080
Webhook endpoint: http://0.0.0.0:8080/webhook/github
Health check: http://0.0.0.0:8080/health
======================================================================
```

### Terminal 2: Cloudflare Tunnel

```powershell
cloudflared tunnel --url http://localhost:8080
```

**Expected output:**
```
Your quick tunnel has been created! Visit it:
  https://random-words-1234.trycloudflare.com
```

**Copy this URL** for GitHub webhook configuration!

### Terminal 3: MCP Server (for testing)

```powershell
cd "C:\Users\younes.radi\MCP_Course\mcp-pr\PR Agent Workflow Server"
mcp dev server.py
```

Or just integrate with Claude Desktop (next section).

### Alternative: PowerShell Script to Run All

Create `start-servers.ps1`:

```powershell
# Start webhook server
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD'; python src/webhook_server.py"

# Wait a moment for webhook server to start
Start-Sleep -Seconds 2

# Start Cloudflare tunnel
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cloudflared tunnel --url http://localhost:8080"

Write-Host "Servers starting in new windows..." -ForegroundColor Green
Write-Host "Check the tunnel window for your public URL" -ForegroundColor Yellow
```

Run it:
```powershell
.\start-servers.ps1
```

## Claude Desktop Integration

### Step 1: Locate Claude Desktop Config

```powershell
# Open config directory
explorer $env:APPDATA\Claude
```

### Step 2: Edit claude_desktop_config.json

Create or edit `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "pr-agent-workflow": {
      "command": "python",
      "args": [
        "C:\\Users\\younes.radi\\MCP_Course\\mcp-pr\\PR Agent Workflow Server\\server.py"
      ]
    }
  }
}
```

**Important:** Use absolute paths with double backslashes (`\\`) on Windows.

### Step 3: Restart Claude Desktop

1. Completely quit Claude Desktop (check system tray)
2. Start Claude Desktop again
3. Look for MCP server icon in the bottom-left

## Verification

### 1. Check Webhook Server Health

```powershell
Invoke-WebRequest -Uri http://localhost:8080/health | Select-Object -Expand Content | ConvertFrom-Json
```

**Expected output:**
```json
{
  "status": "healthy",
  "server": "PR Agent Webhook Server",
  "version": "2.0.0",
  "events_stored": 0,
  "webhook_secret_configured": true
}
```

### 2. Trigger a Test Workflow

In your GitHub repository:

1. Make a small change and push
2. Or manually trigger a workflow
3. Or use GitHub's "Redeliver" button in webhook settings

### 3. Check Events Were Received

```powershell
Invoke-WebRequest -Uri http://localhost:8080/events | Select-Object -Expand Content | ConvertFrom-Json
```

Or check the file:
```powershell
Get-Content github_events.json -Raw | ConvertFrom-Json
```

### 4. Test MCP Tools in Claude Desktop

Ask Claude:

```
Use the get_recent_actions_events tool to show me recent GitHub Actions events
```

**Expected:** Claude retrieves and displays events from `github_events.json`

### 5. Test Git Analysis

Ask Claude:

```
Analyze the file changes in this repository
```

**Expected:** Claude shows diff, statistics, and commit information

## Troubleshooting

### Webhook Server Won't Start

**Error:** `Address already in use`

**Solution:**
```powershell
# Find process using port 8080
Get-NetTCPConnection -LocalPort 8080 | Select-Object OwningProcess
# Kill the process
Stop-Process -Id <ProcessId> -Force
```

### Cloudflare Tunnel Disconnects

**Solution:**
- Use named tunnel instead of quick tunnel
- Check network firewall settings
- Verify cloudflared is up to date

### GitHub Webhook Fails

**Check:**
1. Webhook server is running and accessible
2. Cloudflare tunnel is active
3. Secret matches in both places
4. Events are selected in GitHub webhook settings

**Debug:**
```powershell
# Check webhook server logs in Terminal 1
# Check GitHub webhook deliveries for error details
```

### Claude Desktop Can't Find MCP Server

**Check:**
1. Python path is absolute and correct
2. All dependencies are installed
3. server.py can run directly: `python server.py`
4. Claude Desktop config has valid JSON
5. Claude Desktop was restarted after config change

## Next Steps

1. **Read:** [TESTING_WEBHOOK.md](TESTING_WEBHOOK.md) - How to test the complete workflow
2. **Reference:** [API.md](API.md) - Detailed tool documentation
3. **Help:** [TROUBLESHOOTING.md](../TROUBLESHOOTING.md) - Common issues

## Windows-Specific Tips

### Run as Scheduled Task

Create a scheduled task to start servers on login:

1. Open Task Scheduler
2. Create Basic Task
3. Trigger: At log on
4. Action: Start a program
5. Program: `powershell.exe`
6. Arguments: `-File "C:\path\to\start-servers.ps1"`

### Firewall Configuration

If webhook server isn't accessible:

```powershell
# Allow Python through firewall
New-NetFirewallRule -DisplayName "Python MCP Webhook Server" -Direction Inbound -Program "C:\path\to\python.exe" -Action Allow
```

---

**Congratulations!** 🎉 Your PR Agent Workflow Server is now configured and ready to monitor GitHub Actions in real-time!
