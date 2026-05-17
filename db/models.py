from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, JSON, Numeric
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class RawProduct(Base):
    __tablename__ = 'raw_products'

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(String(255), nullable=True)
    shop_name = Column(String(255), nullable=False)
    platform = Column(String(50), nullable=True) # shopify or woocommerce
    title = Column(String(511), nullable=False)
    price = Column(Numeric(10, 2), nullable=True)
    currency = Column(String(10), nullable=True)
    rating = Column(Float, nullable=True)
    reviews_count = Column(Integer, default=0)
    description = Column(Text, nullable=True)
    availability = Column(String(50), nullable=True)
    image_url = Column(Text, nullable=True)
    product_url = Column(Text, unique=True, nullable=False)
    raw_json = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<RawProduct(title={self.title}, shop={self.shop_name})>"
    
    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}
