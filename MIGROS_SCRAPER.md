# Migros Scraper Guide 🛒

A comprehensive guide to scraping product nutrition data from Migros.ch

## Overview

The Migros scraper allows you to:
- 📋 List all available product categories
- 🔍 Scrape products from a specific category
- 🚀 Scrape all default categories in bulk
- 💾 Automatically import data into your database

## Installation

The scraper uses **Selenium** with ChromeDriver for JavaScript-heavy pages. Make sure you have:

1. **Chrome/Chromium** browser installed
2. **ChromeDriver** matching your Chrome version
   - Download from: https://chromedriver.chromium.org/
   - Add to PATH or place in project root

## Quick Start

### 1. List Available Categories

See all Migros product categories:

```bash
.venv/Scripts/python.exe main.py scrape categories
```

Output:
```
================================================================================
AVAILABLE MIGROS CATEGORIES
================================================================================
  1. Früchte & Gemüse                                    https://www.migros.ch/de/category/fruchte-gemuse
  2. Fleisch & Fisch                                     https://www.migros.ch/de/category/fleisch-fisch
  ... more categories ...
```

### 2. Scrape a Single Category

Scrape products from a specific category:

```bash
.venv/Scripts/python.exe main.py scrape category "https://www.migros.ch/de/category/fruchte-gemuse"
```

Scrape with custom max products:

```bash
.venv/Scripts/python.exe main.py scrape category "https://www.migros.ch/de/category/fruchte-gemuse" -n 100
```

### 3. Scrape All Default Categories

Scrape all configured Migros categories:

```bash
.venv/Scripts/python.exe main.py scrape all
```

This will scrape from all categories listed in `src/config.py`:
- Früchte & Gemüse (Fruits & Vegetables)
- Fleisch & Fisch (Meat & Fish)
- Milchprodukte (Dairy)
- Brot & Backwaren (Bread)
- Pasta & Konserven (Pasta & Canned)
- Snacks & Süssigkeiten (Snacks & Sweets)

## What Gets Scraped

The scraper extracts:

### Product Information
- Product name
- Brand
- Price (in CHF)
- Product URL
- Category

### Nutrition Information (German → English)
- **Energie/Kalorien** → Calories (kcal)
- **Eiweiss** → Protein (g)
- **Kohlenhydrate** → Carbohydrates (g)
- **Fett** → Fat (g)
- **Faser** → Fiber (g)
- **Zucker** → Sugar (g)
- **Natrium** → Sodium (mg)

## Configuration

Edit `src/config.py` to customize:

```python
MIGROS_CONFIG = {
    "base_url": "https://www.migros.ch/de",
    "product_categories": [
        # Add/remove category URLs here
        "https://www.migros.ch/de/category/fruchte-gemuse",
        "https://www.migros.ch/de/category/fleisch-fisch",
        # ...
    ],
    "max_products_per_category": 50,  # Per category when using 'scrape all'
    "request_delay": 0.5,  # Seconds between requests
}
```

## Advanced Usage

### Scrape Multiple Categories

```bash
# Scrape Vegetables
.venv/Scripts/python.exe main.py scrape category "https://www.migros.ch/de/category/fruchte-gemuse/gemuse" -n 50

# Then Fruits
.venv/Scripts/python.exe main.py scrape category "https://www.migros.ch/de/category/fruchte-gemuse/fruchte" -n 50

# Then Meat
.venv/Scripts/python.exe main.py scrape category "https://www.migros.ch/de/category/fleisch-fisch" -n 50
```

### Check Scraped Data

```bash
# Show statistics
.venv/Scripts/python.exe main.py stats

# Search for scraped products
.venv/Scripts/python.exe main.py search "Banane"

# View in web UI
.venv/Scripts/python.exe main.py ui
```

## How It Works

### 1. Category Listing
- Uses Selenium to load the Migros home page
- Extracts all category links
- Returns list of categories with URLs

### 2. Category Scraping
- Opens category page with Selenium
- Scrolls to load all products (dynamic loading)
- Extracts product links
- Navigates to each product detail page

### 3. Product Detail Scraping
- Fetches product detail page
- Extracts product metadata (name, price, brand)
- Finds "Nährwerte" (Nutrition Values) section
- Extracts nutrition information
- Parses German nutrition labels into English

### 4. Database Import
- Validates extracted data
- Checks for duplicates
- Inserts into database
- Logs results

## Error Handling

### ChromeDriver Issues

If ChromeDriver isn't found:

```
WebDriverException: unknown error: Chrome failed to start
```

**Solution:**
1. Download ChromeDriver: https://chromedriver.chromium.org/
2. Place in project root, or
3. Add to system PATH

### Timeout Issues

If pages load slowly:

In `src/config.py`, increase the timeout:
```python
SCRAPER_TIMEOUT = 20  # Increased from 10
```

### No Nutrition Data

Some products may not have complete nutrition information. The scraper will:
- Skip missing values
- Log warnings
- Continue with available data

## Performance Tips

1. **Reduce max_products** for faster testing:
   ```bash
   .venv/Scripts/python.exe main.py scrape category <URL> -n 10
   ```

2. **Scrape during off-hours** to reduce server load

3. **Use `scrape all` for bulk** rather than individual categories

4. **Increase request_delay** if getting timeouts:
   ```python
   "request_delay": 2.0  # 2 second delay between requests
   ```

## Database Structure

Scraped data is stored with:
- Product name (unique constraint)
- All nutrition values
- Price and currency
- Original URL
- Source: "migros"
- Timestamps (created_at, last_updated)

Query scraped data:

```bash
.venv/Scripts/python.exe main.py search "Banane"
.venv/Scripts/python.exe main.py list
.venv/Scripts/python.exe main.py stats
```

## Customization

To modify the scraper for other websites:

1. Create a new scraper class in `src/scraper.py`:
   ```python
   class MyRetailerScraper(FoodScraper):
       def scrape_products(self, url):
           # Your custom logic
           pass
   ```

2. Add to `main.py` as a new CLI command

3. Configure in `src/config.py`

See `DEVELOPMENT.md` for detailed examples.

## Legal Notice

⚠️ **Be Respectful**
- Check Migros' `robots.txt` and terms of service
- Use appropriate request delays (`request_delay` setting)
- Don't overload servers
- Use scraped data responsibly

## Troubleshooting

| Issue | Solution |
|-------|----------|
| No products found | Check if category URL is correct |
| Timeout errors | Increase SCRAPER_TIMEOUT in config |
| Missing nutrition data | Not all products have complete info |
| ChromeDriver not found | Download and install ChromeDriver |
| SSL errors | Update requests/urllib3 libraries |

## Next Steps

After scraping:
1. ✅ View products in web UI: `python main.py ui`
2. 📊 Check statistics: `python main.py stats`
3. 🔍 Search products: `python main.py search "term"`
4. 📁 Export to CSV (extend database.py with export method)
5. 📈 Create dashboards with the public DB API

---

Happy scraping! 🥗🛒

For more help, see README.md, DEVELOPMENT.md, or QUICKSTART.md
