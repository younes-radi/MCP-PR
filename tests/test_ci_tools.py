"""
Tests for ci_tools module
"""

import pytest
import json
from pathlib import Path
from unittest.mock import patch, mock_open
from src.tools.ci_tools import get_recent_actions_events, get_workflow_status


@pytest.fixture
def sample_events():
    """Sample events data for testing"""
    return {
        "events": [
            {
                "delivery_id": "test-123",
                "event_type": "workflow_run",
                "timestamp": "2024-11-25T10:00:00Z",
                "repository": "test/repo",
                "workflow_name": "CI",
                "status": "completed",
                "conclusion": "success",
                "branch": "main"
            },
            {
                "delivery_id": "test-456",
                "event_type": "workflow_run",
                "timestamp": "2024-11-25T09:00:00Z",
                "repository": "test/repo",
                "workflow_name": "CI",
                "status": "completed",
                "conclusion": "failure",
                "branch": "develop"
            }
        ]
    }


@pytest.mark.asyncio
async def test_get_recent_actions_events_no_file():
    """Test when events file doesn't exist"""
    with patch('src.tools.ci_tools.Config.EVENTS_FILE_PATH', Path("nonexistent.json")):
        result = await get_recent_actions_events()
        data = json.loads(result)
        
        assert "events" in data
        assert len(data["events"]) == 0
        assert "message" in data


@pytest.mark.asyncio
async def test_get_recent_actions_events_with_data(sample_events):
    """Test getting events with data"""
    mock_file = json.dumps(sample_events)
    
    with patch('builtins.open', mock_open(read_data=mock_file)):
        with patch('src.tools.ci_tools.Config.EVENTS_FILE_PATH.exists', return_value=True):
            result = await get_recent_actions_events(limit=10)
            data = json.loads(result)
            
            assert "events" in data
            assert data["total_count"] == 2


@pytest.mark.asyncio
async def test_get_recent_actions_events_filter_by_type(sample_events):
    """Test filtering events by type"""
    mock_file = json.dumps(sample_events)
    
    with patch('builtins.open', mock_open(read_data=mock_file)):
        with patch('src.tools.ci_tools.Config.EVENTS_FILE_PATH.exists', return_value=True):
            result = await get_recent_actions_events(event_type="workflow_run")
            data = json.loads(result)
            
            assert all(e["event_type"] == "workflow_run" for e in data["events"])


@pytest.mark.asyncio
async def test_get_workflow_status_no_file():
    """Test workflow status when no events file exists"""
    with patch('src.tools.ci_tools.Config.EVENTS_FILE_PATH', Path("nonexistent.json")):
        result = await get_workflow_status()
        data = json.loads(result)
        
        assert "summary" in data
        assert data["summary"]["total_analyzed"] == 0


@pytest.mark.asyncio
async def test_get_workflow_status_with_failures(sample_events):
    """Test workflow status analysis with failures"""
    mock_file = json.dumps(sample_events)
    
    with patch('builtins.open', mock_open(read_data=mock_file)):
        with patch('src.tools.ci_tools.Config.EVENTS_FILE_PATH.exists', return_value=True):
            result = await get_workflow_status(include_successful=True)
            data = json.loads(result)
            
            assert "summary" in data
            assert data["summary"]["total_analyzed"] > 0
            assert "success_rate" in data
