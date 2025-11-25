"""
Tests for git_tools module
"""

import pytest
import json
from unittest.mock import patch, MagicMock
from src.tools.git_tools import analyze_file_changes


@pytest.mark.asyncio
async def test_analyze_file_changes_success():
    """Test successful git analysis"""
    # Mock subprocess.run to return success
    mock_result = MagicMock()
    mock_result.returncode = 0
    mock_result.stdout = "test output"
    mock_result.stderr = ""
    
    with patch('src.tools.git_tools.subprocess.run', return_value=mock_result):
        result = await analyze_file_changes(
            base_branch="main",
            include_diff=False,
            repository_path="/fake/path"
        )
        
        data = json.loads(result)
        assert "base_branch" in data
        assert data["base_branch"] == "main"


@pytest.mark.asyncio
async def test_analyze_file_changes_not_git_repo():
    """Test behavior when not a git repository"""
    mock_result = MagicMock()
    mock_result.returncode = 1
    mock_result.stderr = "not a git repository"
    
    with patch('src.tools.git_tools.subprocess.run', return_value=mock_result):
        result = await analyze_file_changes(repository_path="/fake/path")
        
        data = json.loads(result)
        assert "error" in data
        assert "not a git repository" in data["error"].lower()


@pytest.mark.asyncio
async def test_analyze_file_changes_timeout():
    """Test timeout handling"""
    import subprocess
    
    with patch('src.tools.git_tools.subprocess.run', side_effect=subprocess.TimeoutExpired("git", 5)):
        result = await analyze_file_changes(repository_path="/fake/path")
        
        data = json.loads(result)
        assert "error" in data
        assert "timed out" in data["error"].lower()
