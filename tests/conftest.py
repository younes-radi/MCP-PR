"""
Configuration for pytest
"""

import pytest
import sys
from pathlib import Path

# Add src directory to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))


@pytest.fixture
def temp_events_file(tmp_path):
    """Create a temporary events file for testing"""
    events_file = tmp_path / "test_events.json"
    events_file.write_text('{"events": []}')
    return events_file


@pytest.fixture
def sample_templates_dir(tmp_path):
    """Create temporary templates directory for testing"""
    templates_dir = tmp_path / "templates"
    templates_dir.mkdir()
    
    # Create sample templates
    (templates_dir / "bug.md").write_text("# Bug Template\n## Description\n...")
    (templates_dir / "feature.md").write_text("# Feature Template\n## Description\n...")
    
    return templates_dir
