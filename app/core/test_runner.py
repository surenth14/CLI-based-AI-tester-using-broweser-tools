from playwright.async_api import async_playwright, Page
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, HumanMessagePromptTemplate
from langchain_core.messages import SystemMessage
import os
from typing import Dict, List, Optional, Any
import asyncio
import json
import logging
from pathlib import Path
from datetime import datetime
from .virtual_cursor import VirtualCursor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TestAction:
    """Represents a single test action to be executed"""
    def __init__(self, action_type: str, **kwargs):
        self.type = action_type
        self.params = kwargs
        self.status: str = "pending"
        self.error: Optional[str] = None
        self.screenshot_path: Optional[str] = None
        self.start_time: Optional[float] = None
        self.end_time: Optional[float] = None
    
    @property
    def duration(self) -> Optional[float]:
        if self.start_time and self.end_time:
            return self.end_time - self.start_time
        return None

class TestRunner:
    """Main test runner that executes AI-driven test scenarios"""
    
    def __init__(self, headless: bool = False, slow_mo: int = 100):
        self.playwright = None
        self.browser = None
        self.page: Optional[Page] = None
        self.virtual_cursor: Optional[VirtualCursor] = None
        self.headless = headless
        self.slow_mo = slow_mo  # Add delay between actions (ms)
        self.llm = ChatOpenAI(temperature=0.7, model="gpt-4")
        self.test_actions: List[TestAction] = []
        self.results_dir = Path("test_results") / datetime.now().strftime("%Y%m%d_%H%M%S")
        self.results_dir.mkdir(parents=True, exist_ok=True)
        
    async def initialize(self):
        """Initialize Playwright, browser, and virtual cursor"""
        logger.info("Initializing test environment...")
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(
            headless=self.headless,
            slow_mo=self.slow_mo
        )
        self.page = await self.browser.new_page()
        
        # Initialize virtual cursor
        self.virtual_cursor = VirtualCursor(self.page)
        await self.virtual_cursor.initialize()
        logger.info("Test environment ready")
        
    async def close(self):
        """Cleanup resources"""
        logger.info("Cleaning up test environment...")
        try:
            if self.page:
                await self.page.close()
            if self.browser:
                await self.browser.close()
            if self.playwright:
                await self.playwright.stop()
        except Exception as e:
            logger.error(f"Error during cleanup: {str(e)}")
        logger.info("Cleanup complete")
    
    async def parse_test_case(self, test_case: str) -> List[Dict]:
        """Convert natural language test case to structured actions using AI"""
        system_prompt = """You are an AI test automation expert. Convert the given test case into a sequence of 
        executable actions. For each action, provide the necessary details like selectors, text to input, 
        or URLs to navigate to. Be specific about element selection strategies (preferring accessibility 
        attributes like data-testid, aria-label, or text content)."""
        
        human_prompt = """Convert this test case into a sequence of actions:
        {test_case}
        
        Return a JSON array of action objects. Each action should have:
        - type: The action type (navigate, click, type, hover, wait, assert)
        - selector: CSS or text selector to find the element
        - value: (optional) Text to type or value to assert
        - description: Human-readable description of the action
        
        Example:
        [
            {
                "type": "navigate",
                "url": "https://example.com",
                "description": "Navigate to example.com"
            },
            {
                "type": "click",
                "selector": "button[data-testid='login-button']",
                "description": "Click login button"
            },
            {
                "type": "type",
                "selector": "#username",
                "value": "testuser",
                "description": "Enter username"
            }
        ]"""
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessagePromptTemplate.from_template(human_prompt)
        ]
        
        try:
            response = await self.llm.agenerate([messages])
            actions = json.loads(response.generations[0][0].text)
            return [TestAction(**action) for action in actions]
        except Exception as e:
            logger.error(f"Error parsing test case: {str(e)}")
            raise
    
    async def execute_action(self, action: TestAction) -> None:
        """Execute a single test action with virtual cursor visualization"""
        action.start_time = asyncio.get_event_loop().time()
        logger.info(f"Executing {action.type}: {action.params.get('description', '')}")
        
        try:
            if action.type == "navigate":
                await self._navigate(action)
            elif action.type == "click":
                await self._click(action)
            elif action.type == "type":
                await self._type(action)
            elif action.type == "hover":
                await self._hover(action)
            elif action.type == "wait":
                await asyncio.sleep(action.params.get("duration", 1))
            elif action.type == "assert":
                await self._assert(action)
            else:
                raise ValueError(f"Unsupported action type: {action.type}")
                
            action.status = "success"
            
        except Exception as e:
            action.status = "failed"
            action.error = str(e)
            logger.error(f"Action failed: {str(e)}")
            raise
            
        finally:
            action.end_time = asyncio.get_event_loop().time()
            await self._capture_step_screenshot(action)
    
    async def _navigate(self, action: TestAction) -> None:
        """Navigate to a URL"""
        url = action.params.get("url")
        if not url:
            raise ValueError("URL is required for navigate action")
        await self.page.goto(url)
    
    async def _click(self, action: TestAction) -> None:
        """Click an element with virtual cursor visualization"""
        selector = action.params.get("selector")
        if not selector:
            raise ValueError("Selector is required for click action")
            
        element = await self.page.wait_for_selector(selector, state="visible")
        box = await element.bounding_box()
        if not box:
            raise ValueError(f"Element {selector} not visible")
            
        # Move cursor to element and click
        x = box["x"] + box["width"] / 2
        y = box["y"] + box["height"] / 2
        
        await self.virtual_cursor.move_to(x, y)
        await asyncio.sleep(0.2)  # Small delay for visibility
        await self.virtual_cursor.click(x, y)
        await self.page.click(selector)
    
    async def _type(self, action: TestAction) -> None:
        """Type text into an element with visualization"""
        selector = action.params.get("selector")
        text = action.params.get("value", "")
        
        if not selector:
            raise ValueError("Selector is required for type action")
            
        element = await self.page.wait_for_selector(selector, state="visible")
        box = await element.bounding_box()
        if not box:
            raise ValueError(f"Element {selector} not visible")
            
        # Move cursor to element
        x = box["x"] + box["width"] / 2
        y = box["y"] + box["height"] / 2
        await self.virtual_cursor.move_to(x, y)
        
        # Visualize typing
        await element.click()  # Focus the element
        await asyncio.sleep(0.1)
        
        # Type each character with a small delay
        for char in text:
            await self.page.keyboard.type(char)
            await asyncio.sleep(0.05)  # Typing speed
    
    async def _hover(self, action: TestAction) -> None:
        """Hover over an element"""
        selector = action.params.get("selector")
        if not selector:
            raise ValueError("Selector is required for hover action")
            
        element = await self.page.wait_for_selector(selector, state="visible")
        box = await element.bounding_box()
        if not box:
            raise ValueError(f"Element {selector} not visible")
            
        x = box["x"] + box["width"] / 2
        y = box["y"] + box["height"] / 2
        
        await self.virtual_cursor.move_to(x, y)
        await element.hover()
    
    async def _assert(self, action: TestAction) -> None:
        """Assert a condition"""
        condition = action.params.get("condition")
        expected = action.params.get("expected")
        
        if condition == "text":
            selector = action.params.get("selector")
            actual = await self.page.text_content(selector)
            if expected not in actual:
                raise AssertionError(f"Expected '{expected}' in element text, got: {actual}")
        # Add more assertion types as needed
    
    async def _capture_step_screenshot(self, action: TestAction) -> None:
        """Capture screenshot for the current step"""
        if not self.results_dir:
            return
            
        timestamp = datetime.now().strftime("%H%M%S")
        filename = f"{len(self.test_actions)}_{action.type}_{timestamp}.png"
        screenshot_path = self.results_dir / filename
        
        try:
            await self.page.screenshot(path=str(screenshot_path))
            action.screenshot_path = str(screenshot_path.relative_to("test_results"))
        except Exception as e:
            logger.error(f"Failed to capture screenshot: {str(e)}")
    
    async def generate_report(self) -> Dict:
        """Generate test execution report"""
        passed = sum(1 for a in self.test_actions if a.status == "success")
        failed = len(self.test_actions) - passed
        
        return {
            "summary": {
                "total": len(self.test_actions),
                "passed": passed,
                "failed": failed,
                "success_rate": passed / len(self.test_actions) if self.test_actions else 0,
                "duration": sum(a.duration or 0 for a in self.test_actions)
            },
            "actions": [
                {
                    "type": a.type,
                    "description": a.params.get("description", ""),
                    "status": a.status,
                    "duration": a.duration,
                    "error": a.error,
                    "screenshot": a.screenshot_path
                }
                for a in self.test_actions
            ]
        }
    
    async def run_test(self, test_case: str) -> Dict:
        """Main test execution flow"""
        logger.info(f"Starting test execution: {test_case}")
        
        try:
            # Initialize test environment
            await self.initialize()
            
            # Parse natural language into test actions
            self.test_actions = await self.parse_test_case(test_case)
            
            # Execute each action
            for action in self.test_actions:
                await self.execute_action(action)
                if action.status == "failed":
                    break  # Stop on first failure for now
            
            # Generate and return test report
            report = await self.generate_report()
            return {
                "test_case": test_case,
                "status": "completed",
                "report": report
            }
            
        except Exception as e:
            logger.error(f"Test execution failed: {str(e)}")
            return {
                "test_case": test_case,
                "status": "error",
                "error": str(e)
            }
            
        finally:
            # Ensure resources are cleaned up
            await self.close()
            logger.info("Test execution completed")
