import re
from typing import Optional

class PlatformDetector:
    @staticmethod
    def detect(html: str) -> Optional[str]:
        """
        Detects if the platform is Shopify or WooCommerce.
        """
        # Shopify Detectors
        shopify_markers = [
            "/cdn.shopify.com/",
            "Shopify.theme",
            'name="shopify-digital-wallet"',
            'id="shopify-features"',
            'shopify-payment-button',
            "cdn.shopifycloud.com"
        ]
        if any(marker in html for marker in shopify_markers):
            return "shopify"
        
        # WooCommerce Detectors
        woo_markers = [
            "woocommerce",
            "/wp-content/plugins/woocommerce",
            "wc-setup-address",
            "woocommerce-no-js",
            "woocommerce-Config-js"
        ]
        if any(marker in html for marker in woo_markers) or "wp-content" in html:
            # Note: Many WC sites are just "Wordpress" with WC plugin
            return "woocommerce"
            
        return None
