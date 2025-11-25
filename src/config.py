"""
Configuration management for PR Agent Workflow Server
Centralizes all settings and environment variables
"""

import os
from pathlib import Path
from typing import Optional

# Base paths
BASE_DIR = Path(__file__).parent.parent
TEMPLATES_DIR = BASE_DIR / "templates"
EVENTS_FILE = BASE_DIR / "github_events.json"
SRC_DIR = Path(__file__).parent

class Config:
    """Centralized configuration with environment variable support"""
    
    # Git settings
    GIT_EXECUTABLE: str = os.getenv(
        "GIT_EXECUTABLE",
        r"C:\Users\younes.radi\AppData\Local\Programs\Git\cmd\git.exe"
    )
    DEFAULT_BASE_BRANCH: str = os.getenv("DEFAULT_BASE_BRANCH", "main")
    DEFAULT_REPOSITORY_PATH: str = os.getenv(
        "DEFAULT_REPOSITORY_PATH",
        r"C:\Users\younes.radi\MCP_Course\mcp-pr\PR Agent Workflow Server"
    )
    
    # Diff settings
    MAX_DIFF_LINES: int = int(os.getenv("MAX_DIFF_LINES", "500"))
    GIT_TIMEOUT: int = int(os.getenv("GIT_TIMEOUT", "10"))
    
    # Webhook settings
    WEBHOOK_HOST: str = os.getenv("WEBHOOK_HOST", "0.0.0.0")
    WEBHOOK_PORT: int = int(os.getenv("WEBHOOK_PORT", "8080"))
    GITHUB_WEBHOOK_SECRET: Optional[str] = os.getenv("GITHUB_WEBHOOK_SECRET")
    
    # Event storage settings
    MAX_EVENTS_STORED: int = int(os.getenv("MAX_EVENTS_STORED", "100"))
    EVENTS_FILE_PATH: Path = Path(os.getenv("EVENTS_FILE_PATH", str(EVENTS_FILE)))
    
    # Slack settings (for future use)
    SLACK_WEBHOOK_URL: Optional[str] = os.getenv("SLACK_WEBHOOK_URL")
    
    # Paths
    TEMPLATES_DIR_PATH: Path = Path(os.getenv("TEMPLATES_DIR", str(TEMPLATES_DIR)))
    
    # MCP settings
    MCP_SERVER_NAME: str = os.getenv("MCP_SERVER_NAME", "pr-agent-workflow")
    
    @classmethod
    def validate(cls) -> list[str]:
        """Validate configuration and return list of warnings/errors"""
        warnings = []
        
        if not Path(cls.GIT_EXECUTABLE).exists():
            warnings.append(f"Git executable not found at {cls.GIT_EXECUTABLE}")
        
        if not cls.TEMPLATES_DIR_PATH.exists():
            warnings.append(f"Templates directory not found at {cls.TEMPLATES_DIR_PATH}")
        
        if cls.GITHUB_WEBHOOK_SECRET is None:
            warnings.append("GITHUB_WEBHOOK_SECRET not set - webhook signatures will not be validated")
        
        return warnings


# Default PR templates mapping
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
