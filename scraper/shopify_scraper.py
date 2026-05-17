import xml.etree.ElementTree as ET
from typing import List, Dict, Any
from scraper.crawler import BaseCrawler
from core.parser_jsonld import JSONLDParser
from utils.logger import logger
from utils.retry import no_retry

class ShopifyScraper(BaseCrawler):
    async def discover_products(self) -> List[str]:
        """
        Discovers Shopify products via sitemap or /products.json (fallback)
        """
        urls = await self._discover_via_sitemap()
        if not urls:
            logger.info(f"Sitemap empty for {self.shop_url}, trying /products.json fallback")
            urls = await self._discover_via_json_api()
        return urls

    async def _discover_via_sitemap(self) -> List[str]:
        sitemap_url = f"{self.shop_url.rstrip('/')}/sitemap_products_1.xml"
        try:
            content = await self.get_page_content(sitemap_url)
            if "urlset" not in content:
                return []
            root = ET.fromstring(content)
            # Support both namespaced and non-namespaced XML
            ns = {'ns': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
            urls = [loc.text for loc in root.findall('.//ns:loc', ns)] or \
                   [loc.text for loc in root.findall('.//loc')]
            return urls
        except Exception as e:
            logger.debug(f"Sitemap discovery failed for {self.shop_url}: {e}")
            return []

    async def _discover_via_json_api(self) -> List[str]:
        json_url = f"{self.shop_url.rstrip('/')}/products.json?limit=250"
        try:
            # We use get_page_content to leverage the browser context/headers
            content = await self.get_page_content(json_url)
            import json
            # Strip HTML tags if any (sometimes browsers wrap JSON in tags)
            if "<body" in content:
                from bs4 import BeautifulSoup
                content = BeautifulSoup(content, 'lxml').get_text()
            
            data = json.loads(content)
            base_url = self.shop_url.rstrip('/')
            return [f"{base_url}/products/{p['handle']}" for p in data.get('products', [])]
        except Exception as e:
            logger.error(f"JSON API discovery failed for {self.shop_url}: {e}")
            return []

    @no_retry
    async def extract_product_data(self, url: str) -> Dict[str, Any]:
        """
        Extracts Shopify data using JSON-LD primarily.
        """
        html = await self.get_page_content(url)
        json_ld_list = JSONLDParser.extract_json_ld(html)
        product_schema = JSONLDParser.find_product_schema(json_ld_list)
        
        if product_schema:
            data = JSONLDParser.parse_product_schema(product_schema)
            data['shop_name'] = self.shop_url
            data['product_url'] = url
            return data
        
        # Simple CSS fallback for title if JSON-LD fails
        # In a real system, we'd add more robust CSS selectors here
        return {
            "shop_name": self.shop_url,
            "title": "Fallback Shopify Title", # Placeholder logic
            "product_url": url,
            "raw_json": {"error": "JSON-LD not found"}
        }
