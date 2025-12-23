"""Screenshot service for capturing website screenshots using Playwright."""
import os
import asyncio
from typing import Optional, List
from pathlib import Path
from playwright.async_api import async_playwright, Browser, Page


class ScreenshotService:
    """Service for taking website screenshots using Playwright."""
    
    def __init__(self, screenshot_dir: str = "screenshots"):
        """
        Initialize screenshot service.
        
        Args:
            screenshot_dir: Directory to save screenshots
        """
        self.screenshot_dir = Path(screenshot_dir)
        self.screenshot_dir.mkdir(exist_ok=True)
        self.browser: Optional[Browser] = None
        self.playwright = None
    
    async def __aenter__(self):
        """Async context manager entry."""
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(headless=True)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
    
    async def take_screenshot(
        self, 
        url: str, 
        viewport_width: int = 1920, 
        viewport_height: int = 1080,
        wait_time: int = 3000
    ) -> Optional[str]:
        """
        Take a full-page screenshot of a website.
        
        Args:
            url: The URL to screenshot
            viewport_width: Viewport width in pixels
            viewport_height: Viewport height in pixels
            wait_time: Time to wait for page load (ms)
            
        Returns:
            Path to the saved screenshot file, or None if failed
        """
        if not self.browser:
            self.playwright = await async_playwright().start()
            self.browser = await self.playwright.chromium.launch(headless=True)
        
        try:
            page = await self.browser.new_page(
                viewport={'width': viewport_width, 'height': viewport_height}
            )
            
            # Navigate to URL
            await page.goto(url, wait_until='networkidle', timeout=30000)
            
            # Wait for additional time for JavaScript to execute
            await page.wait_for_timeout(wait_time)
            
            # Generate filename from URL
            from urllib.parse import urlparse
            parsed = urlparse(url)
            domain = parsed.netloc.replace('.', '_').replace(':', '_')
            filename = f"{domain}_screenshot.png"
            filepath = self.screenshot_dir / filename
            
            # Take full-page screenshot
            await page.screenshot(path=str(filepath), full_page=True)
            await page.close()
            
            return str(filepath)
            
        except Exception as e:
            print(f"Error taking screenshot: {str(e)}")
            return None
    
    async def take_multiple_screenshots(
        self, 
        url: str,
        viewports: Optional[List[dict]] = None
    ) -> dict:
        """
        Take screenshots at multiple viewport sizes.
        
        Args:
            url: The URL to screenshot
            viewports: List of viewport configs, defaults to desktop/tablet/mobile
            
        Returns:
            Dictionary with viewport names as keys and file paths as values
        """
        if viewports is None:
            viewports = [
                {'name': 'desktop', 'width': 1920, 'height': 1080},
                {'name': 'tablet', 'width': 768, 'height': 1024},
                {'name': 'mobile', 'width': 375, 'height': 667}
            ]
        
        screenshots = {}
        for viewport in viewports:
            screenshot_path = await self.take_screenshot(
                url,
                viewport_width=viewport['width'],
                viewport_height=viewport['height']
            )
            if screenshot_path:
                screenshots[viewport['name']] = screenshot_path
        
        return screenshots

