"""Web scraping module for gathering food nutrition data."""

import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
import logging
import time
from src.config import SCRAPER_TIMEOUT, SCRAPER_RETRIES, USER_AGENT

try:
    import undetected_chromedriver as uc
    HAS_UC = True
except ImportError:
    HAS_UC = False

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options as ChromeOptions

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FoodScraper:
    """Base scraper class for food wholesale websites."""

    def __init__(self):
        """Initialize scraper."""
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": USER_AGENT})
        self.timeout = SCRAPER_TIMEOUT
        self.retries = SCRAPER_RETRIES

    def fetch_page(self, url: str) -> Optional[BeautifulSoup]:
        """Fetch a web page with retry logic."""
        for attempt in range(self.retries):
            try:
                response = self.session.get(url, timeout=self.timeout)
                response.raise_for_status()
                return BeautifulSoup(response.content, "html.parser")
            except requests.RequestException as e:
                logger.warning(f"Attempt {attempt + 1}/{self.retries} failed for {url}: {e}")
                if attempt < self.retries - 1:
                    time.sleep(2 ** attempt)

        logger.error(f"Failed to fetch {url} after {self.retries} attempts")
        return None

    def scrape_products(self, url: str) -> List[Dict]:
        """Scrape products from a given URL."""
        raise NotImplementedError("Subclasses must implement scrape_products()")


class ExampleFoodScraper(FoodScraper):
    """Example scraper for a food wholesale site."""

    def scrape_products(self, url: str) -> List[Dict]:
        """Scrape products from the example site."""
        soup = self.fetch_page(url)
        if not soup:
            return []

        products = []
        product_elements = soup.find_all("div", class_="product-item")

        for element in product_elements:
            try:
                name = element.find("h2", class_="product-name")
                price = element.find("span", class_="product-price")
                description = element.find("p", class_="product-desc")
                nutrition_section = element.find("div", class_="nutrition-info")

                product_data = {
                    "name": name.text.strip() if name else "Unknown",
                    "price": float(price.text.replace("$", "")) if price else None,
                    "description": description.text.strip() if description else None,
                    "source": "example_site",
                    "url": url,
                }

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
            nutrition_labels = {
                "calories": "Calories",
                "protein": "Protein",
                "carbohydrates": "Carbs",
                "fat": "Fat",
                "fiber": "Fiber",
                "sugar": "Sugar",
                "sodium": "Sodium",
            }

            for key, label in nutrition_labels.items():
                element = nutrition_element.find("span", string=label)
                if element and element.parent:
                    value_text = element.parent.text.replace(label, "").strip()
                    value_text = "".join(c for c in value_text if c.isdigit() or c == ".")
                    if value_text:
                        nutrition_data[key] = float(value_text)

        except Exception as e:
            logger.debug(f"Error extracting nutrition data: {e}")

        return nutrition_data


