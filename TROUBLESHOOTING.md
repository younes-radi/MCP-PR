# PR Agent MCP Server Troubleshooting & History

This file summarizes the issues encountered while integrating the `pr-agent` MCP server with Claude Desktop, the root causes, and the fixes applied. Use it as a post‑mortem and future reference.

---
## 1. Initial Goal
Build a FastMCP server exposing three tools to Claude Desktop:
- `analyze_file_changes`
- `get_pr_templates`
- `suggest_template`

Enable Claude to inspect local git changes and pick the correct PR template.

---
## 2. Issue Timeline (Chronological)
1. Server starts but exits immediately in Claude Desktop.
   - Symptom: `ModuleNotFoundError: No module named 'mcp'` in log.
2. Tools list loads; calling `analyze_file_changes` hangs at repository check.
   - Symptom: Last log line: `[DEBUG] Checking if git repository` then timeout.
3. Attempts to use MCP `roots/list` produced JSON-RPC errors.
   - Symptom: Claude sends `roots/list`; server responds `Method not found` (-32601).
4. Git commands consistently timed out with `Git command timed out`.
5. Wrong working directory / repository path assumptions.
   - Symptom: Current directory pointed to Claude app install, not the repo.
6. Subprocesses using Windows-specific `creationflags=CREATE_NO_WINDOW` appeared to hang.
7. Switching to `shell=True` did not resolve hang, still blocked at `rev-parse`.
8. Added extensive debug logging — still stalled before diff execution.
9. Final discovery: stdin for git subprocess was not detached, causing blocking in Claude Desktop environment.
10. After adding `stdin=subprocess.DEVNULL` and reverting to argument list form (no `shell=True`), commands completed successfully.

---
## 3. Root Causes
| Problem | Root Cause | Why It Mattered |
|---------|------------|-----------------|
| Missing `mcp` module | Claude used system Python (3.12) without dependencies | Server crashed before tool registration |
| Hang at git repository check | Subprocess environment + stdin awaiting potential input | `rev-parse` never returned, tool timed out |
| `roots/list` errors | Claude Desktop client does not implement roots capability | Attempting discovery path caused extraneous failures |
| Wrong repository path | Default path pointed to MCP server folder, not a git repo | `rev-parse` failed / diff useless |
| `CREATE_NO_WINDOW` usage | Extra flag altered process creation, complicating behavior | Potential interaction with stream piping |
| Using `shell=True` | Added another layer (cmd.exe) without benefit | Still blocked and added quoting complexity |
| Lack of early logging | Hard to see which git call stalled | Slowed diagnosis |
| Blocking stdin | Git may attempt to read environment/credential input | Process never advanced in Claude Desktop context |

---
## 4. Applied Fixes (With Rationale)
1. Use project venv Python in `claude_desktop_config.json`:
   - Switched command to: `...\.venv\Scripts\python.exe server.py`
   - Ensured installed dependencies (`mcp[cli]`).
2. Removed `CREATE_NO_WINDOW` and `shell=True`; reverted to list-form subprocess:
   - Safer, avoids quoting pitfalls, more predictable on Windows.
3. Added explicit repository path parameter (`repository_path`):
   - Allows caller to specify actual git root.
4. Added detailed debug logging before and after each subprocess.
5. Added `stdin=subprocess.DEVNULL` to all `subprocess.run()` calls:
   - Prevents blocking on stdin in Claude Desktop environment.
6. Limited timeouts (`timeout=3–10`) to fail fast and surface issues.
7. Removed unsupported roots discovery flow.

---
## 5. Final Working Pattern for Git Calls
```python
result = subprocess.run(
    [GIT_EXE, "rev-parse", "--git-dir"],
    capture_output=True,
    text=True,
    cwd=repository_path,
    timeout=3,
    stdin=subprocess.DEVNULL
)
```
Key points:
- List arguments (no `shell=True`)
- Provide `cwd` explicitly
- Detach stdin with `DEVNULL`
- Short timeout for responsiveness

---
## 6. Current Claude Desktop Configuration Snippet
```json
"pr-agent": {
  "command": "C:\\Users\\younes.radi\\MCP_Course\\mcp-pr\\PR Agent Workflow Server\\.venv\\Scripts\\python.exe",
  "args": [
    "C:\\Users\\younes.radi\\MCP_Course\\mcp-pr\\PR Agent Workflow Server\\server.py"
  ]
}
```

---
## 7. Verification Checklist
Before using `analyze_file_changes`:
- [ ] Repository path points to a folder containing `.git/`
- [ ] Venv Python is used (no `ModuleNotFoundError` in logs)
- [ ] Logs show `Subprocess completed!` after `rev-parse`
- [ ] `files_changed` output non-empty if there are diffs
- [ ] `commits` contains recent commit hashes

---
## 8. Logging Strategy
- Each git step logs: intent → start → completion → outputs (truncated).
- Failures log exception class and message.
- Timeouts produce a structured JSON error with suggestion.

---
## 9. Common Failure Modes & Actions
| Symptom | Action |
|---------|--------|
| `ModuleNotFoundError: mcp` | Switch to venv Python; reinstall dependencies |
| Stuck at `Checking if git repository` | Confirm `stdin=subprocess.DEVNULL` and correct `repository_path` |
| `Not a git repository` | Pass real repo root path (not server folder) |
| Timeout errors | Increase timeout slightly or reduce `include_diff`/`max_diff_lines` |
| Empty diff/stat | Ensure there are local changes vs base branch (`git status`) |

---
## 10. Future Improvements
- Auto-detect git root by walking up until `.git` found (optional, guarded to avoid hangs).
- Provide a lightweight `health_check` tool exposing environment diagnostics.
- Allow specifying branch comparison target (`base_branch`) dynamically from Claude queries.
- Add optional pagination for very large diffs.

---
## 11. Lessons Learned
1. Use explicit, minimal subprocess settings on Windows.
2. Always detach stdin when running in tool-hosted environments (Claude Desktop).
3. Log before and after each external call; absence of a completion log line localizes the hang.
4. Avoid relying on capabilities the client does not advertise (`roots/list`).
5. Validate environment first (Python path, repo presence) before deeper logic.

---
## 12. Minimal Reproduction of Final Working Call
```python
subprocess.run(
    [GIT_EXE, "log", "--oneline", "main..HEAD"],
    capture_output=True,
    text=True,
    cwd=repo_path,
    timeout=5,
    stdin=subprocess.DEVNULL
)
```

---
## 13. Quick Usage Example (Claude Prompt)
> Call tool `analyze_file_changes` with: `{ "repository_path": "C:\\Users\\younes.radi\\path\\to\\repo", "include_diff": true, "max_diff_lines": 120 }`

Expected: JSON with files_changed, statistics, commits, diff.

---
## 14. Summary
The persistent hang originated from environment + subprocess configuration (stdin blocking) compounded by an incorrect default repository path and mismatched Python environment. Systematic logging, removal of unnecessary flags, and ensuring a proper execution context resolved the integration issues.

---
If new issues arise, start by re-running a single trivial git command with the final pattern and confirm logging output.
