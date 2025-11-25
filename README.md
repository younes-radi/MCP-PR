# PR Agent Workflow Server

A comprehensive MCP (Model Context Protocol) server for PR management and real-time CI/CD monitoring through GitHub Actions webhooks.

## 🌟 Features

### Version 2.0 - Real-time CI/CD Monitoring!

**Core Features:**
- 🔍 **Git Repository Analysis** - Complete diff analysis with file changes and commit history
- 📋 **PR Template Management** - 7 professional templates for different PR types
- 🎯 **Smart Template Suggestions** - AI-powered template recommendations
- 🚀 **GitHub Actions Monitoring** - Real-time webhook event tracking
- 📊 **CI/CD Workflow Analysis** - Monitor build status, failures, and success rates
- 📝 **MCP Prompts** - Structured workflows for common development tasks
- 🏗️ **Modular Architecture** - Clean, maintainable, and extensible codebase

### Available Tools (5)

1. **analyze_file_changes** - Analyze git repository changes with diffs and statistics
2. **get_pr_templates** - List all 7 available PR templates
3. **suggest_template** - Get intelligent template recommendations
4. **get_recent_actions_events** 🆕 - Retrieve GitHub Actions events from webhook storage
5. **get_workflow_status** 🆕 - Analyze workflow runs and identify failures

### Available Prompts (4) 🆕

1. **analyze_ci_failures** - Step-by-step CI/CD failure investigation guide
2. **deployment_status_report** - Professional deployment status report template
3. **comprehensive_pr_review** - Complete PR review combining code + CI analysis
4. **troubleshoot_failed_workflow** - Systematic workflow debugging methodology

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Git
- Claude Desktop
- Cloudflare Tunnel (for webhook exposure)

### Installation

```bash
# 1. Install dependencies
uv sync
# or: pip install -e .

# 2. Configure environment
cp .env.example .env
# Edit .env with your settings

# 3. Start all servers
.\start-servers.ps1
```

### Test MCP Server

```bash
# Test with MCP dev mode
mcp dev server.py

# Or run directly
python server.py
```

## 📖 Documentation

- **[Complete Setup Guide](docs/SETUP.md)** - Full installation and configuration
- **[Testing Webhooks](docs/TESTING_WEBHOOK.md)** - Test webhook integration end-to-end
- **[API Reference](docs/API.md)** - Detailed tool and prompt documentation
- **[Full Documentation](docs/README.md)** - Architecture and best practices

## 🏗️ Architecture

```
PR Agent Workflow Server/
├── src/
│   ├── config.py              # Centralized configuration
│   ├── webhook_server.py      # GitHub webhook listener (HTTP)
│   ├── tools/                 # MCP tools
│   │   ├── git_tools.py       # Git analysis
│   │   ├── template_tools.py  # PR templates
│   │   └── ci_tools.py        # CI/CD monitoring
│   └── prompts/               # MCP prompts
│       └── ci_prompts.py      # Workflow patterns
├── templates/                 # 7 PR templates
├── docs/                      # Documentation
├── tests/                     # Test suites
├── server.py                  # Main MCP server (stdio)
└── github_events.json         # Event storage (auto-generated)
```

**Two-Server Design:**
1. **MCP Server** (stdio) - Communicates with Claude Desktop
2. **Webhook Server** (HTTP:8080) - Receives GitHub Actions events

Data Flow: `GitHub → Webhook → github_events.json → MCP Tools → Claude`

## Claude Desktop Configuration

Add this configuration to your Claude Desktop `mcp.json` file:

**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`  
**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "pr-agent": {
      "command": "python",
      "args": [
        "c:\\Users\\younes.radi\\MCP_Course\\mcp-pr\\PR Agent Workflow Server\\server.py"
      ],
      "env": {}
    }
  }
}
```

**Note**: Update the path in `args` to match your actual installation location.

### Alternative: Using uv

If you prefer to use uv to run the server:

```json
{
  "mcpServers": {
    "pr-agent": {
      "command": "uv",
      "args": [
        "run",
        "--directory",
        "c:\\Users\\younes.radi\\MCP_Course\\mcp-pr\\PR Agent Workflow Server",
        "server.py"
      ],
      "env": {}
    }
  }
}
```

## Usage Example

Once configured in Claude Desktop, you can ask Claude to:

1. **Analyze your changes**:
   > "Analyze my git changes against the main branch"

2. **Get available templates**:
   > "Show me the available PR templates"

3. **Get template suggestion**:
   > "I fixed a login bug. What PR template should I use?"

Claude will:
- Run `analyze_file_changes` to see what changed (453 lines across 8 files!)
- Run `get_pr_templates` to see all 7 available templates
- Run `suggest_template` to pick "Bug Fix" template (smart choice!)

## Tool Details

### analyze_file_changes

Retrieves git diff information and changed files (data collection).

**Parameters:**
- `base_branch` (str, default: "main") - Base branch to compare against
- `include_diff` (bool, default: true) - Include the full diff content
- `max_diff_lines` (int, default: 500) - Maximum number of diff lines
- `working_directory` (str, optional) - Directory to run git commands in

**Returns:** JSON with file changes, statistics, commits, and diffs

### get_pr_templates

Lists available PR templates (resource management).

**Parameters:** None

**Returns:** JSON array of templates with filename, type, and content

### suggest_template

Allows Claude to recommend the most appropriate template (intelligent decision-making).

**Parameters:**
- `changes_summary` (str) - Your analysis of what the changes do
- `change_type` (str) - Type of change (bug/fix, feature/enhancement, docs, refactor, test, performance, security)

**Returns:** JSON with recommended template, reasoning, template content, and usage hints

## Change Type Mapping

The server intelligently maps various change types to templates:

- `bug`, `fix` → Bug Fix template
- `feature`, `enhancement` → Feature template
- `docs`, `documentation` → Documentation template
- `refactor`, `cleanup` → Refactor template
- `test`, `testing` → Test template
- `performance`, `optimization`, `perf` → Performance template
- `security` → Security template

## Development

Run tests (if available):

```bash
pytest
```

## Requirements

- Python >= 3.10
- mcp[cli] >= 1.0.0
- Git (installed and available in PATH)

## License

See LICENSE file in the repository.
