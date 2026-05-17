import xml.etree.ElementTree as ET
from typing import List, Dict, Any
from scraper.crawler import BaseCrawler
from core.parser_jsonld import JSONLDParser
from utils.logger import logger
from utils.retry import no_retry

class WooCommerceScraper(BaseCrawler):
    async def discover_products(self) -> List[str]:
        """
        Discovers WooCommerce products via sitemap or shop page pagination.
        """
        urls = await self._discover_via_sitemap()
        if not urls:
            logger.info(f"Sitemap empty for {self.shop_url}, trying shop page discovery")
            urls = await self._discover_via_shop_pages()
        return urls

    async def _discover_via_sitemap(self) -> List[str]:
        sitemap_url = f"{self.shop_url.rstrip('/')}/product-sitemap.xml"
        try:
            content = await self.get_page_content(sitemap_url)
            if "urlset" not in content:
                # Try generic sitemap if product-specific one fails
                content = await self.get_page_content(f"{self.shop_url.rstrip('/')}/sitemap.xml")
                
            root = ET.fromstring(content)
            ns = {'ns': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
            urls = [loc.text for loc in root.findall('.//ns:loc', ns)] or \
                   [loc.text for loc in root.findall('.//loc')]
            # Filter only product-looking URLs if possible
            return [u for u in urls if "/product/" in u or "/p/" in u]
        except Exception as e:
            logger.debug(f"WooCommerce sitemap discovery failed for {self.shop_url}: {e}")
            return []

    async def _discover_via_shop_pages(self) -> List[str]:
        # Simple discovery on /shop/ page
        shop_url = f"{self.shop_url.rstrip('/')}/shop/"
        try:
            content = await self.get_page_content(shop_url)
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(content, 'lxml')
            # Look for common WC product link patterns
            links = soup.select('.woocommerce-LoopProduct-link, .product-type-simple a')
            return list(set(link.get('href') for link in links if link.get('href')))
        except Exception as e:
            logger.error(f"Shop page discovery failed for {self.shop_url}: {e}")
            return []

    @no_retry
    async def extract_product_data(self, url: str) -> Dict[str, Any]:
        """
        Extracts WooCommerce data using JSON-LD primarily.
        """
        html = await self.get_page_content(url)
        json_ld_list = JSONLDParser.extract_json_ld(html)
        product_schema = JSONLDParser.find_product_schema(json_ld_list)
        
        if product_schema:
            data = JSONLDParser.parse_product_schema(product_schema)
            data['shop_name'] = self.shop_url
            data['product_url'] = url
            return data
            
        return {
            "shop_name": self.shop_url,
            "title": "Fallback WooCommerce Title",
            "product_url": url,
            "raw_json": {"error": "JSON-LD not found"}
        }
