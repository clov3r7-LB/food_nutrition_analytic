"""Configuration settings for the Food Nutrition Analytics tool."""

import os
from pathlib import Path

# Project root directory
PROJECT_ROOT = Path(__file__).parent.parent

# Database settings
DATABASE_URL = "sqlite:///food_nutrition.db"
DATABASE_PATH = PROJECT_ROOT / "food_nutrition.db"

# Data directories
DATA_DIR = PROJECT_ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)

# Scraping settings
SCRAPER_TIMEOUT = 10  # seconds
SCRAPER_RETRIES = 3
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

# UI settings
STREAMLIT_PAGE_CONFIG = {
    "page_title": "Food Nutrition Analytics",
    "page_icon": "🥗",
    "layout": "wide",
    "initial_sidebar_state": "expanded"
}

# Nutrition columns of interest
NUTRITION_COLUMNS = [
    "protein",
    "carbohydrates",
    "fat",
    "fiber",
    "calories",
    "sugar",
    "sodium"
]

# Migros scraper settings
MIGROS_CONFIG = {
    "base_url": "https://www.migros.ch/de",
    "categories_url": "https://www.migros.ch/de/category/home",
    "product_categories": [
        "https://www.migros.ch/de/category/fruchte-gemuse",  # Fruits & Vegetables
        "https://www.migros.ch/de/category/fleisch-fisch",  # Meat & Fish
        "https://www.migros.ch/de/category/milchprodukte-eier-frische-ferti",  # Dairy
        "https://www.migros.ch/de/category/brot-backwaren-fruhstuck",  # Bread
        "https://www.migros.ch/de/category/pasta-wurzmittel-konserven",  # Pasta & more
        "https://www.migros.ch/de/category/snacks-sussigkeiten",  # Snacks
    ],
    "max_products_per_category": 50,
    "request_delay": 0.5,  # Seconds between requests
}
