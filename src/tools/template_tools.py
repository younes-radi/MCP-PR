"""
PR Template management tools
Tools for listing and suggesting appropriate PR templates
"""

import json
from typing import Optional

try:
    from ..config import Config, DEFAULT_TEMPLATES, TYPE_MAPPING
except ImportError:
    from src.config import Config, DEFAULT_TEMPLATES, TYPE_MAPPING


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
            template_path = Config.TEMPLATES_DIR_PATH / filename
            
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
            "templates_dir": str(Config.TEMPLATES_DIR_PATH)
        })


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
