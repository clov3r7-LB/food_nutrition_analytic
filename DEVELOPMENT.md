# Development Guide

This guide helps you extend and customize the Food Nutrition Analytics tool.

## Architecture Overview

```
┌─────────────────────────────────────────────┐
│           Streamlit Web UI (ui.py)          │
└────────────────┬────────────────────────────┘
                 │
┌────────────────▼────────────────────────────┐
│      Database Manager (database.py)         │
│  - Query operations                         │
│  - Data filtering & sorting                 │
│  - Bulk imports                             │
└────────────────┬────────────────────────────┘
                 │
┌────────────────▼────────────────────────────┐
│      SQLAlchemy ORM (models.py)             │
│  - FoodProduct model                        │
│  - Nutrition fields                         │
│  - Timestamps                               │
└────────────────┬────────────────────────────┘
                 │
┌────────────────▼────────────────────────────┐
│        SQLite Database                      │
│     (food_nutrition.db)                     │
└─────────────────────────────────────────────┘
```

## Adding Custom Scrapers

### Example: Scraping a Specific Website

Create a new scraper in `src/scraper.py`:

```python
class WholesaleCompanyScraper(FoodScraper):
    """Scraper for YourWholesaleCompany.com"""
    
    BASE_URL = "https://wholesalecompany.com"
    
    def scrape_products(self, url: str) -> List[Dict]:
        """Scrape all products from category page."""
        soup = self.fetch_page(url)
        if not soup:
            return []
        
        products = []
        
        # Find all product containers
        product_items = soup.find_all('div', class_='product-card')
        
        for item in product_items:
            try:
                # Extract data
                name = item.find('h3', class_='product-title').text.strip()
                price = float(
                    item.find('span', class_='price').text
                    .replace('$', '').strip()
                )
                
                # Get nutrition (might be in a popup or separate page)
                nutrition = self._get_nutrition_info(item)
                
                product_data = {
                    'name': name,
                    'price': price,
                    'category': 'Produce',  # Or extract from page
                    'url': item.find('a')['href'],
                    'source': 'wholesale_company',
                    **nutrition  # Merge nutrition dict
                }
                
                products.append(product_data)
            
            except Exception as e:
                logger.error(f"Error parsing product: {e}")
                continue
        
        return products
    
    def _get_nutrition_info(self, element) -> Dict:
        """Extract nutrition information from element."""
        nutrition = {}
        
        nutrition_link = element.find('a', class_='nutrition-facts')
        if nutrition_link:
            nutrition_url = nutrition_link['href']
            nutrition_soup = self.fetch_page(nutrition_url)
            
            if nutrition_soup:
                nutrition['calories'] = self._extract_value(
                    nutrition_soup, 'Calories'
                )
                nutrition['protein'] = self._extract_value(
                    nutrition_soup, 'Protein'
                )
                # ... extract other values
        
        return nutrition
    
    def _extract_value(self, soup, label: str) -> Optional[float]:
        """Helper to extract nutrition value."""
        elem = soup.find(string=label)
        if elem and elem.parent:
            value_str = elem.parent.text.replace(label, '').strip()
            try:
                return float(value_str.split()[0])
            except (ValueError, IndexError):
                return None
        return None
```

### Using Your Scraper

In `main.py`:

```python
def scrape_command(url: str):
    """Scrape products from URL."""
    logger.info(f"Scraping {url}...")
    
    scraper = WholesaleCompanyScraper()
    products_data = scraper.scrape_products(url)
    
    if products_data:
        count = db_manager.add_products_bulk(products_data)
        logger.info(f"✅ Scraped {count} products!")
    else:
        logger.error("❌ No products scraped.")
```

## Extending the Database Model

Add new fields to `src/models.py`:

```python
from sqlalchemy import Column, String, Boolean

class FoodProduct(Base):
    # ... existing fields ...
    
    # New fields
    is_organic = Column(Boolean, default=False)
    is_gluten_free = Column(Boolean, default=False)
    is_vegan = Column(Boolean, default=False)
    storage_temperature = Column(String(50), nullable=True)  # -18°C, 2-8°C, etc.
    shelf_life_days = Column(Integer, nullable=True)
    
    def to_dict(self):
        data = super().to_dict()
        data.update({
            'is_organic': self.is_organic,
            'is_gluten_free': self.is_gluten_free,
            'is_vegan': self.is_vegan,
        })
        return data
```

Then update your CSV import columns and scraper to populate these fields.

## Creating API Endpoints

Add Flask/FastAPI integration for programmatic access:

