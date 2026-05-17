import asyncio
import sys
from db.connection import init_db
from services.scraping_service import ScrapingService
from utils.logger import logger

async def main():
    # Industrial-grade test URLs (7 Shopify + 7 WooCommerce)
    shop_urls = [
        # Shopify Stores
        "https://www.gymshark.com",
        "https://www.allbirds.com",
        "https://kyliecosmetics.com",
        "https://shop.redbull.com",
        "https://shop.tesla.com",
        "https://bulletproof.com",
        "https://www.deathwishcoffee.com",
        "https://www.brooklinen.com",
        "https://www.mvmt.com",
        "https://shop.nature.org",
        
        # WooCommerce Stores
        "https://www.rootscience.com",
        "https://www.jhornig.com",
        "https://porterandyork.com",
        "https://aeropress.com",
        "https://saltandstraw.com",
        "https://www.bluebottlecoffee.com",
        "https://www.custom-q-mule.com",
        "https://www.themodernshop.com",
        "https://www.kawaiicomplex.com",
        "https://www.spectre-performance.com"
    ]
    
    if len(sys.argv) > 1:
        shop_urls = sys.argv[1:]

    logger.info("Initializing system...")
    
    # Initialize Database
    try:
        await init_db()
    except Exception as e:
        logger.critical(f"Database initialization failed. Exiting. Error: {e}")
        return

    # Start Scraping
    service = ScrapingService(shop_urls)
    await service.run()
    
    logger.info("Scraping process completed.")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Interrupted by user.")
    except Exception as e:
        logger.critical(f"Unexpected error in main: {e}")
