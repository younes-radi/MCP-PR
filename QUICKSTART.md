# Quick Start Guide - PR Agent Workflow Server v2.0

Get up and running with GitHub Actions monitoring in 5 minutes!

## 🚀 Super Quick Start (3 Steps)

### 1. Install & Configure (2 minutes)

```powershell
# Navigate to project
cd "C:\Users\younes.radi\MCP_Course\mcp-pr\PR Agent Workflow Server"

# Install dependencies
uv sync

# Create environment file
cp .env.example .env
# No need to edit for basic testing - defaults work!
```

### 2. Start Servers (1 minute)

```powershell
# Start everything with one script
.\start-servers.ps1
```

This opens 2 windows:
- **Window 1:** Webhook Server (receives GitHub events)
- **Window 2:** Cloudflare Tunnel (exposes webhook to internet)

📋 **Copy the tunnel URL** from Window 2 (looks like: `https://random-words.trycloudflare.com`)

### 3. Test MCP Server (2 minutes)

```powershell
# In a new terminal, test with MCP dev mode
mcp dev server.py
```

**That's it!** The MCP server is now running and ready for Claude Desktop integration.

---

## ⚡ Quick Test (No GitHub Configuration Needed)

Test all tools work without GitHub webhooks:

```powershell
# Test git analysis (works immediately)
python -c "
import asyncio
from src.tools.git_tools import analyze_file_changes

async def test():
    result = await analyze_file_changes(include_diff=False)
    print('Git analysis works!', '✓' if 'base_branch' in result else '✗')

asyncio.run(test())
"

# Test templates (works immediately)
python -c "
import asyncio
from src.tools.template_tools import get_pr_templates

async def test():
    result = await get_pr_templates()
    print('Templates work!', '✓' if 'Bug Fix' in result else '✗')

asyncio.run(test())
"
```

---

## 🔗 GitHub Webhook Setup (Optional, 5 minutes)

### Step 1: Get Your Tunnel URL

From the Cloudflare Tunnel window (Window 2), copy the URL:
```
https://random-words-1234.trycloudflare.com
```

### Step 2: Configure GitHub Webhook

1. Go to: `https://github.com/YOUR-USERNAME/YOUR-REPO/settings/hooks/new`
2. **Payload URL:** `https://random-words-1234.trycloudflare.com/webhook/github`
3. **Content type:** `application/json`
4. **Secret:** Leave empty for testing (or set in `.env` file)
5. **Events:** Select "Workflow runs" and "Workflow jobs"
6. Click **Add webhook**

### Step 3: Trigger a Test Event

```powershell
# Option 1: Trigger existing workflow
# Go to Actions tab → Select a workflow → Run workflow

# Option 2: Make a simple commit
echo "# Test" >> README.md
git add README.md
git commit -m "Test webhook"
git push
```

### Step 4: Verify Events Received

```powershell
# Check webhook server received it
Invoke-WebRequest http://localhost:8080/events | 
  Select-Object -Expand Content | 
  ConvertFrom-Json | 
  Select-Object -Expand events | 
  Format-Table event_type, workflow_name, status
```

---

## 🎯 Using with Claude Desktop (2 minutes)

### 1. Configure Claude Desktop

Edit `%APPDATA%\Claude\claude_desktop_config.json`:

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

### 2. Restart Claude Desktop

Completely quit and restart Claude Desktop.

### 3. Test in Claude

Open Claude Desktop and ask:

```
Show me the available MCP tools
```

You should see:
- ✅ analyze_file_changes
- ✅ get_pr_templates
- ✅ suggest_template
- ✅ get_recent_actions_events
- ✅ get_workflow_status

### 4. Try It Out!

Ask Claude:

```
Use analyze_file_changes to show me what changed in this repository
```

Or (after GitHub webhook is set up):

```
Show me recent GitHub Actions events and analyze the workflow status
```

---

## 📝 Quick Command Reference

### Server Management

```powershell
# Start all servers
.\start-servers.ps1

# Start webhook server only
python src\webhook_server.py

# Start MCP server for testing
mcp dev server.py

# Start Cloudflare tunnel only
cloudflared tunnel --url http://localhost:8080
```

### Health Checks

```powershell
# Check webhook server
Invoke-WebRequest http://localhost:8080/health

# Check events
Invoke-WebRequest http://localhost:8080/events

# View events file
Get-Content github_events.json -Raw | ConvertFrom-Json | 
  Select-Object -Expand events
```

### Testing

```powershell
# Run all tests
pytest tests/ -v

# Test specific module
pytest tests/test_git_tools.py -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html
```

---

## 🐛 Quick Troubleshooting

### Webhook Server Won't Start

**Error:** Port 8080 already in use

```powershell
# Find and kill process
Get-NetTCPConnection -LocalPort 8080 | 
  Select-Object -ExpandProperty OwningProcess | 
  ForEach-Object { Stop-Process -Id $_ -Force }
```

### Tunnel Disconnects

**Solution:** Use named tunnel instead of quick tunnel

```powershell
cloudflared tunnel login
cloudflared tunnel create pr-agent
cloudflared tunnel run pr-agent
```

### Claude Desktop Can't See Server

**Check:**
1. Config file has correct absolute path
2. Claude Desktop was restarted after config change
3. Server can run: `python server.py`

---

## 🎓 What's Next?

### Immediate
- ✅ Test all MCP tools in Claude Desktop
- ✅ Set up GitHub webhook for real-time monitoring
- ✅ Try the CI failure analysis prompt

### Learn More
- 📖 [Complete Setup Guide](docs/SETUP.md)
- 🧪 [Testing Webhooks](docs/TESTING_WEBHOOK.md)
- 📚 [API Reference](docs/API.md)
- 🏗️ [Full Documentation](docs/README.md)

### Advanced
- Configure persistent Cloudflare tunnel
- Add Slack notifications
- Set up automated testing
- Customize PR templates

---

## ✨ You're Ready!

**What you have now:**
- ✅ Working MCP server with 5 tools
- ✅ Real-time GitHub Actions monitoring capability
- ✅ 4 structured workflow prompts
- ✅ Clean, modular, production-ready codebase

**Time to explore:** Ask Claude to help you analyze your repository, review PRs, and monitor CI/CD pipelines!

---

Need help? Check [TROUBLESHOOTING.md](TROUBLESHOOTING.md) or the [complete documentation](docs/README.md).

**Happy coding! 🚀**
