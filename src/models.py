"""Data models for Food Nutrition Analytics."""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class FoodProduct(Base):
    """Model representing a food product with nutritional information."""
    
    __tablename__ = "food_products"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False, unique=True, index=True)
    description = Column(Text, nullable=True)
    category = Column(String(100), nullable=True, index=True)
    brand = Column(String(100), nullable=True)
    price = Column(Float, nullable=True)
    currency = Column(String(10), nullable=True)
    url = Column(String(500), nullable=True)
    
    # Nutrition information (per 100g or per serving)
    calories = Column(Float, nullable=True)  # kcal
    protein = Column(Float, nullable=True)  # grams
    carbohydrates = Column(Float, nullable=True)  # grams
    fat = Column(Float, nullable=True)  # grams
    fiber = Column(Float, nullable=True)  # grams
    sugar = Column(Float, nullable=True)  # grams
    sodium = Column(Float, nullable=True)  # mg
    
    # Additional fields
    serving_size = Column(String(50), nullable=True)
    allergens = Column(Text, nullable=True)  # comma-separated
    source = Column(String(100), nullable=True)  # where it was scraped from
    is_verified = Column(Boolean, default=False)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<FoodProduct(name='{self.name}', calories={self.calories}, protein={self.protein})>"
    
    def to_dict(self):
        """Convert model to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'category': self.category,
            'brand': self.brand,
            'price': self.price,
            'calories': self.calories,
            'protein': self.protein,
            'carbohydrates': self.carbohydrates,
            'fat': self.fat,
            'fiber': self.fiber,
            'sugar': self.sugar,
            'sodium': self.sodium,
            'serving_size': self.serving_size,
            'url': self.url,
        }
