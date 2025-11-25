#!/usr/bin/env python3
"""
PR Agent Workflow Server
A comprehensive MCP server for PR management and CI/CD monitoring.

This server provides:
- Git repository analysis
- PR template suggestions  
- GitHub Actions monitoring
- CI/CD workflow status tracking
- Structured prompts for common workflows
"""

import sys
from mcp.server.fastmcp import FastMCP

# Import configuration
from src.config import Config

# Import tools
from src.tools.git_tools import analyze_file_changes
from src.tools.template_tools import get_pr_templates, suggest_template
from src.tools.ci_tools import get_recent_actions_events, get_workflow_status

# Import prompts
from src.prompts.ci_prompts import (
    analyze_ci_failures,
    deployment_status_report,
    comprehensive_pr_review,
    troubleshoot_failed_workflow,
)

# Initialize the FastMCP server
mcp = FastMCP(Config.MCP_SERVER_NAME)

# Validate configuration on startup
print("[INFO] Validating configuration...", file=sys.stderr)
warnings = Config.validate()
for warning in warnings:
    print(f"[WARN] {warning}", file=sys.stderr)
if not warnings:
    print("[INFO] Configuration validated successfully", file=sys.stderr)


# ============================================================================
# Git Analysis Tools
# ============================================================================

@mcp.tool()
async def analyze_file_changes_tool(
    base_branch: str = Config.DEFAULT_BASE_BRANCH,
    include_diff: bool = True,
    max_diff_lines: int = Config.MAX_DIFF_LINES,
    repository_path: str = Config.DEFAULT_REPOSITORY_PATH
) -> str:
    """Get the full diff and list of changed files in a git repository.
    
    Grabs all the changes including file statistics, commit messages, and detailed diffs.
    Perfect for understanding what changed in a PR before selecting a template.
    
    Args:
        base_branch: Base branch to compare against
        include_diff: Include the full diff content
        max_diff_lines: Maximum number of diff lines to include
        repository_path: Full path to the git repository
    
    Returns:
        JSON string containing file changes, statistics, commits, and diff content
    """
    return await analyze_file_changes(base_branch, include_diff, max_diff_lines, repository_path)


# ============================================================================
# PR Template Tools
# ============================================================================

@mcp.tool()
async def get_pr_templates_tool() -> str:
    """List available PR templates with their content.
    
    Shows Claude all 7 available templates to choose from:
    - Bug Fix, Feature, Documentation, Refactor, Test, Performance, Security
    
    Returns:
        JSON array of templates with filename, type, and content
    """
    return await get_pr_templates()


@mcp.tool()
async def suggest_template_tool(changes_summary: str, change_type: str) -> str:
    """Let Claude analyze the changes and suggest the most appropriate PR template.
    
    Args:
        changes_summary: Analysis of what the changes do
        change_type: Type of change (bug/fix, feature/enhancement, docs, refactor, test, performance, security)
    
    Returns:
        JSON with recommended template, reasoning, and usage hints
    """
    return await suggest_template(changes_summary, change_type)


# ============================================================================
# CI/CD Monitoring Tools
# ============================================================================

@mcp.tool()
async def get_recent_actions_events_tool(
    event_type: str = None,
    status: str = None,
    repository: str = None,
    limit: int = 20
) -> str:
    """Get recent GitHub Actions events from the webhook event store.
    
    Retrieves and filters GitHub Actions events received via webhook server.
    
    Args:
        event_type: Filter by event type (workflow_run, workflow_job, check_run)
        status: Filter by status (completed, in_progress, success, failure)
        repository: Filter by repository name
        limit: Maximum number of events to return
    
    Returns:
        JSON array of filtered events with timestamps and status
    """
    return await get_recent_actions_events(event_type, status, repository, limit)


@mcp.tool()
async def get_workflow_status_tool(
    workflow_name: str = None,
    branch: str = None,
    include_successful: bool = False,
    limit: int = 10
) -> str:
    """Analyze GitHub Actions workflow status and identify failures.
    
    Examines workflow runs to find failures and track CI/CD health.
    
    Args:
        workflow_name: Filter by specific workflow name
        branch: Filter by branch name
        include_successful: Include successful runs (default: only failures)
        limit: Maximum number of workflow runs to analyze
    
    Returns:
        JSON with workflow analysis, failure details, and success rate
    """
    return await get_workflow_status(workflow_name, branch, include_successful, limit)


# ============================================================================
# MCP Prompts for Workflow Patterns
# ============================================================================

@mcp.prompt()
async def analyze_ci_failures_prompt():
    """Step-by-step guide for analyzing CI/CD failures systematically."""
    return await analyze_ci_failures()


@mcp.prompt()
async def deployment_status_report_prompt():
    """Generate a formatted deployment status report from CI/CD data."""
    return await deployment_status_report()


@mcp.prompt()
async def comprehensive_pr_review_prompt():
    """Perform a complete PR review combining code analysis and CI status."""
    return await comprehensive_pr_review()


@mcp.prompt()
async def troubleshoot_failed_workflow_prompt():
    """Systematic debugging guide for failed GitHub Actions workflows."""
    return await troubleshoot_failed_workflow()


# ============================================================================
# Server Entry Point
# ============================================================================


if __name__ == "__main__":
    print("=" * 70, file=sys.stderr)
    print("PR Agent Workflow Server v2.0", file=sys.stderr)
    print("=" * 70, file=sys.stderr)
    print("Tools available:", file=sys.stderr)
    print("  • analyze_file_changes - Git repository analysis", file=sys.stderr)
    print("  • get_pr_templates - List PR templates", file=sys.stderr)
    print("  • suggest_template - Get template recommendation", file=sys.stderr)
    print("  • get_recent_actions_events - GitHub Actions events", file=sys.stderr)
    print("  • get_workflow_status - CI/CD workflow analysis", file=sys.stderr)
    print("\nPrompts available:", file=sys.stderr)
    print("  • analyze_ci_failures - CI failure investigation guide", file=sys.stderr)
    print("  • deployment_status_report - Deployment report template", file=sys.stderr)
    print("  • comprehensive_pr_review - Full PR review workflow", file=sys.stderr)
    print("  • troubleshoot_failed_workflow - Workflow debugging guide", file=sys.stderr)
    print("=" * 70, file=sys.stderr)
    print("\nStarting MCP server via stdio transport...", file=sys.stderr)
    
    # Run the MCP server
    mcp.run()
