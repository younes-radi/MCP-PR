#!/usr/bin/env python3
"""
PR Agent MCP Server
A FastMCP server that provides intelligent tools for analyzing git changes,
listing PR templates, and suggesting the most appropriate template.
"""

import json
import os
import subprocess
from typing import Optional
from pathlib import Path

from mcp.server.fastmcp import FastMCP

# Initialize the FastMCP server
mcp = FastMCP("pr-agent")

# PR template directory
TEMPLATES_DIR = Path(__file__).parent / "templates"

# Default PR templates
DEFAULT_TEMPLATES = {
    "bug.md": "Bug Fix",
    "feature.md": "Feature",
    "docs.md": "Documentation",
    "refactor.md": "Refactor",
    "test.md": "Test",
    "performance.md": "Performance",
    "security.md": "Security"
}

# Type mapping for PR templates
TYPE_MAPPING = {
    "bug": "bug.md",
    "fix": "bug.md",
    "feature": "feature.md",
    "enhancement": "feature.md",
    "docs": "docs.md",
    "documentation": "docs.md",
    "refactor": "refactor.md",
    "cleanup": "refactor.md",
    "test": "test.md",
    "testing": "test.md",
    "performance": "performance.md",
    "optimization": "performance.md",
    "perf": "performance.md",
    "security": "security.md"
}


@mcp.tool()
async def analyze_file_changes(
    base_branch: str = "main",
    include_diff: bool = True,
    max_diff_lines: int = 500,
    working_directory: Optional[str] = None
) -> str:
    """Get the full diff and list of changed files in the current git repository.
    
    Grabs all the changes including file statistics, commit messages, and detailed diffs.
    Perfect for understanding what changed in a PR before selecting a template.
    
    Args:
        base_branch: Base branch to compare against (default: main)
        include_diff: Include the full diff content (default: true)
        max_diff_lines: Maximum number of diff lines to include (default: 500)
        working_directory: Directory to run git commands in (default: current directory)
    
    Returns:
        JSON string containing file changes, statistics, commits, and diff content
    """
    try:
        # Try to get working directory from roots first
        if working_directory is None:
            try:
                context = mcp.get_context()
                roots_result = await context.session.list_roots()
                # Get the first root - Claude Desktop sets this to the CWD
                root = roots_result.roots[0]
                # FileUrl object has a .path property that gives us the path directly
                working_directory = root.uri.path
            except Exception:
                # If we can't get roots, fall back to current directory
                pass
        
        # Use provided working directory or current directory
        cwd = working_directory if working_directory else os.getcwd()
        
        # Debug output
        debug_info = {
            "provided_working_directory": working_directory,
            "actual_cwd": cwd,
            "server_process_cwd": os.getcwd(),
            "server_file_location": str(Path(__file__).parent),
            "roots_check": None
        }
        
        # Add roots debug info
        try:
            context = mcp.get_context()
            roots_result = await context.session.list_roots()
            debug_info["roots_check"] = {
                "found": True,
                "count": len(roots_result.roots),
                "roots": [str(root.uri) for root in roots_result.roots]
            }
        except Exception as e:
            debug_info["roots_check"] = {
                "found": False,
                "error": str(e)
            }
        
        # Get list of changed files
        files_result = subprocess.run(
            ["git", "diff", "--name-status", f"{base_branch}...HEAD"],
            capture_output=True,
            text=True,
            check=True,
            cwd=cwd
        )
        
        # Get diff statistics
        stat_result = subprocess.run(
            ["git", "diff", "--stat", f"{base_branch}...HEAD"],
            capture_output=True,
            text=True,
            cwd=cwd
        )
        
        # Get the actual diff if requested
        diff_content = ""
        truncated = False
        total_diff_lines = 0
        
        if include_diff:
            diff_result = subprocess.run(
                ["git", "diff", f"{base_branch}...HEAD"],
                capture_output=True,
                text=True,
                cwd=cwd
            )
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
        commits_result = subprocess.run(
            ["git", "log", "--oneline", f"{base_branch}..HEAD"],
            capture_output=True,
            text=True,
            cwd=cwd
        )
        
        analysis = {
            "base_branch": base_branch,
            "files_changed": files_result.stdout,
            "statistics": stat_result.stdout,
            "commits": commits_result.stdout,
            "diff": diff_content if include_diff else "Diff not included (set include_diff=true to see full diff)",
            "truncated": truncated,
            "total_diff_lines": total_diff_lines,
            "_debug": debug_info
        }
        
        return json.dumps(analysis, indent=2)
        
    except subprocess.CalledProcessError as e:
        return json.dumps({
            "error": f"Git error: {e.stderr}",
            "suggestion": "Make sure you're in a git repository and the base branch exists"
        })
    except Exception as e:
        return json.dumps({
            "error": str(e),
            "type": type(e).__name__
        })


@mcp.tool()
async def get_pr_templates() -> str:
    """List available PR templates with their content.
    
    Shows Claude all 7 available templates to choose from:
    - Bug Fix
    - Feature
    - Documentation
    - Refactor
    - Test
    - Performance
    - Security
    
    Returns:
        JSON array of templates with filename, type, and content
    """
    try:
        templates = []
        
        for filename, template_type in DEFAULT_TEMPLATES.items():
            template_path = TEMPLATES_DIR / filename
            
            if template_path.exists():
                templates.append({
                    "filename": filename,
                    "type": template_type,
                    "content": template_path.read_text(encoding="utf-8")
                })
            else:
                templates.append({
                    "filename": filename,
                    "type": template_type,
                    "content": f"Template file not found at {template_path}",
                    "error": "File not found"
                })
        
        return json.dumps(templates, indent=2)
        
    except Exception as e:
        return json.dumps({
            "error": str(e),
            "type": type(e).__name__,
            "templates_dir": str(TEMPLATES_DIR)
        })


@mcp.tool()
async def suggest_template(changes_summary: str, change_type: str) -> str:
    """Let Claude analyze the changes and suggest the most appropriate PR template.
    
    This is where the magic happens! Claude picks the best template based on
    the type of changes detected.
    
    Args:
        changes_summary: Your analysis of what the changes do
        change_type: The type of change you've identified 
                     (bug/fix, feature/enhancement, docs/documentation, 
                      refactor/cleanup, test/testing, performance/optimization/perf, security)
    
    Returns:
        JSON with recommended template, reasoning, and usage hints
    """
    try:
        # Get available templates
        templates_response = await get_pr_templates()
        templates = json.loads(templates_response)
        
        # Handle error case from get_pr_templates
        if isinstance(templates, dict) and "error" in templates:
            return templates_response
        
        # Find matching template
        template_file = TYPE_MAPPING.get(change_type.lower(), "feature.md")
        selected_template = next(
            (t for t in templates if t["filename"] == template_file),
            templates[0] if templates else None
        )
        
        if selected_template is None:
            return json.dumps({
                "error": "No templates available",
                "suggestion": "Check that templates directory exists and contains template files"
            })
        
        suggestion = {
            "recommended_template": selected_template,
            "reasoning": f"Based on your analysis: '{changes_summary}', this appears to be a {change_type} change.",
            "template_content": selected_template["content"],
            "usage_hint": "Claude can help you fill out this template based on the specific changes in your PR.",
            "change_type_mapping": {
                "provided": change_type,
                "mapped_to": template_file,
                "available_types": list(TYPE_MAPPING.keys())
            }
        }
        
        return json.dumps(suggestion, indent=2)
        
    except Exception as e:
        return json.dumps({
            "error": str(e),
            "type": type(e).__name__
        })


if __name__ == "__main__":
    # Run the MCP server
    mcp.run()
