"""
Git-related MCP tools
Tools for analyzing git repositories and file changes
"""

import json
import subprocess
import sys
from typing import Optional

try:
    from ..config import Config
except ImportError:
    from src.config import Config


async def analyze_file_changes(
    base_branch: str = Config.DEFAULT_BASE_BRANCH,
    include_diff: bool = True,
    max_diff_lines: int = Config.MAX_DIFF_LINES,
    repository_path: str = Config.DEFAULT_REPOSITORY_PATH
) -> str:
    """Get the full diff and list of changed files in a git repository.
    
    Grabs all the changes including file statistics, commit messages, and detailed diffs.
    Perfect for understanding what changed in a PR before selecting a template.
    
    Args:
        base_branch: Base branch to compare against (default: main)
        include_diff: Include the full diff content (default: true)
        max_diff_lines: Maximum number of diff lines to include (default: 500)
        repository_path: Full path to the git repository
    
    Returns:
        JSON string containing file changes, statistics, commits, and diff content
    """
    print(f"[DEBUG] Starting analyze_file_changes", file=sys.stderr)
    print(f"[DEBUG] Repository path: {repository_path}", file=sys.stderr)
    
    try:
        # Use provided repository path
        cwd = repository_path
        
        # Verify we're in a git repository
        print(f"[DEBUG] Checking if git repository", file=sys.stderr)
        print(f"[DEBUG] About to run: {Config.GIT_EXECUTABLE} rev-parse --git-dir", file=sys.stderr)
        print(f"[DEBUG] In directory: {cwd}", file=sys.stderr)
        
        try:
            print(f"[DEBUG] Starting subprocess.run()...", file=sys.stderr)
            git_check = subprocess.run(
                [Config.GIT_EXECUTABLE, "rev-parse", "--git-dir"],
                capture_output=True,
                text=True,
                cwd=cwd,
                timeout=3,
                stdin=subprocess.DEVNULL  # Prevent blocking on stdin
            )
            print(f"[DEBUG] Subprocess completed!", file=sys.stderr)
        except subprocess.TimeoutExpired as e:
            print(f"[DEBUG] TIMEOUT at git check: {e}", file=sys.stderr)
            raise
        except Exception as e:
            print(f"[DEBUG] ERROR at git check: {type(e).__name__}: {e}", file=sys.stderr)
            raise
        
        print(f"[DEBUG] Git check returncode: {git_check.returncode}", file=sys.stderr)
        
        if git_check.returncode != 0:
            print(f"[DEBUG] Not a git repository", file=sys.stderr)
            return json.dumps({
                "error": "Not a git repository",
                "current_directory": cwd,
                "git_check_output": git_check.stderr,
                "suggestion": "Change the repository_path parameter to point to your git repository"
            })
        
        print(f"[DEBUG] Git repository verified, getting changes", file=sys.stderr)
        
        # Get list of changed files
        print(f"[DEBUG] Running git diff --name-status", file=sys.stderr)
        files_result = subprocess.run(
            [Config.GIT_EXECUTABLE, "diff", "--name-status", f"{base_branch}...HEAD"],
            capture_output=True,
            text=True,
            cwd=cwd,
            encoding='utf-8',
            errors='replace',
            timeout=Config.GIT_TIMEOUT,
            stdin=subprocess.DEVNULL
        )
        print(f"[DEBUG] Git diff --name-status completed", file=sys.stderr)
        
        # Get diff statistics
        print(f"[DEBUG] Running git diff --stat", file=sys.stderr)
        stat_result = subprocess.run(
            [Config.GIT_EXECUTABLE, "diff", "--stat", f"{base_branch}...HEAD"],
            capture_output=True,
            text=True,
            cwd=cwd,
            encoding='utf-8',
            errors='replace',
            timeout=Config.GIT_TIMEOUT,
            stdin=subprocess.DEVNULL
        )
        print(f"[DEBUG] Git diff --stat completed", file=sys.stderr)
        
        # Get the actual diff if requested
        diff_content = ""
        truncated = False
        total_diff_lines = 0
        
        if include_diff:
            print(f"[DEBUG] Running git diff (full)", file=sys.stderr)
            diff_result = subprocess.run(
                [Config.GIT_EXECUTABLE, "diff", f"{base_branch}...HEAD"],
                capture_output=True,
                text=True,
                cwd=cwd,
                encoding='utf-8',
                errors='replace',
                timeout=Config.GIT_TIMEOUT,
                stdin=subprocess.DEVNULL
            )
            print(f"[DEBUG] Git diff (full) completed", file=sys.stderr)
            diff_lines = diff_result.stdout.split('\n')
            total_diff_lines = len(diff_lines)
            
            # Check if we need to truncate
            if total_diff_lines > max_diff_lines:
                diff_content = '\n'.join(diff_lines[:max_diff_lines])
                diff_content += f"\n\n... Output truncated. Showing {max_diff_lines} of {total_diff_lines} lines ..."
                diff_content += "\n... Use max_diff_lines parameter to see more ..."
                truncated = True
            else:
                diff_content = diff_result.stdout
        
        # Get commit messages for context
        print(f"[DEBUG] Running git log", file=sys.stderr)
        commits_result = subprocess.run(
            [Config.GIT_EXECUTABLE, "log", "--oneline", f"{base_branch}..HEAD"],
            capture_output=True,
            text=True,
            cwd=cwd,
            encoding='utf-8',
            errors='replace',
            timeout=Config.GIT_TIMEOUT,
            stdin=subprocess.DEVNULL
        )
        print(f"[DEBUG] Git log completed", file=sys.stderr)
        
        analysis = {
            "base_branch": base_branch,
            "files_changed": files_result.stdout,
            "statistics": stat_result.stdout,
            "commits": commits_result.stdout,
            "diff": diff_content if include_diff else "Diff not included (set include_diff=true to see full diff)",
            "truncated": truncated,
            "total_diff_lines": total_diff_lines,
            "repository_path": cwd
        }
        
        print(f"[DEBUG] Returning analysis result", file=sys.stderr)
        return json.dumps(analysis, indent=2)
        
    except subprocess.TimeoutExpired:
        print(f"[DEBUG] Timeout error", file=sys.stderr)
        return json.dumps({
            "error": "Git command timed out",
            "suggestion": "The repository might be very large. Try reducing max_diff_lines"
        })
    except subprocess.CalledProcessError as e:
        print(f"[DEBUG] Git error: {e}", file=sys.stderr)
        return json.dumps({
            "error": f"Git error: {e.stderr if e.stderr else 'Unknown error'}",
            "suggestion": "Make sure you're in a git repository and the base branch exists"
        })
    except Exception as e:
        print(f"[DEBUG] Unexpected error: {e}", file=sys.stderr)
        return json.dumps({
            "error": str(e),
            "type": type(e).__name__
        })
