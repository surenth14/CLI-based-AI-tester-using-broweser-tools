from fastapi import FastAPI, Request, HTTPException, Query, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import JSONResponse, HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from pathlib import Path
from typing import Dict, Any, Optional, List
import os
import uuid
import asyncio
from datetime import datetime
import json
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import test runner
from app.core.test_runner import TestRunner, TestAction

# Initialize FastAPI app
app = FastAPI(
    title="AI-Powered Web Testing Tool",
    description="Automated testing tool with AI-driven test case generation and virtual cursor visualization",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create necessary directories
Path("static").mkdir(exist_ok=True)
Path("templates").mkdir(exist_ok=True)
Path("test_results").mkdir(exist_ok=True)

# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Load environment variables
load_dotenv()

# In-memory storage for test results (in production, use a database)
test_results: Dict[str, Dict[str, Any]] = {}

# Global test runner instance (for demo purposes)
test_runner: Optional[TestRunner] = None

# Dependency to get test runner
async def get_test_runner() -> TestRunner:
    global test_runner
    if test_runner is None:
        test_runner = TestRunner(headless=False, slow_mo=100)
    return test_runner

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Serve the main application page"""
    try:
        return templates.TemplateResponse("index.html", {
            "request": request,
            "title": "AI-Powered Web Testing Tool",
            "description": "Automated testing tool with AI-driven test case generation and virtual cursor visualization"
            "title": "AI Web Testing Tool",
            "description": "Automated testing with AI-driven test case generation"
        })
    except Exception as e:
        return HTMLResponse(f"<h1>Error loading page</h1><p>{str(e)}", status_code=500)

@app.post("/api/tests/run")
async def run_test(
    request: Dict[str, Any],
    test_runner: TestRunner = Depends(get_test_runner)
):
    """
    Execute a test case from natural language description
    
    Request body should contain:
    - test_case: Natural language description of the test
    - options: Optional test execution options
    """
    try:
        test_case = request.get("test_case", "")
        if not test_case:
            raise HTTPException(status_code=400, detail="Test case description is required")
        
        # Generate a unique test ID
        test_id = str(uuid.uuid4())
        
        # Store initial test result
        test_results[test_id] = {
            "id": test_id,
            "test_case": test_case,
            "status": "running",
            "start_time": datetime.utcnow().isoformat(),
            "actions": []
        }
        
        # Run test in background
        asyncio.create_task(execute_test(test_id, test_case, test_runner))
        
        return {
            "test_id": test_id,
            "status": "started",
            "message": f"Test execution started with ID: {test_id}",
            "results_url": f"/api/tests/{test_id}"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/tests/{test_id}")
async def get_test_result(test_id: str):
    """Get the status and results of a test execution"""
    if test_id not in test_results:
        raise HTTPException(status_code=404, detail="Test not found")
    
    return test_results[test_id]

@app.get("/api/tests/{test_id}/screenshot/{filename}")
async def get_screenshot(test_id: str, filename: str):
    """Get a screenshot from a test execution"""
    screenshot_path = Path(f"test_results/{test_id}/{filename}")
    if not screenshot_path.exists():
        raise HTTPException(status_code=404, detail="Screenshot not found")
    
    return FileResponse(screenshot_path)

async def execute_test(test_id: str, test_case: str, test_runner: TestRunner):
    """Execute a test case and store the results"""
    try:
        # Run the test
        result = await test_runner.run_test(test_case)
        
        # Update test results
        test_results[test_id].update({
            "status": "completed",
            "end_time": datetime.utcnow().isoformat(),
            "result": result
        })
        
    except Exception as e:
        # Update with error information
        test_results[test_id].update({
            "status": "error",
            "end_time": datetime.utcnow().isoformat(),
            "error": str(e)
        })
        
    finally:
        # Ensure test runner is properly closed
        await test_runner.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        ssl_keyfile=None,
        ssl_certfile=None
    )
