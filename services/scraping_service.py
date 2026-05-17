import asyncio
from typing import List
from scraper.shopify_scraper import ShopifyScraper
from scraper.woocommerce_scraper import WooCommerceScraper
from core.platform_detector import PlatformDetector
from db.repository import ProductRepository
from db.connection import async_session
from utils.validators import ProductData
from utils.logger import logger
from playwright.async_api import async_playwright

class ScrapingService:
    def __init__(self, shop_urls: List[str], max_concurrency: int = 5):
        self.shop_urls = shop_urls
        self.semaphore = asyncio.Semaphore(max_concurrency)

    async def run(self):
        """
        Main runner for the scraping orchestration.
        """
        for shop_url in self.shop_urls:
            await self.process_shop(shop_url)

    async def process_shop(self, shop_url: str):
        logger.info(f"Starting process for shop: {shop_url}")
        try:
            platform = await self._detect_platform(shop_url)
            if not platform:
                logger.warning(f"Could not detect platform for {shop_url}. Testing fallback as WooCommerce.")
                platform = "woocommerce" # Safe fallback for many WP sites
            
            logger.info(f"Using platform: {platform}")
            
            ScraperClass = ShopifyScraper if platform == "shopify" else WooCommerceScraper

            async with ScraperClass(shop_url) as scraper:
                product_urls = await scraper.discover_products()
                logger.info(f"Discovered {len(product_urls)} products for {shop_url}.")
                
                # Use concurrency for product extraction
                tasks = []
                for url in product_urls[:100]: # Increased to 100 for large dataset
                    tasks.append(self.process_product(scraper, url, platform))
                
                await asyncio.gather(*tasks)

        except Exception as e:
            logger.error(f"Failed to process shop {shop_url}: {e}")

    async def process_product(self, scraper, url: str, platform: str):
        async with self.semaphore:
            try:
                raw_data = await scraper.extract_product_data(url)
                raw_data['platform'] = platform # Mark the platform
                product_data = ProductData(**raw_data)
                
                async with async_session() as session:
                    repo = ProductRepository(session)
                    await repo.upsert_product(product_data)
                    logger.info(f"Successfully stored: {product_data.title} ({url})")
            except Exception as e:
                logger.error(f"Failed to process product {url}: {e}")

    async def _detect_platform(self, shop_url: str) -> str:
        async with async_playwright() as p:
            browser = await p.chromium.launch(
                headless=True,
                args=["--disable-blink-features=AutomationControlled"]
            )
            page = await browser.new_page()
            try:
                # Fast timeout for detection
                await page.goto(shop_url, wait_until="domcontentloaded", timeout=20000)
                html = await page.content()
                return PlatformDetector.detect(html)
            except Exception as e:
                logger.debug(f"Detection failed for {shop_url}: {e}")
                return None
            finally:
                await browser.close()
