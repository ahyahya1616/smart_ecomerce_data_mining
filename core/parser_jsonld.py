import json
from bs4 import BeautifulSoup
from typing import List, Dict, Any, Optional
from utils.logger import logger

class JSONLDParser:
    @staticmethod
    def extract_json_ld(html: str) -> List[Dict[str, Any]]:
        """
        Extracts all JSON-LD blocks from HTML.
        """
        soup = BeautifulSoup(html, 'lxml')
        json_ld_scripts = soup.find_all('script', type='application/ld+json')
        
        results = []
        for script in json_ld_scripts:
            try:
                data = json.loads(script.string)
                if isinstance(data, list):
                    results.extend(data)
                else:
                    results.append(data)
            except (json.JSONDecodeError, TypeError) as e:
                logger.warning(f"Failed to parse JSON-LD script: {e}")
                continue
        
        return results

    @staticmethod
    def find_product_schema(data_list: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """
        Finds the 'Product' type in a list of schemas.
        """
        for item in data_list:
            if item.get('@type') == 'Product' or 'Product' in str(item.get('@type', '')):
                return item
            
            # Sometimes nested in @graph
            if '@graph' in item:
                graph_result = JSONLDParser.find_product_schema(item['@graph'])
                if graph_result:
                    return graph_result
        return None

    @staticmethod
    def parse_product_schema(schema: Dict[str, Any]) -> Dict[str, Any]:
        """
        Maps Schema.org Product to our internal field structure.
        """
        offers = schema.get('offers', {})
        if isinstance(offers, list):
            offers = offers[0] if offers else {}

        return {
            "title": schema.get('name'),
            "description": schema.get('description'),
            "image_url": schema.get('image')[0] if isinstance(schema.get('image'), list) else schema.get('image'),
            "price": offers.get('price'),
            "currency": offers.get('priceCurrency'),
            "availability": offers.get('availability'),
            "rating": schema.get('aggregateRating', {}).get('ratingValue'),
            "reviews_count": schema.get('aggregateRating', {}).get('reviewCount'),
            "product_id": schema.get('sku') or schema.get('productID'),
            "raw_json": schema
        }
