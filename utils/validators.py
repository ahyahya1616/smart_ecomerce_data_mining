from pydantic import BaseModel, HttpUrl, Field
from typing import Optional, Dict, Any

class ProductData(BaseModel):
    shop_name: str
    platform: Optional[str] = None
    product_id: Optional[str] = None
    title: str
    price: Optional[float] = None
    currency: Optional[str] = "USD"
    rating: Optional[float] = None
    reviews_count: Optional[int] = 0
    description: Optional[str] = ""
    availability: Optional[str] = "unknown"
    image_url: Optional[str] = None
    product_url: HttpUrl
    raw_json: Optional[Dict[str, Any]] = None

    class Config:
        coerce_numbers_to_str = True
