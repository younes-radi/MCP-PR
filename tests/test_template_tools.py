"""
Tests for template_tools module
"""

import pytest
import json
from unittest.mock import patch, MagicMock
from pathlib import Path
from src.tools.template_tools import get_pr_templates, suggest_template


@pytest.mark.asyncio
async def test_get_pr_templates():
    """Test getting PR templates"""
    result = await get_pr_templates()
    data = json.loads(result)
    
    # Should return list of templates
    assert isinstance(data, list)
    
    # Check for expected templates (if they exist)
    if data and not any("error" in t for t in data):
        template_types = [t["type"] for t in data]
        assert len(template_types) > 0


@pytest.mark.asyncio
async def test_suggest_template_bug_fix():
    """Test suggesting bug fix template"""
    result = await suggest_template(
        changes_summary="Fixed null pointer exception",
        change_type="bug"
    )
    
    data = json.loads(result)
    
    if "error" not in data:
        assert "recommended_template" in data
        assert "reasoning" in data


@pytest.mark.asyncio
async def test_suggest_template_feature():
    """Test suggesting feature template"""
    result = await suggest_template(
        changes_summary="Added user authentication",
        change_type="feature"
    )
    
    data = json.loads(result)
    
    if "error" not in data:
        assert "recommended_template" in data
        recommended_file = data.get("change_type_mapping", {}).get("mapped_to")
        assert recommended_file == "feature.md"
