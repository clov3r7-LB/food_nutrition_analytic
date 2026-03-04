"""Web scraping module for gathering food nutrition data."""

import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
import logging
import time
from src.config import SCRAPER_TIMEOUT, SCRAPER_RETRIES, USER_AGENT

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FoodScraper:
    """Base scraper class for food wholesale websites."""
    
    def __init__(self):
        """Initialize scraper."""
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': USER_AGENT})
        self.timeout = SCRAPER_TIMEOUT
        self.retries = SCRAPER_RETRIES
    
    def fetch_page(self, url: str) -> Optional[BeautifulSoup]:
        """Fetch a web page with retry logic."""
        for attempt in range(self.retries):
            try:
                response = self.session.get(url, timeout=self.timeout)
                response.raise_for_status()
                return BeautifulSoup(response.content, 'html.parser')
            except requests.RequestException as e:
                logger.warning(f"Attempt {attempt + 1}/{self.retries} failed for {url}: {e}")
                if attempt < self.retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
        
        logger.error(f"Failed to fetch {url} after {self.retries} attempts")
        return None
    
    def scrape_products(self, url: str) -> List[Dict]:
        """
        Scrape products from a given URL.
        This is a template method that should be overridden by subclasses.
        """
        raise NotImplementedError("Subclasses must implement scrape_products()")


class ExampleFoodScraper(FoodScraper):
    """
    Example scraper for a food wholesale site.
    Customize this based on your target website's structure.
    """
    
    def scrape_products(self, url: str) -> List[Dict]:
        """
        Scrape products from the example site.
        Note: Adjust selectors based on actual website structure.
        """
        soup = self.fetch_page(url)
        if not soup:
            return []
        
        products = []
        
        # Example: Adjust selectors to match your target website
        product_elements = soup.find_all('div', class_='product-item')
        
        for element in product_elements:
            try:
                # Extract product information
                name = element.find('h2', class_='product-name')
                price = element.find('span', class_='product-price')
                description = element.find('p', class_='product-desc')
                
                # Extract nutrition info (example - adjust based on actual site)
                nutrition_section = element.find('div', class_='nutrition-info')
                
                product_data = {
                    'name': name.text.strip() if name else 'Unknown',
                    'price': float(price.text.replace('$', '')) if price else None,
                    'description': description.text.strip() if description else None,
                    'source': 'example_site',
                    'url': url,
                }
                
                # Extract nutrition values if available
                if nutrition_section:
                    product_data.update(self._extract_nutrition(nutrition_section))
                
                products.append(product_data)
            
            except Exception as e:
                logger.error(f"Error parsing product element: {e}")
                continue
        
        logger.info(f"Scraped {len(products)} products from {url}")
        return products
    
    def _extract_nutrition(self, nutrition_element) -> Dict:
        """Extract nutrition information from HTML element."""
        nutrition_data = {}
        
        try:
            # Example selectors - adjust based on actual site structure
            nutrition_labels = {
                'calories': 'Calories',
                'protein': 'Protein',
                'carbohydrates': 'Carbs',
                'fat': 'Fat',
                'fiber': 'Fiber',
                'sugar': 'Sugar',
                'sodium': 'Sodium',
            }
            
            for key, label in nutrition_labels.items():
                element = nutrition_element.find('span', string=label)
                if element and element.parent:
                    value_text = element.parent.text.replace(label, '').strip()
                    value_text = ''.join(c for c in value_text if c.isdigit() or c == '.')
                    if value_text:
                        nutrition_data[key] = float(value_text)
        
        except Exception as e:
            logger.debug(f"Error extracting nutrition data: {e}")
        
        return nutrition_data


class CustomCSVImporter:
    """Import food data from CSV files."""
    
    @staticmethod
    def import_csv(filepath: str) -> List[Dict]:
        """
        Import food products from a CSV file.
        
        Expected columns:
        name, category, brand, calories, protein, carbohydrates, fat, 
        fiber, sugar, sodium, description, price
        """
        import csv
        
        products = []
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    # Convert numeric columns
                    product_data = {
                        'name': row.get('name', '').strip(),
                        'category': row.get('category', '').strip() or None,
                        'brand': row.get('brand', '').strip() or None,
                        'description': row.get('description', '').strip() or None,
                        'price': float(row['price']) if row.get('price') else None,
                        'source': 'csv_import',
                    }
                    
                    # Nutrition columns
                    for nutrition in ['calories', 'protein', 'carbohydrates', 'fat', 'fiber', 'sugar', 'sodium']:
                        if row.get(nutrition):
                            try:
                                product_data[nutrition] = float(row[nutrition])
                            except ValueError:
                                product_data[nutrition] = None
                    
                    products.append(product_data)
            
            logger.info(f"Imported {len(products)} products from {filepath}")
            return products
        
        except Exception as e:
            logger.error(f"Error importing CSV: {e}")
            return []
