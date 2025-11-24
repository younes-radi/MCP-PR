# PR Agent MCP Server

A FastMCP server that provides intelligent tools for analyzing git changes and suggesting appropriate PR templates for Claude Desktop.

## Features

🔍 **analyze_file_changes** - Grabs all the changes (file diffs, statistics, commit messages)  
📋 **get_pr_templates** - Shows Claude the 7 templates to choose from  
🎯 **suggest_template** - Claude picks the best template (smart choice!)

## Available Templates

- **Bug Fix** - For fixing bugs and issues
- **Feature** - For new features and enhancements
- **Documentation** - For documentation updates
- **Refactor** - For code refactoring and cleanup
- **Test** - For test updates and additions
- **Performance** - For performance improvements and optimizations
- **Security** - For security updates and fixes

## Installation

1. Install dependencies using uv (recommended) or pip:

```bash
# Using uv (recommended)
uv sync

# Or using pip
pip install -e .
```

2. Test the server locally:

```bash
# Using uv
uv run server.py

# Or directly with python
python server.py
```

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
