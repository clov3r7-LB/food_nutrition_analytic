# Quick Start Guide 🚀

Get up and running with Food Nutrition Analytics in 5 minutes!

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Initialize Database

```bash
python main.py init
```

## Step 3: Import Sample Data

Try the included example CSV with various food products:

```bash
python main.py import-csv data/example_products.csv
```

This imports 40+ food items with complete nutrition information.

## Step 4: Explore Your Data

### List all products:
```bash
python main.py list
```

### View statistics:
```bash
python main.py stats
```

### Search for products:
```bash
python main.py search "chicken"
```

## Step 5: Launch the Web UI

```bash
python main.py ui
```

Open your browser to `http://localhost:8501` and enjoy the interactive interface!

## What You Can Do

### In the Web UI:
- 📊 **Dashboard**: See overview metrics
- 🔍 **Search & Filter**: Find products by nutrition values
  - Filter by protein, calories, fat, carbs
  - Sort by any nutrition metric
- 📁 **Import Data**: Upload your own CSV files
- 📈 **Statistics**: View nutrition breakdowns by category

### With the CLI:
- Import CSV files with product data
- Search for products by name
- View database statistics
- Filter by nutrition metrics (via Python API)

## Format Your Own CSV

Create a file like `my_products.csv`:

```csv
name,category,brand,calories,protein,carbohydrates,fat,fiber,sugar,sodium,description,price
Product Name,Category,Brand,100,10,20,5,3,2,50,Description,9.99
```

Then import:
```bash
python main.py import-csv my_products.csv
```

## Next Steps

1. **Customize the scraper**: Edit `src/scraper.py` to scrape your target website
2. **Extend the database**: Add more nutrition columns in `src/models.py` if needed
3. **Create API**: Build REST endpoints for programmatic access
4. **Export data**: Add CSV export functionality in the UI

## Troubleshooting

**Q: Database file not found?**
```bash
python main.py init
```

**Q: CSV won't import?**
- Check that column names match exactly
- Ensure numeric values are valid numbers
- Use UTF-8 encoding for the CSV file

**Q: Streamlit won't start?**
```bash
pip install streamlit --upgrade
```

## Project Structure Quick Reference

```
📁 food_nutrition_analytic/
  📄 main.py              ← Run this to start
  📄 requirements.txt     ← All dependencies
  📄 README.md            ← Full documentation
  🗂️  src/
     📄 ui.py            ← Streamlit web interface
     📄 database.py      ← Database operations
     📄 models.py        ← Data models
     📄 scraper.py       ← Web scraping & imports
     📄 config.py        ← Settings
  🗂️  data/
     📄 example_products.csv ← Sample data
  📄 food_nutrition.db    ← Database (created after init)
```

## Tips for Best Results

1. **Clean data**: Ensure product names are unique and properly spelled
2. **Complete nutrition**: Try to include all 7 nutrition values
3. **Categories**: Group similar products for better filtering
4. **Regular updates**: Keep your database fresh with new products
5. **Backups**: Consider backing up `food_nutrition.db` periodically

## Ready to Go!

You now have a fully functional food nutrition analytics system. Start with the example data, explore the features, then customize it for your specific needs.

Happy analyzing! 🥗📊🎉

---

For more details, see [README.md](README.md)
