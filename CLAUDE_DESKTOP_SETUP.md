# Claude Desktop MCP Server Setup Guide

## Step 1: Verify the MCP Server Works

First, make sure the server can run without errors:

```powershell
cd "C:\Users\younes.radi\MCP_Course\mcp-pr\PR Agent Workflow Server"
python test_tools.py
```

All three tools should show results without errors ✅

## Step 2: Locate Claude Desktop Config File

**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

This translates to:
```
C:\Users\younes.radi\AppData\Roaming\Claude\claude_desktop_config.json
```

## Step 3: Add the PR Agent Server to Claude Desktop Config

Open the config file and add the pr-agent server to the mcpServers section:

```json
{
  "mcpServers": {
    "pr-agent": {
      "command": "python",
      "args": [
        "C:\\Users\\younes.radi\\MCP_Course\\mcp-pr\\PR Agent Workflow Server\\server.py"
      ]
    }
  }
}
```

**Note**: If you already have other MCP servers configured, just add the `"pr-agent"` entry to the existing `"mcpServers"` object.

## Step 4: Restart Claude Desktop

After updating the config file, **completely close Claude Desktop** and reopen it.

## Step 5: Verify Connection in Claude Desktop

1. Open Claude Desktop
2. Start a new conversation
3. Look for the MCP server indicator (usually at the bottom right or in a menu)
4. You should see "pr-agent" listed as an available MCP server

## Step 6: Test the Tools in Claude Desktop

Ask Claude questions like:

### Test 1: Analyze changes
```
Analyze my git changes on this repository against the main branch.
```

### Test 2: Get templates
```
Show me all available PR templates.
```

### Test 3: Suggest template
```
I added a new HTTP wrapper for easier testing. What PR template should I use?
```

Claude should:
1. Run `analyze_file_changes` to see what changed
2. Run `get_pr_templates` to see available templates
3. Run `suggest_template` to pick the best one

## Troubleshooting

### Issue: MCP Server not appearing in Claude Desktop

**Solution**: 
- Make sure you restarted Claude Desktop completely (not just the chat)
- Check the config file path is correct
- Verify the JSON syntax is valid (no trailing commas)

### Issue: Server errors when Claude connects

**Solution**:
- Run `python test_tools.py` manually to verify it works
- Check that the Python path and file path are correct in the config
- Verify you're in the correct virtual environment (should be activated)

### Issue: Tools appear but give errors

**Solution**:
- Make sure you're in a git repository with changes
- Run the test suite manually: `python test_tools.py`
- Check git status: `git status`
- Check git log: `git log --oneline`

## Example Claude Desktop Conversation

```
User: Analyze my git changes and suggest a PR template

Claude: I'll help you analyze your git changes and suggest the appropriate PR template.

[Claude calls analyze_file_changes tool]
I can see you've made 2 commits with 110 insertions in 2 files:
- app.py (54 lines added)
- test_tools.py (56 lines added)

The commit message indicates you've "Added HTTP wrapper and test utilities for easier testing."

[Claude calls get_pr_templates tool]
I can see 7 available templates: Bug Fix, Feature, Documentation, Refactor, Test, Performance, and Security.

[Claude calls suggest_template tool]
Based on your changes, I recommend the Feature template because:
- You're adding new functionality (HTTP wrapper)
- You're adding new test utilities
- This is an enhancement to the existing system

Here's the Feature template for your PR...
```

## Next Steps

Once Claude Desktop connects successfully:

1. Try analyzing real changes in your projects
2. Use it to help write PR descriptions
3. Experiment with different change types
4. Customize the templates if needed

## Quick Reference

- **MCP Server Location**: `C:\Users\younes.radi\MCP_Course\mcp-pr\PR Agent Workflow Server\server.py`
- **Config Location**: `C:\Users\younes.radi\AppData\Roaming\Claude\claude_desktop_config.json`
- **Test Command**: `python test_tools.py`
- **Three Tools**: `analyze_file_changes`, `get_pr_templates`, `suggest_template`
