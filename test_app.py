"""
Test script for the AI Web Testing Tool.
Run this script to verify that all components are working correctly.
"""
import asyncio
import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Add the parent directory to the Python path
sys.path.insert(0, str(Path(__file__).parent))

from main import app

# Test client
client = TestClient(app)

def test_read_main():
    """Test the root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    assert "AI Web Testing Tool" in response.text

def test_run_test_endpoint():
    """Test the test execution endpoint with a simple test case."""
    test_case = "Navigate to example.com and check the title"
    response = client.post(
        "/api/tests/run",
        json={"test_case": test_case}
    )
    assert response.status_code == 200
    data = response.json()
    assert "test_id" in data
    assert data["status"] == "started"
    
    # Check test status
    test_id = data["test_id"]
    response = client.get(f"/api/tests/{test_id}")
    assert response.status_code == 200
    test_data = response.json()
    assert test_data["test_case"] == test_case
    assert test_data["status"] in ["running", "completed"]

@pytest.mark.asyncio
async def test_virtual_cursor():
    """Test the virtual cursor functionality."""
    from app.core.virtual_cursor import VirtualCursor
    from playwright.async_api import async_playwright
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto("https://example.com")
        
        cursor = VirtualCursor(page)
        await cursor.initialize()
        
        # Test cursor movement
        await cursor.move_to(100, 100)
        
        # Test click
        await cursor.click(100, 100)
        
        # Test type
        await cursor.type(100, 100, "Test")
        
        await browser.close()

if __name__ == "__main__":
    # Run the tests
    test_read_main()
    test_run_test_endpoint()
    
    # Run async tests
    asyncio.run(test_virtual_cursor())
    
    print("All tests passed successfully!")
