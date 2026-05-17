from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from playwright.async_api import async_playwright, Page, BrowserContext
from utils.logger import logger
from utils.retry import browser_retry

class BaseCrawler(ABC):
    def __init__(self, shop_url: str):
        self.shop_url = shop_url
        self.browser = None
        self.context = None

    async def __aenter__(self):
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(
            headless=True,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
                "--disable-setuid-sandbox"
            ]
        )
        self.context = await self.browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            viewport={'width': 1920, 'height': 1080}
        )
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()

    @browser_retry
    async def get_page_content(self, url: str) -> str:
        page = await self.context.new_page()
        try:
            # More stable than networkidle for heavy JS sites
            response = await page.goto(url, wait_until="domcontentloaded", timeout=45000)
            
            if not response:
                raise ConnectionError(f"No response received from {url}")
            
            # Additional small wait if needed for dynamic content
            await page.wait_for_timeout(2000)
            
            # Handle possible anti-bot challenge (simple check)
            content = await page.content()
            if "cf-challenge" in content or "Ray ID:" in content:
                logger.warning(f"Cloudflare detected on {url}")
                
            return content
        finally:
            await page.close()

    @abstractmethod
    async def discover_products(self) -> List[str]:
        """Returns a list of product URLs."""
        pass

    @abstractmethod
    async def extract_product_data(self, url: str) -> Dict[str, Any]:
        """Extracts data from a product page."""
        pass
