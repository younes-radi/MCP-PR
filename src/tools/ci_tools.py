"""
CI/CD monitoring tools
Tools for tracking GitHub Actions events and workflow status
"""

import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

try:
    from ..config import Config
except ImportError:
    from src.config import Config


async def get_recent_actions_events(
    event_type: Optional[str] = None,
    status: Optional[str] = None,
    repository: Optional[str] = None,
    limit: int = 20
) -> str:
    """Get recent GitHub Actions events from the webhook event store.
    
    Retrieves and filters GitHub Actions events that have been received
    via the webhook server. Perfect for monitoring CI/CD pipeline activity.
    
    Args:
        event_type: Filter by event type (workflow_run, workflow_job, check_run, etc.)
        status: Filter by status (completed, in_progress, queued, success, failure)
        repository: Filter by repository name
        limit: Maximum number of events to return (default: 20)
    
    Returns:
        JSON array of filtered events with timestamps, workflow info, and status
    """
    print(f"[DEBUG] Getting recent GitHub Actions events", file=sys.stderr)
    
    try:
        events_file = Config.EVENTS_FILE_PATH
        
        # Check if events file exists
        if not events_file.exists():
            return json.dumps({
                "events": [],
                "total_count": 0,
                "message": "No events recorded yet. Make sure the webhook server is running and receiving events.",
                "events_file": str(events_file),
                "hint": "Start the webhook server with: python src/webhook_server.py"
            })
        
        # Read events from file
        with open(events_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            all_events = data.get('events', [])
        
        # Filter events
        filtered_events = all_events
        
        if event_type:
            filtered_events = [e for e in filtered_events if e.get('event_type') == event_type]
        
        if status:
            filtered_events = [
                e for e in filtered_events 
                if e.get('status') == status or 
                   e.get('conclusion') == status or
                   e.get('workflow_status') == status
            ]
        
        if repository:
            filtered_events = [
                e for e in filtered_events 
                if repository.lower() in e.get('repository', '').lower()
            ]
        
        # Sort by timestamp (most recent first)
        filtered_events.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
        
        # Apply limit
        limited_events = filtered_events[:limit]
        
        result = {
            "events": limited_events,
            "total_count": len(filtered_events),
            "returned_count": len(limited_events),
            "filters_applied": {
                "event_type": event_type,
                "status": status,
                "repository": repository,
                "limit": limit
            },
            "events_file": str(events_file)
        }
        
        print(f"[DEBUG] Returning {len(limited_events)} events", file=sys.stderr)
        return json.dumps(result, indent=2)
        
    except json.JSONDecodeError as e:
        return json.dumps({
            "error": "Failed to parse events file",
            "details": str(e),
            "suggestion": "The events file may be corrupted. Try deleting it and letting the webhook server recreate it."
        })
    except Exception as e:
        print(f"[DEBUG] Error getting events: {e}", file=sys.stderr)
        return json.dumps({
            "error": str(e),
            "type": type(e).__name__
        })


async def get_workflow_status(
    workflow_name: Optional[str] = None,
    branch: Optional[str] = None,
    include_successful: bool = False,
    limit: int = 10
) -> str:
    """Analyze GitHub Actions workflow status and identify failures.
    
    Examines recent workflow runs to find failures, track CI/CD health,
    and provide insights into build status. Great for debugging failed builds.
    
    Args:
        workflow_name: Filter by specific workflow name (e.g., "CI", "Tests")
        branch: Filter by branch name (e.g., "main", "develop")
        include_successful: Include successful runs in results (default: False, only failures)
        limit: Maximum number of workflow runs to analyze (default: 10)
    
    Returns:
        JSON with workflow analysis, failure details, and success rate
    """
    print(f"[DEBUG] Analyzing workflow status", file=sys.stderr)
    
    try:
        events_file = Config.EVENTS_FILE_PATH
        
        # Check if events file exists
        if not events_file.exists():
            return json.dumps({
                "workflows": [],
                "summary": {
                    "total_analyzed": 0,
                    "failed": 0,
                    "successful": 0,
                    "in_progress": 0
                },
                "message": "No workflow events recorded yet.",
                "hint": "Start the webhook server and trigger some GitHub Actions workflows"
            })
        
        # Read events from file
        with open(events_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            all_events = data.get('events', [])
        
        # Filter for workflow_run events
        workflow_events = [
            e for e in all_events 
            if e.get('event_type') == 'workflow_run'
        ]
        
        # Apply filters
        if workflow_name:
            workflow_events = [
                e for e in workflow_events 
                if workflow_name.lower() in e.get('workflow_name', '').lower()
            ]
        
        if branch:
            workflow_events = [
                e for e in workflow_events 
                if e.get('branch') == branch
            ]
        
        # Sort by timestamp (most recent first)
        workflow_events.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
        
        # Analyze workflows
        workflows_analyzed = []
        stats = {
            "total_analyzed": 0,
            "failed": 0,
            "successful": 0,
            "in_progress": 0,
            "cancelled": 0
        }
        
        for event in workflow_events[:limit]:
            conclusion = event.get('conclusion', '').lower()
            status = event.get('status', '').lower()
            
            # Track statistics
            stats["total_analyzed"] += 1
            
            if conclusion == 'failure':
                stats["failed"] += 1
            elif conclusion == 'success':
                stats["successful"] += 1
            elif status == 'in_progress' or status == 'queued':
                stats["in_progress"] += 1
            elif conclusion == 'cancelled':
                stats["cancelled"] += 1
            
            # Include in results based on filter
            should_include = (
                include_successful or 
                conclusion != 'success' or 
                status in ['in_progress', 'queued']
            )
            
            if should_include:
                workflow_info = {
                    "workflow_name": event.get('workflow_name'),
                    "status": status,
                    "conclusion": conclusion,
                    "branch": event.get('branch'),
                    "repository": event.get('repository'),
                    "timestamp": event.get('timestamp'),
                    "commit_sha": event.get('commit_sha', '')[:7],  # Short SHA
                    "commit_message": event.get('commit_message', ''),
                    "actor": event.get('actor'),
                    "html_url": event.get('html_url')
                }
                
                # Add failure details if applicable
                if conclusion == 'failure':
                    workflow_info["failure_details"] = {
                        "conclusion": conclusion,
                        "needs_attention": True,
                        "suggestion": "Check workflow logs for error details"
                    }
                
                workflows_analyzed.append(workflow_info)
        
        # Calculate success rate
        completed_workflows = stats["failed"] + stats["successful"]
        success_rate = (
            (stats["successful"] / completed_workflows * 100) 
            if completed_workflows > 0 
            else 0
        )
        
        result = {
            "workflows": workflows_analyzed,
            "summary": stats,
            "success_rate": f"{success_rate:.1f}%",
            "filters_applied": {
                "workflow_name": workflow_name,
                "branch": branch,
                "include_successful": include_successful,
                "limit": limit
            },
            "recommendations": []
        }
        
        # Add recommendations based on analysis
        if stats["failed"] > 0:
            result["recommendations"].append(
                f"⚠️ {stats['failed']} workflow(s) failed. Check logs and consider fixing issues."
            )
        
        if success_rate < 80 and completed_workflows >= 5:
            result["recommendations"].append(
                f"📉 Success rate is {success_rate:.1f}%. Consider investigating recurring failures."
            )
        
        if stats["in_progress"] > 3:
            result["recommendations"].append(
                f"⏳ {stats['in_progress']} workflow(s) currently running. Monitor for completion."
            )
        
        print(f"[DEBUG] Analyzed {stats['total_analyzed']} workflows", file=sys.stderr)
        return json.dumps(result, indent=2)
        
    except json.JSONDecodeError as e:
        return json.dumps({
            "error": "Failed to parse events file",
            "details": str(e),
            "suggestion": "The events file may be corrupted. Try deleting it and letting the webhook server recreate it."
        })
    except Exception as e:
        print(f"[DEBUG] Error analyzing workflow status: {e}", file=sys.stderr)
        return json.dumps({
            "error": str(e),
            "type": type(e).__name__
        })
