"""
Optional: FastAPI wrapper for HTTP/SSE access to the MCP server
This allows testing the server on a local port like http://localhost:8000
"""

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
import json
import asyncio
from server import analyze_file_changes, get_pr_templates, suggest_template

app = FastAPI(title="PR Agent MCP Server", version="1.0.0")


@app.get("/")
async def root():
    """API documentation"""
    return {
        "name": "PR Agent MCP Server",
        "version": "1.0.0",
        "description": "MCP server for PR template suggestions",
        "endpoints": {
            "GET /": "This documentation",
            "GET /analyze": "Analyze file changes",
            "GET /templates": "Get PR templates",
            "POST /suggest": "Suggest PR template"
        }
    }


@app.get("/analyze")
async def analyze(base_branch: str = "main", include_diff: bool = True):
    """Analyze file changes"""
    result = await analyze_file_changes(base_branch, include_diff)
    return json.loads(result)


@app.get("/templates")
async def templates():
    """Get available templates"""
    result = await get_pr_templates()
    return json.loads(result)


@app.post("/suggest")
async def suggest(changes_summary: str, change_type: str):
    """Suggest a template based on changes"""
    result = await suggest_template(changes_summary, change_type)
    return json.loads(result)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
