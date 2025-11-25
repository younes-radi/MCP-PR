"""
Webhook Server for GitHub Actions Events
Receives and stores GitHub webhook events for MCP tool consumption
"""

import json
import sys
import hmac
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Optional

from aiohttp import web

try:
    from config import Config
except ImportError:
    from src.config import Config

# Event storage
events_store = {"events": []}


def verify_signature(payload_body: bytes, signature_header: str, secret: str) -> bool:
    """Verify GitHub webhook signature using HMAC SHA-256."""
    if not secret:
        # If no secret configured, skip verification (development mode)
        print("[WARN] No webhook secret configured - skipping signature verification", file=sys.stderr)
        return True
    
    if not signature_header:
        return False
    
    hash_algorithm, github_signature = signature_header.split('=')
    algorithm = hashlib.sha256 if hash_algorithm == 'sha256' else hashlib.sha1
    
    mac = hmac.new(secret.encode(), msg=payload_body, digestmod=algorithm)
    expected_signature = mac.hexdigest()
    
    return hmac.compare_digest(expected_signature, github_signature)


async def handle_github_webhook(request: web.Request) -> web.Response:
    """Handle incoming GitHub webhook events."""
    try:
        # Get signature for verification
        signature = request.headers.get('X-Hub-Signature-256') or request.headers.get('X-Hub-Signature')
        event_type = request.headers.get('X-GitHub-Event')
        delivery_id = request.headers.get('X-GitHub-Delivery')
        
        # Read payload
        payload_body = await request.read()
        
        # Verify signature
        if Config.GITHUB_WEBHOOK_SECRET:
            if not verify_signature(payload_body, signature, Config.GITHUB_WEBHOOK_SECRET):
                print(f"[WARN] Invalid webhook signature from {request.remote}", file=sys.stderr)
                return web.json_response(
                    {"error": "Invalid signature"},
                    status=401
                )
        
        # Parse payload
        try:
            payload = json.loads(payload_body)
        except json.JSONDecodeError:
            return web.json_response(
                {"error": "Invalid JSON payload"},
                status=400
            )
        
        print(f"[INFO] Received {event_type} event (delivery: {delivery_id})", file=sys.stderr)
        
        # Process the event
        event_data = process_event(event_type, payload, delivery_id)
        
        # Store the event
        store_event(event_data)
        
        return web.json_response(
            {
                "status": "received",
                "event_type": event_type,
                "delivery_id": delivery_id
            },
            status=200
        )
        
    except Exception as e:
        print(f"[ERROR] Webhook handler error: {e}", file=sys.stderr)
        return web.json_response(
            {"error": "Internal server error", "details": str(e)},
            status=500
        )


def process_event(event_type: str, payload: dict, delivery_id: str) -> dict:
    """Process and extract relevant information from GitHub event."""
    timestamp = datetime.utcnow().isoformat() + 'Z'
    
    # Base event data
    event_data = {
        "delivery_id": delivery_id,
        "event_type": event_type,
        "timestamp": timestamp,
        "repository": payload.get('repository', {}).get('full_name', 'unknown'),
    }
    
    # Extract workflow_run specific data
    if event_type == 'workflow_run':
        workflow_run = payload.get('workflow_run', {})
        event_data.update({
            "workflow_name": workflow_run.get('name'),
            "workflow_id": workflow_run.get('id'),
            "status": workflow_run.get('status'),
            "conclusion": workflow_run.get('conclusion'),
            "branch": workflow_run.get('head_branch'),
            "commit_sha": workflow_run.get('head_sha'),
            "commit_message": workflow_run.get('head_commit', {}).get('message', ''),
            "actor": workflow_run.get('actor', {}).get('login'),
            "html_url": workflow_run.get('html_url'),
            "run_number": workflow_run.get('run_number'),
            "run_attempt": workflow_run.get('run_attempt'),
        })
    
    # Extract workflow_job specific data
    elif event_type == 'workflow_job':
        workflow_job = payload.get('workflow_job', {})
        event_data.update({
            "job_name": workflow_job.get('name'),
            "job_id": workflow_job.get('id'),
            "status": workflow_job.get('status'),
            "conclusion": workflow_job.get('conclusion'),
            "workflow_name": workflow_job.get('workflow_name'),
            "branch": workflow_job.get('head_branch'),
            "html_url": workflow_job.get('html_url'),
            "runner_name": workflow_job.get('runner_name'),
        })
    
    # Extract check_run specific data
    elif event_type == 'check_run':
        check_run = payload.get('check_run', {})
        event_data.update({
            "check_name": check_run.get('name'),
            "check_id": check_run.get('id'),
            "status": check_run.get('status'),
            "conclusion": check_run.get('conclusion'),
            "html_url": check_run.get('html_url'),
            "branch": payload.get('check_run', {}).get('check_suite', {}).get('head_branch'),
        })
    
    # Extract push event data
    elif event_type == 'push':
        event_data.update({
            "branch": payload.get('ref', '').replace('refs/heads/', ''),
            "commit_sha": payload.get('after'),
            "commit_message": payload.get('head_commit', {}).get('message', ''),
            "pusher": payload.get('pusher', {}).get('name'),
            "commits_count": len(payload.get('commits', [])),
        })
    
    return event_data


