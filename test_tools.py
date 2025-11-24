"""
Test utilities for validating PR Agent MCP server
"""

import asyncio
from server import analyze_file_changes, get_pr_templates, suggest_template


async def test_analyze_changes():
    """Test analyzing file changes"""
    print("\n🔍 Testing analyze_file_changes...")
    result = await analyze_file_changes(base_branch="main", include_diff=True, max_diff_lines=100)
    print(result)


async def test_get_templates():
    """Test getting PR templates"""
    print("\n📋 Testing get_pr_templates...")
    result = await get_pr_templates()
    print(result)


async def test_suggest_template():
    """Test suggesting a template"""
    print("\n🎯 Testing suggest_template...")
    result = await suggest_template(
        changes_summary="Added new FastAPI HTTP wrapper for easier testing",
        change_type="feature"
    )
    print(result)


async def main():
    """Run all tests"""
    print("=" * 60)
    print("PR Agent MCP Server - Test Suite")
    print("=" * 60)
    
    try:
        await test_analyze_changes()
    except Exception as e:
        print(f"❌ Error in analyze_file_changes: {e}")
    
    try:
        await test_get_templates()
    except Exception as e:
        print(f"❌ Error in get_pr_templates: {e}")
    
    try:
        await test_suggest_template()
    except Exception as e:
        print(f"❌ Error in suggest_template: {e}")


if __name__ == "__main__":
    asyncio.run(main())
