"""Database management for Food Nutrition Analytics."""

from sqlalchemy import create_engine, func
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import IntegrityError
from src.config import DATABASE_URL, DATABASE_PATH
from src.models import Base, FoodProduct
from typing import List, Optional, Dict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages database operations."""
    
    def __init__(self, database_url: str = DATABASE_URL):
        """Initialize database manager."""
        self.database_url = database_url
        self.engine = create_engine(database_url, echo=False)
        self.SessionLocal = sessionmaker(bind=self.engine)
    
    def init_db(self):
        """Create all database tables."""
        Base.metadata.create_all(self.engine)
        logger.info(f"Database initialized at {DATABASE_PATH}")
    
    def get_session(self) -> Session:
        """Get a database session."""
        return self.SessionLocal()
    
    def add_product(self, session: Session, product_data: Dict) -> Optional[FoodProduct]:
        """Add a new food product to the database."""
        try:
            product = FoodProduct(**product_data)
            session.add(product)
            session.commit()
            logger.info(f"Added product: {product.name}")
            return product
        except IntegrityError:
            session.rollback()
            logger.warning(f"Product already exists: {product_data.get('name')}")
            return None
        except Exception as e:
            session.rollback()
            logger.error(f"Error adding product: {e}")
            return None
    
    def add_products_bulk(self, products_data: List[Dict]) -> int:
        """Add multiple products in bulk."""
        session = self.get_session()
        added_count = 0
        
        try:
            for product_data in products_data:
                if self.add_product(session, product_data):
                    added_count += 1
            logger.info(f"Added {added_count} products total")
            return added_count
        finally:
            session.close()
    
    def get_all_products(self, session: Session) -> List[FoodProduct]:
        """Get all products from database."""
        return session.query(FoodProduct).all()
    
    def get_product_by_name(self, session: Session, name: str) -> Optional[FoodProduct]:
        """Get a product by name."""
        return session.query(FoodProduct).filter(FoodProduct.name == name).first()
    
    def get_products_by_category(self, session: Session, category: str) -> List[FoodProduct]:
        """Get all products in a category."""
        return session.query(FoodProduct).filter(FoodProduct.category == category).all()
    
    def filter_by_nutrition(self, session: Session, **filters) -> List[FoodProduct]:
        """
        Filter products by nutrition values.
        
        Example:
            filter_by_nutrition(session, protein__gte=20, calories__lte=300)
        """
        query = session.query(FoodProduct)
        
        for key, value in filters.items():
            if '__' in key:
                column_name, operator = key.rsplit('__', 1)
                column = getattr(FoodProduct, column_name, None)
                
                if column is not None:
                    if operator == 'gte':
                        query = query.filter(column >= value)
                    elif operator == 'lte':
                        query = query.filter(column <= value)
                    elif operator == 'gt':
                        query = query.filter(column > value)
                    elif operator == 'lt':
                        query = query.filter(column < value)
                    elif operator == 'eq':
                        query = query.filter(column == value)
        
        return query.all()
    
    def search_products(self, session: Session, search_term: str) -> List[FoodProduct]:
        """Search products by name or description."""
        search_pattern = f"%{search_term}%"
        return session.query(FoodProduct).filter(
            (FoodProduct.name.ilike(search_pattern)) |
            (FoodProduct.description.ilike(search_pattern))
        ).all()
    
    def get_nutrition_stats(self, session: Session) -> Dict:
        """Get nutrition statistics for all products."""
        query = session.query(FoodProduct).filter(FoodProduct.calories.isnot(None))
        
        if query.count() == 0:
            return {}
        
        return {
            'avg_calories': session.query(func.avg(FoodProduct.calories)).scalar(),
            'avg_protein': session.query(func.avg(FoodProduct.protein)).scalar(),
            'avg_carbs': session.query(func.avg(FoodProduct.carbohydrates)).scalar(),
            'avg_fat': session.query(func.avg(FoodProduct.fat)).scalar(),
            'total_products': query.count(),
            'categories': session.query(func.count(FoodProduct.id), FoodProduct.category)
                                   .filter(FoodProduct.category.isnot(None))
                                   .group_by(FoodProduct.category)
                                   .all(),
        }
    
    def delete_product(self, session: Session, product_id: int) -> bool:
        """Delete a product by ID."""
        try:
            product = session.query(FoodProduct).filter(FoodProduct.id == product_id).first()
            if product:
                session.delete(product)
                session.commit()
                logger.info(f"Deleted product ID: {product_id}")
                return True
            return False
        except Exception as e:
            session.rollback()
            logger.error(f"Error deleting product: {e}")
            return False
    
    def close(self):
        """Close database engine."""
        self.engine.dispose()


# Global database manager instance
db_manager = DatabaseManager()