def store_event(event_data: dict):
    """Store event in memory and persist to file."""
    global events_store
    
    # Add to in-memory store
    events_store["events"].insert(0, event_data)  # Most recent first
    
    # Maintain max events limit
    if len(events_store["events"]) > Config.MAX_EVENTS_STORED:
        events_store["events"] = events_store["events"][:Config.MAX_EVENTS_STORED]
    
    # Persist to file
    try:
        Config.EVENTS_FILE_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(Config.EVENTS_FILE_PATH, 'w', encoding='utf-8') as f:
            json.dump(events_store, f, indent=2)
        print(f"[DEBUG] Stored event. Total events: {len(events_store['events'])}", file=sys.stderr)
    except Exception as e:
        print(f"[ERROR] Failed to persist events: {e}", file=sys.stderr)


async def health_check(request: web.Request) -> web.Response:
    """Health check endpoint."""
    return web.json_response({
        "status": "healthy",
        "server": "PR Agent Webhook Server",
        "version": "2.0.0",
        "events_stored": len(events_store["events"]),
        "events_file": str(Config.EVENTS_FILE_PATH),
        "webhook_secret_configured": Config.GITHUB_WEBHOOK_SECRET is not None
    })


async def get_events(request: web.Request) -> web.Response:
    """Get stored events (for debugging)."""
    limit = int(request.query.get('limit', 20))
    events = events_store["events"][:limit]
    
    return web.json_response({
        "events": events,
        "total_count": len(events_store["events"]),
        "returned_count": len(events)
    })


def load_events_from_file():
    """Load events from file on startup."""
    global events_store
    
    try:
        if Config.EVENTS_FILE_PATH.exists():
            with open(Config.EVENTS_FILE_PATH, 'r', encoding='utf-8') as f:
                data = json.load(f)
                events_store = data
                print(f"[INFO] Loaded {len(events_store['events'])} events from file", file=sys.stderr)
        else:
            print("[INFO] No existing events file found, starting fresh", file=sys.stderr)
    except Exception as e:
        print(f"[WARN] Failed to load events from file: {e}", file=sys.stderr)
        events_store = {"events": []}


async def on_startup(app: web.Application):
    """Run on server startup."""
    print(f"[INFO] Starting webhook server on {Config.WEBHOOK_HOST}:{Config.WEBHOOK_PORT}", file=sys.stderr)
    print(f"[INFO] Events will be stored in: {Config.EVENTS_FILE_PATH}", file=sys.stderr)
    print(f"[INFO] Max events to store: {Config.MAX_EVENTS_STORED}", file=sys.stderr)
    
    # Validate configuration
    warnings = Config.validate()
    for warning in warnings:
        print(f"[WARN] {warning}", file=sys.stderr)
    
    # Load existing events
    load_events_from_file()


def create_app() -> web.Application:
    """Create and configure the aiohttp application."""
    app = web.Application()
    
    # Add routes
    app.router.add_post('/webhook/github', handle_github_webhook)
    app.router.add_get('/health', health_check)
    app.router.add_get('/events', get_events)
    
    # Add startup handler
    app.on_startup.append(on_startup)
    
    return app


if __name__ == "__main__":
    app = create_app()
    
    print("=" * 60, file=sys.stderr)
    print("PR Agent Webhook Server", file=sys.stderr)
    print("=" * 60, file=sys.stderr)
    print(f"Listening on: http://{Config.WEBHOOK_HOST}:{Config.WEBHOOK_PORT}", file=sys.stderr)
    print(f"Webhook endpoint: http://{Config.WEBHOOK_HOST}:{Config.WEBHOOK_PORT}/webhook/github", file=sys.stderr)
    print(f"Health check: http://{Config.WEBHOOK_HOST}:{Config.WEBHOOK_PORT}/health", file=sys.stderr)
    print("=" * 60, file=sys.stderr)
    
    web.run_app(app, host=Config.WEBHOOK_HOST, port=Config.WEBHOOK_PORT)
