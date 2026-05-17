from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession
from db.models import RawProduct
from utils.validators import ProductData
from utils.retry import db_retry
from utils.logger import logger

class ProductRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    @db_retry
    async def upsert_product(self, product_data: ProductData):
        """
        Inserts a product or updates it if product_url already exists.
        """
        data = product_data.model_dump()
        # HttpUrl to string conversion for DB
        data['product_url'] = str(data['product_url'])
        
        stmt = insert(RawProduct).values(**data)
        
        # ON CONFLICT (product_url) DO UPDATE ...
        update_dict = {
            c: getattr(stmt.excluded, c) 
            for c in data.keys() 
            if c not in ['product_url', 'created_at']
        }
        
        stmt = stmt.on_conflict_do_update(
            index_elements=['product_url'],
            set_=update_dict
        )
        
        try:
            await self.session.execute(stmt)
            await self.session.commit()
            return True
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Error during UPSERT for {product_data.product_url}: {e}")
            raise