class MigrosScraper(FoodScraper):
    """Scraper for Migros Swiss grocery store (migros.ch)."""

    BASE_URL = "https://www.migros.ch/de"
    PRODUCT_URL_TEMPLATE = "https://www.migros.ch/de/product/{product_id}"

    def __init__(self):
        """Initialize Migros scraper with Selenium."""
        super().__init__()
        self.driver = None

    def _init_driver(self):
        """Initialize ChromeDriver - tries undetected first, falls back to standard."""
        if self.driver is None:
            chrome_options = ChromeOptions()
            chrome_options.add_argument(f"user-agent={USER_AGENT}")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option("useAutomationExtension", False)

            # Try standard Chrome first (more stable)
            try:
                self.driver = webdriver.Chrome(options=chrome_options)
                logger.info("Using standard Selenium webdriver")
                return
            except Exception as e:
                logger.warning(f"Standard webdriver failed: {e}")
            
            # Fallback to undetected-chromedriver
            if HAS_UC:
                try:
                    self.driver = uc.Chrome(options=chrome_options, version_main=None)
                    logger.info("Using undetected-chromedriver")
                    return
                except Exception as e:
                    logger.error(f"undetected-chromedriver failed: {e}")
            
            # If both failed, raise error
            raise RuntimeError("Failed to initialize ChromeDriver. Make sure Chrome/ChromeDriver is installed and accessible.")

    def _close_driver(self):
        """Close Selenium WebDriver."""
        if self.driver:
            try:
                self.driver.quit()
            except Exception as e:
                logger.error(f"Error closing driver: {e}")
            self.driver = None

    def get_categories(self) -> List[Dict[str, str]]:
        """Get all product categories and subcategories."""
        categories = []

        try:
            self._init_driver()
            self.driver.get(f"{self.BASE_URL}/category/home")
            time.sleep(2)

            soup = BeautifulSoup(self.driver.page_source, "html.parser")

            category_links = soup.find_all("a", href=lambda x: x and "/category/" in x)

            seen = set()
            for link in category_links:
                url = link.get("href")
                name = link.get_text(strip=True)

                if url and "/category/" in url and url not in seen:
                    if url.startswith("/"):
                        url = self.BASE_URL + url

                    categories.append({"name": name, "url": url})
                    seen.add(url)

            logger.info(f"Found {len(categories)} categories")
            return categories

        except Exception as e:
            logger.error(f"Error fetching categories: {e}")
            return []
        finally:
            self._close_driver()

    def scrape_category(self, category_url: str, max_products: int = 100) -> List[Dict]:
        """Scrape products from a category page."""
        products = []

        try:
            self._init_driver()
            logger.info(f"Opening category: {category_url}")
            self.driver.get(category_url)

            time.sleep(4)

            scroll_count = min(3, max_products // 30)
            for i in range(scroll_count):
                logger.info(f"Scrolling... ({i+1}/{scroll_count})")
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(3)

            soup = BeautifulSoup(self.driver.page_source, "html.parser")

            product_links = soup.find_all("a", href=lambda x: x and "/product/" in x)

            product_ids = set()
            for link in product_links:
                href = link.get("href")
                if href and "/product/" in href:
                    product_id = href.split("/product/")[-1]
                    product_id = product_id.split("?")[0]
                    if product_id and product_id not in product_ids:
                        product_ids.add(product_id)

            logger.info(f"Found {len(product_ids)} products in category")

            for i, product_id in enumerate(list(product_ids)[:max_products]):
                product_url = self.PRODUCT_URL_TEMPLATE.format(product_id=product_id)
                product_data = self.scrape_product(product_url)

                if product_data:
                    products.append(product_data)
                    logger.info(f"Added product {i+1}: {product_data.get('name', 'Unknown')}")

                if (i + 1) % 10 == 0:
                    logger.info(f"Processed {i + 1}/{min(max_products, len(product_ids))} products")

                time.sleep(2)

            return products

        except Exception as e:
            logger.error(f"Error scraping category: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return products
        finally:
            self._close_driver()

    def scrape_product(self, product_url: str) -> Optional[Dict]:
        """Scrape a single product's details including nutrition info."""
        try:
            # Use Selenium to load the product page (JavaScript-rendered content)
            self.driver.get(product_url)
            time.sleep(2)  # Wait for JS to render
            
            soup = BeautifulSoup(self.driver.page_source, "html.parser")
            
            # DEBUG: Save first product's HTML for inspection
            import os
            debug_file = "debug_product_page.html"
            if not os.path.exists(debug_file):
                with open(debug_file, "w", encoding="utf-8") as f:
                    f.write(soup.prettify()[:50000])  # Save first 50KB
                logger.info(f"DEBUG: Saved sample page to {debug_file}")

            # Try multiple selectors for the product name
            name = None
            selectors_to_try = [
                ("h1", {}),
                ("h2", {}),
                ("span", {"data-product-title": True}),
                ("div", {"class": lambda x: x and "product-title" in x.lower()}),
                ("span", {"class": lambda x: x and "title" in x.lower()}),
            ]
            
            for tag, attrs in selectors_to_try:
                if tag == "span" and "data-product-title" in str(attrs):
                    elem = soup.find("span", attrs={"data-product-title": True})
                elif tag == "div":
                    elem = soup.find("div", attrs=attrs)
                elif tag == "span":
                    elem = soup.find("span", attrs=attrs)
                else:
                    elem = soup.find(tag)
                
                if elem:
                    name = elem.get_text(strip=True)
                    if name and len(name) > 3:
                        logger.debug(f"Found product name: {name}")
                        break

            # Fallback: get title from text content
            if not name:
                title_elem = soup.find("title")
                if title_elem:
                    name = title_elem.get_text(strip=True).split("|")[0].strip()
                    logger.debug(f"Using page title: {name}")

            if not name or len(name) < 3:
                logger.debug(f"No valid product name found in {product_url}")
                return None

            # Extract price
            price = None
            price_elem = soup.find("span", class_=lambda x: x and "price" in x.lower())
            if price_elem:
                try:
                    price_text = price_elem.get_text(strip=True).replace("CHF", "").replace("Fr.", "").strip()
                    # Extract first number
                    import re
                    match = re.search(r"\d+([.,]\d+)?", price_text)
                    if match:
                        price = float(match.group().replace(",", "."))
                except (ValueError, AttributeError, Exception) as e:
                    logger.debug(f"Price extraction failed: {e}")

            brand = None
            description = None

            nutrition = self._extract_nutrition_info(soup)

            product_data = {
                "name": name,
                "price": price,
                "brand": brand,
                "description": description,
                "url": product_url,
                "source": "migros",
                "category": "Migros",
            }

            product_data.update(nutrition)

            logger.debug(f"Successfully parsed: {name[:50]}")
            return product_data

        except Exception as e:
            logger.debug(f"Error scraping {product_url}: {e}")
            return None

    def _extract_nutrition_info(self, soup: BeautifulSoup) -> Dict:
        """Extract nutrition information from product page."""
        nutrition = {}

        try:
            nutrition_section = soup.find("h2", string=lambda x: x and "Nährwerte" in str(x))

            if nutrition_section:
                parent = nutrition_section.parent
                if parent:
                    nutrition_items = parent.find_all(["dt", "dd", "li", "div"])

                    for i, item in enumerate(nutrition_items):
                        text = item.get_text(strip=True).lower()

                        if "energie" in text or "kalorien" in text:
                            val = self._extract_numeric_value(text)
                            if val:
                                nutrition["calories"] = val
                        elif "eiweiss" in text or "protein" in text:
                            val = self._extract_numeric_value(text)
                            if val:
                                nutrition["protein"] = val
                        elif "kohlenhydrate" in text or "carbs" in text:
                            val = self._extract_numeric_value(text)
                            if val:
                                nutrition["carbohydrates"] = val
                        elif "fett" in text or "fat" in text:
                            val = self._extract_numeric_value(text)
                            if val:
                                nutrition["fat"] = val
                        elif "faser" in text or "fiber" in text:
                            val = self._extract_numeric_value(text)
                            if val:
                                nutrition["fiber"] = val
                        elif "zucker" in text or "sugar" in text:
                            val = self._extract_numeric_value(text)
                            if val:
                                nutrition["sugar"] = val
                        elif "natrium" in text or "sodium" in text:
                            val = self._extract_numeric_value(text)
                            if val:
                                nutrition["sodium"] = val

        except Exception as e:
            logger.debug(f"Error extracting nutrition info: {e}")

        return nutrition

    @staticmethod
    def _extract_numeric_value(text: str) -> Optional[float]:
        """Extract numeric value from text."""
        import re

        match = re.search(r"\d+([.,]\d+)?", text)
        if match:
            value_str = match.group().replace(",", ".")
            try:
                return float(value_str)
            except ValueError:
                pass

        return None

    def scrape_products(self, url: str) -> List[Dict]:
        """Main scraping method - scrapes a category URL."""
        return self.scrape_category(url)


class CustomCSVImporter:
    """Import food data from CSV files."""

    @staticmethod
    def import_csv(filepath: str) -> List[Dict]:
        """Import food products from a CSV file."""
        import csv

        products = []
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    product_data = {
                        "name": row.get("name", "").strip(),
                        "category": row.get("category", "").strip() or None,
                        "brand": row.get("brand", "").strip() or None,
                        "description": row.get("description", "").strip() or None,
                        "price": float(row["price"]) if row.get("price") else None,
                        "source": "csv_import",
                    }

                    for nutrition in ["calories", "protein", "carbohydrates", "fat", "fiber", "sugar", "sodium"]:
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
