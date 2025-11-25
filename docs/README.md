# PR Agent Workflow Server

A comprehensive MCP (Model Context Protocol) server for PR management and real-time CI/CD monitoring through GitHub Actions webhooks.

## 🌟 Features

### Version 2.0 - Now with Real-time Monitoring!

- **Git Repository Analysis** - Analyze file changes, diffs, and commit history
- **PR Template Management** - 7 pre-built templates for different PR types
- **Intelligent Template Suggestion** - AI-powered template recommendations
- **🆕 GitHub Actions Monitoring** - Real-time webhook event tracking
- **🆕 CI/CD Workflow Analysis** - Monitor build status, failures, and success rates
- **🆕 MCP Prompts** - Structured workflows for common tasks
- **🆕 Modular Architecture** - Clean, maintainable codebase

## 📋 Table of Contents

- [Architecture](#architecture)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
- [Tools Available](#tools-available)
- [Prompts Available](#prompts-available)
- [Webhook Setup](#webhook-setup)
- [Documentation](#documentation)
- [Troubleshooting](#troubleshooting)

## 🏗️ Architecture

```
PR Agent Workflow Server/
├── src/
│   ├── __init__.py
│   ├── config.py              # Centralized configuration
│   ├── webhook_server.py      # GitHub webhook listener (port 8080)
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── git_tools.py       # Git repository analysis
│   │   ├── template_tools.py  # PR template management
│   │   └── ci_tools.py        # CI/CD monitoring tools
│   └── prompts/
│       ├── __init__.py
│       └── ci_prompts.py      # Workflow pattern prompts
├── templates/                 # PR templates
├── docs/                      # Documentation
├── tests/                     # Test suites
├── server.py                  # Main MCP server (stdio)
├── pyproject.toml             # Project dependencies
├── .env.example               # Configuration template
└── README.md                  # This file
```

### Two-Server Architecture

1. **MCP Server** (server.py) - Communicates with Claude Desktop via stdio
2. **Webhook Server** (src/webhook_server.py) - Receives GitHub Actions events via HTTP

Data flows: GitHub → Webhook Server → github_events.json → MCP Tools → Claude

## 🚀 Installation

### Prerequisites

- Python 3.10 or higher
- Git
- uv (recommended) or pip
- Claude Desktop (for MCP integration)
- Cloudflare Tunnel (for webhook exposure)

### Step 1: Install Dependencies

Using uv (recommended):
```powershell
uv sync
```

Using pip:
```powershell
pip install -e .
```

### Step 2: Configure Environment

```powershell
cp .env.example .env
# Edit .env with your settings
```

### Step 3: Install Cloudflare Tunnel

```powershell
winget install --id Cloudflare.cloudflared
```

## ⚡ Quick Start

### Start the MCP Server

```powershell
python server.py
```

Or with MCP dev mode:
```powershell
mcp dev server.py
```

### Start the Webhook Server

In a separate terminal:
```powershell
python src/webhook_server.py
```

### Expose Webhook with Cloudflare Tunnel

In another terminal:
```powershell
cloudflared tunnel --url http://localhost:8080
```

Copy the generated URL (e.g., `https://random-words.trycloudflare.com`) and use it for GitHub webhook configuration.

## ⚙️ Configuration

### Claude Desktop Configuration

Add to your Claude Desktop config file:

**Windows:** `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "pr-agent-workflow": {
      "command": "python",
      "args": ["C:\\path\\to\\PR Agent Workflow Server\\server.py"]
    }
  }
}
```

### GitHub Webhook Configuration

1. Go to your repository Settings → Webhooks → Add webhook
2. **Payload URL:** Your Cloudflare Tunnel URL + `/webhook/github`
   - Example: `https://random-words.trycloudflare.com/webhook/github`
3. **Content type:** `application/json`
4. **Secret:** Set in `.env` as `GITHUB_WEBHOOK_SECRET`
5. **Events:** Select:
   - Workflow runs
   - Workflow jobs
   - Check runs
   - Pushes (optional)

## 🛠️ Tools Available

### 1. `analyze_file_changes`
Analyze git repository changes with diffs and statistics.

**Parameters:**
- `base_branch` (str): Base branch to compare against
- `include_diff` (bool): Include full diff content
- `max_diff_lines` (int): Maximum diff lines to return
- `repository_path` (str): Path to git repository

### 2. `get_pr_templates`
List all available PR templates with their content.

**Returns:** 7 templates (Bug Fix, Feature, Docs, Refactor, Test, Performance, Security)

### 3. `suggest_template`
Get intelligent template recommendations based on changes.

**Parameters:**
- `changes_summary` (str): Summary of changes
- `change_type` (str): Type of change (bug, feature, docs, etc.)

### 4. `get_recent_actions_events` 🆕
Retrieve recent GitHub Actions events from webhook storage.

**Parameters:**
- `event_type` (str): Filter by event type (workflow_run, workflow_job)
- `status` (str): Filter by status (success, failure, in_progress)
- `repository` (str): Filter by repository name
- `limit` (int): Maximum events to return

### 5. `get_workflow_status` 🆕
Analyze workflow runs and identify failures.

**Parameters:**
- `workflow_name` (str): Filter by workflow name
- `branch` (str): Filter by branch
- `include_successful` (bool): Include successful runs
- `limit` (int): Maximum workflows to analyze

## 📝 Prompts Available

### 1. `analyze_ci_failures` 🆕
Step-by-step guide for systematically investigating CI/CD failures.

### 2. `deployment_status_report` 🆕
Template for generating professional deployment status reports.

### 3. `comprehensive_pr_review` 🆕
Complete PR review workflow combining code analysis and CI status.

### 4. `troubleshoot_failed_workflow` 🆕
Systematic debugging guide for failed GitHub Actions workflows.

## 🔗 Webhook Setup

### Quick Testing (Temporary URL)

```powershell
cloudflared tunnel --url http://localhost:8080
```

This generates a temporary URL valid for the session.

### Production Setup (Named Tunnel)

```powershell
# Login to Cloudflare
cloudflared tunnel login

# Create a named tunnel
cloudflared tunnel create pr-agent-webhook

# Get the tunnel ID
cloudflared tunnel list

# Run the tunnel
cloudflared tunnel run pr-agent-webhook
```

See [docs/SETUP.md](docs/SETUP.md) for detailed instructions.

## 📚 Documentation

- [Setup Guide](docs/SETUP.md) - Complete installation and configuration
- [Testing Webhooks](docs/TESTING_WEBHOOK.md) - How to test webhook integration
- [API Reference](docs/API.md) - Detailed tool and prompt documentation
- [Troubleshooting](TROUBLESHOOTING.md) - Common issues and solutions

## 🔍 Troubleshooting

### Webhook not receiving events

1. Check webhook server is running: `http://localhost:8080/health`
2. Verify Cloudflare Tunnel is active
3. Check GitHub webhook deliveries for errors
4. Verify webhook secret matches in `.env` and GitHub

### MCP server not responding

1. Check Claude Desktop logs
2. Verify Python path in Claude Desktop config
3. Run `python server.py` directly to see errors
4. Check that all dependencies are installed

### Events not appearing in tools

1. Verify `github_events.json` exists and contains events
2. Check webhook server logs for processing errors
3. Try triggering a test GitHub Actions workflow
4. Use `get_recent_actions_events` tool to check storage

For more help, see [TROUBLESHOOTING.md](TROUBLESHOOTING.md)

## 🧪 Testing

Run tests:
```powershell
pytest tests/
```

Run with coverage:
```powershell
pytest tests/ --cov=src --cov-report=html
```

## 📦 Project Structure

```
PR Agent Workflow Server/
├── src/                       # Source code
│   ├── config.py             # Configuration management
│   ├── webhook_server.py     # Webhook event receiver
│   ├── tools/                # MCP tools
│   └── prompts/              # MCP prompts
├── templates/                # PR templates
├── tests/                    # Test suites
├── docs/                     # Documentation
├── server.py                 # Main MCP server
├── pyproject.toml           # Dependencies
├── .env.example             # Config template
└── github_events.json       # Event storage (generated)
```

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details

## 🆘 Support

- GitHub Issues: Report bugs and request features
- Documentation: Check the `docs/` folder
- Troubleshooting: See TROUBLESHOOTING.md

## 🙏 Acknowledgments

- Built with [FastMCP](https://github.com/modelcontextprotocol/python-sdk)
- Uses [aiohttp](https://docs.aiohttp.org/) for webhook server
- Integrated with [Cloudflare Tunnel](https://www.cloudflare.com/products/tunnel/)

---

**Version:** 2.0.0  
**Author:** PR Agent Team  
**Status:** Production Ready ✅