```python
# api.py
from fastapi import FastAPI
from src.database import db_manager

app = FastAPI(title="Food Nutrition API")

@app.get("/products")
def list_products(skip: int = 0, limit: int = 100):
    """Get paginated list of products."""
    session = db_manager.get_session()
    try:
        products = db_manager.get_all_products(session)[skip:skip+limit]
        return [p.to_dict() for p in products]
    finally:
        session.close()

@app.get("/products/search")
def search(q: str):
    """Search products by name."""
    session = db_manager.get_session()
    try:
        products = db_manager.search_products(session, q)
        return [p.to_dict() for p in products]
    finally:
        session.close()

@app.get("/products/filter")
def filter_products(
    protein_min: float = 0,
    protein_max: float = 100,
    calories_min: float = 0,
    calories_max: float = 5000
):
    """Filter by nutrition."""
    session = db_manager.get_session()
    try:
        products = db_manager.filter_by_nutrition(
            session,
            protein__gte=protein_min,
            protein__lte=protein_max,
            calories__gte=calories_min,
            calories__lte=calories_max,
        )
        return [p.to_dict() for p in products]
    finally:
        session.close()

# Run with: uvicorn api:app --reload
```

## Advanced Filtering

Extend `database.py` with more sophisticated filters:

```python
def advanced_filter(self, session: Session, **filters) -> List[FoodProduct]:
    """Advanced filtering with range support."""
    query = session.query(FoodProduct)
    
    # Example: protein__range=[20, 40]
    for key, value in filters.items():
        if '__range' in key:
            column_name = key.replace('__range', '')
            column = getattr(FoodProduct, column_name)
            query = query.filter(column.between(value[0], value[1]))
        
        # ... handle other operators
    
    return query.all()
```

## Data Export

Add export functionality:

```python
def export_dataframe(self) -> pd.DataFrame:
    """Export all products as pandas DataFrame."""
    session = self.get_session()
    try:
        products = self.get_all_products(session)
        return pd.DataFrame([p.to_dict() for p in products])
    finally:
        session.close()

def export_csv(self, filepath: str):
    """Export to CSV file."""
    df = self.export_dataframe()
    df.to_csv(filepath, index=False)
    logger.info(f"Exported to {filepath}")

def export_excel(self, filepath: str):
    """Export to Excel file."""
    df = self.export_dataframe()
    df.to_excel(filepath, index=False)
    logger.info(f"Exported to {filepath}")
```

## Testing

Add unit tests in `tests/test_database.py`:

```python
import pytest
from src.database import DatabaseManager
from src.models import FoodProduct

@pytest.fixture
def db():
    manager = DatabaseManager("sqlite:///:memory:")
    manager.init_db()
    return manager

def test_add_product(db):
    session = db.get_session()
    product_data = {
        'name': 'Test Product',
        'calories': 100,
        'protein': 10,
    }
    product = db.add_product(session, product_data)
    assert product is not None
    assert product.name == 'Test Product'

def test_search_products(db):
    session = db.get_session()
    db.add_product(session, {'name': 'Chicken Breast', 'calories': 165})
    db.add_product(session, {'name': 'Beef Steak', 'calories': 250})
    
    results = db.search_products(session, 'chicken')
    assert len(results) == 1
    assert results[0].name == 'Chicken Breast'

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
```

Run with: `pytest tests/`

## Performance Optimization

### Add Database Indexing

In `models.py`:

```python
class FoodProduct(Base):
    # ... fields ...
    
    __table_args__ = (
        Index('idx_name', 'name'),
        Index('idx_category', 'category'),
        Index('idx_protein', 'protein'),
        Index('idx_calories', 'calories'),
    )
```

### Pagination for Large Datasets

```python
def get_products_paginated(
    self,
    session: Session,
    page: int = 1,
    page_size: int = 50
) -> tuple[List[FoodProduct], int]:
    """Get paginated products with total count."""
    query = session.query(FoodProduct)
    total = query.count()
    
    products = query.offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    return products, total
```

## Configuration Management

Use environment variables:

```python
# .env
DATABASE_URL=sqlite:///food_nutrition.db
SCRAPER_TIMEOUT=15
DEBUG=False

# config.py
from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///food_nutrition.db')
SCRAPER_TIMEOUT = int(os.getenv('SCRAPER_TIMEOUT', '10'))
DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
```

## Best Practices

1. **Error Handling**: Always wrap scraping in try-except
2. **Logging**: Use logging module for debugging
3. **Rate Limiting**: Add delays between requests to respect servers
4. **Testing**: Write tests for critical functions
5. **Documentation**: Keep docstrings up to date
6. **Performance**: Use indexes for frequently queried columns
7. **Data Validation**: Validate data before inserting

## Deployment

### Docker Support

Create `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "main.py", "ui"]
```

Build and run:
```bash
docker build -t food-nutrition .
docker run -p 8501:8501 food-nutrition
```

---

Happy developing! 🚀
