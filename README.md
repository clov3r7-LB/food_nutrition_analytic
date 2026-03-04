# Food Nutrition Analytics 🥗

A Python tool to scrape, store, and analyze food nutrition data from wholesale suppliers. Filter and sort food items by nutritional properties (protein, carbs, calories, etc.) with both CLI and web UI interfaces.

## Features

- 📊 **Web Scraping**: Collect nutrition data from food wholesale websites
- 💾 **Database Storage**: Store products and nutrition info in SQLite
- 🔍 **Search & Filter**: Find products by name or nutrition values
- 📈 **Analytics**: View statistics and nutrition breakdowns
- 🎨 **Web UI**: Simple, user-friendly Streamlit interface
- 📁 **CSV Import**: Import products from CSV files
- 📋 **CLI**: Command-line interface for automation

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup

1. **Create virtual environment** (recommended):
```bash
python -m venv venv
venv\Scripts\activate  # On Windows
source venv/bin/activate  # On macOS/Linux
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Initialize database**:
```bash
python main.py init
```

## Usage

### Web UI (Streamlit)

Launch the interactive web interface:
```bash
python main.py ui
```

Then open your browser to `http://localhost:8501`

**Features:**
- **Dashboard**: Overview with key metrics
- **Search & Filter**: Find products and filter by nutrition
- **Import Data**: Upload CSV files with product data
- **Statistics**: View nutrition statistics and trends
- **Settings**: Database management

### Command Line Interface

#### Initialize Database
```bash
python main.py init
```

#### Import CSV File
```bash
python main.py import-csv data.csv
```

CSV file should have columns:
`name, category, brand, calories, protein, carbohydrates, fat, fiber, sugar, sodium, description, price`

#### List All Products
```bash
python main.py list
```

#### Show Statistics
```bash
python main.py stats
```

#### Search Products
```bash
python main.py search "chicken breast"
```

## Project Structure

```
food_nutrition_analytic/
├── src/
│   ├── __init__.py
│   ├── config.py          # Configuration settings
│   ├── models.py          # SQLAlchemy ORM models
│   ├── database.py        # Database operations
│   ├── scraper.py         # Web scraping and CSV import
│   └── ui.py              # Streamlit web interface
├── data/                  # Data directory (for exports, etc.)
├── main.py                # CLI entry point
├── requirements.txt       # Python dependencies
└── food_nutrition.db      # SQLite database (created after init)
```

## Configuration

Edit `src/config.py` to customize:
- Database URL/location
- Scraper timeouts and retries
- Nutrition columns of interest
- Web UI settings

## Creating Custom Scrapers

To scrape a specific food wholesale website:

1. **Create a new scraper class** by extending `FoodScraper`:

```python
from src.scraper import FoodScraper

class YourFoodScraper(FoodScraper):
    def scrape_products(self, url: str) -> List[Dict]:
        """Implement your scraping logic here."""
        soup = self.fetch_page(url)
        if not soup:
            return []
        
        products = []
        # Parse website and extract product data
        # Return list of product dictionaries
        return products
```

2. **Update main.py** to use your scraper:

```python
scraper = YourFoodScraper()
products_data = scraper.scrape_products("https://example.com")
db_manager.add_products_bulk(products_data)
```

## CSV Import Format

Create a CSV file with the following structure:

| name | category | brand | calories | protein | carbohydrates | fat | fiber | sugar | sodium | description | price |
|------|----------|-------|----------|---------|---------------|-----|-------|-------|--------|-------------|-------|
| Chicken Breast | Meat | Brand A | 165 | 31 | 0 | 3.6 | 0 | 0 | 74 | Raw chicken breast | 12.99 |
| Brown Rice | Grains | Brand B | 112 | 3 | 24 | 0.9 | 2 | 0 | 5 | Long grain brown rice | 8.99 |

## Nutrition Values

The tool tracks the following nutrition information (per 100g or per serving):
- **Calories** (kcal)
- **Protein** (g)
- **Carbohydrates** (g)
- **Fat** (g)
- **Fiber** (g)
- **Sugar** (g)
- **Sodium** (mg)

## Database Schema

### FoodProduct Table
```
id                INTEGER PRIMARY KEY
name              TEXT (unique)
description       TEXT
category          TEXT
brand             TEXT
price             FLOAT
currency          TEXT
url               TEXT
calories          FLOAT
protein           FLOAT
carbohydrates     FLOAT
fat               FLOAT
fiber             FLOAT
sugar             FLOAT
sodium            FLOAT
serving_size      TEXT
allergens         TEXT
source            TEXT
is_verified       BOOLEAN
last_updated      DATETIME
created_at        DATETIME
```

## Advanced Filtering

### Python API Example
```python
from src.database import db_manager

session = db_manager.get_session()

# Filter by protein >= 25g and calories <= 300
products = db_manager.filter_by_nutrition(
    session,
    protein__gte=25,
    calories__lte=300
)

# Filter operators:
# __gte : greater than or equal
# __lte : less than or equal
# __gt  : greater than
# __lt  : less than
# __eq  : equals
```

## Troubleshooting

### Database not found
```bash
python main.py init
```

### CSV import fails
- Ensure column names match expected format
- Check file encoding is UTF-8
- Verify numeric columns contain valid numbers

### Web scraper returns no results
- Check target website structure hasn't changed
- Update CSS selectors in scraper code
- Verify User-Agent settings

## Future Enhancements

- [ ] Support for more food wholesale websites
- [ ] Advanced data visualization with charts
- [ ] Export capabilities (PDF, Excel)
- [ ] Nutrient recommendations based on dietary goals
- [ ] Recipe suggestions based on nutrition
- [ ] API endpoint for data access
- [ ] User authentication for shared databases

## Requirements

- beautifulsoup4 - HTML parsing
- requests - HTTP requests
- selenium - JavaScript-heavy websites
- pandas - Data manipulation
- sqlalchemy - ORM and database
- streamlit - Web UI framework
- python-dotenv - Environment variables

## License

MIT License

## Support

For issues or questions, check the configuration and ensure:
1. All dependencies are installed
2. Database is initialized
3. CSV files are properly formatted
4. Target websites are accessible

---

Happy analyzing! 🥗📊
