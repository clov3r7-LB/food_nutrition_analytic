"""Main entry point for Food Nutrition Analytics tool."""

import argparse
import logging
from src.database import db_manager
from src.scraper import CustomCSVImporter, ExampleFoodScraper
import sys

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def init_command():
    """Initialize the database."""
    logger.info("Initializing database...")
    db_manager.init_db()
    logger.info("✅ Database initialized successfully!")


def import_csv_command(filepath: str):
    """Import products from CSV file."""
    logger.info(f"Importing products from {filepath}...")
    products_data = CustomCSVImporter.import_csv(filepath)
    
    if products_data:
        count = db_manager.add_products_bulk(products_data)
        logger.info(f"✅ Successfully imported {count} products!")
    else:
        logger.error("❌ Failed to import CSV.")
        sys.exit(1)


def list_products_command():
    """List all products in the database."""
    session = db_manager.get_session()
    try:
        products = db_manager.get_all_products(session)
        
        if not products:
            logger.info("No products in database.")
            return
        
        print("\n" + "="*80)
        print(f"{'ID':<5} {'Name':<30} {'Calories':<10} {'Protein':<10} {'Category':<20}")
        print("="*80)
        
        for product in products[:20]:  # Show first 20
            print(f"{product.id:<5} {product.name:<30} {str(product.calories or 'N/A'):<10} {str(product.protein or 'N/A'):<10} {product.category or 'N/A':<20}")
        
        if len(products) > 20:
            print(f"\n... and {len(products) - 20} more products. Use UI for full view.")
        
        print(f"\nTotal products: {len(products)}")
        print("="*80 + "\n")
    
    finally:
        session.close()


def stats_command():
    """Show database statistics."""
    session = db_manager.get_session()
    try:
        stats = db_manager.get_nutrition_stats(session)
        
        print("\n" + "="*50)
        print("NUTRITION STATISTICS")
        print("="*50)
        print(f"Total Products: {stats.get('total_products', 0)}")
        print(f"Avg Calories: {stats.get('avg_calories', 0):.1f}")
        print(f"Avg Protein (g): {stats.get('avg_protein', 0):.1f}")
        print(f"Avg Carbs (g): {stats.get('avg_carbs', 0):.1f}")
        print(f"Avg Fat (g): {stats.get('avg_fat', 0):.1f}")
        
        if stats.get('categories'):
            print("\nProducts by Category:")
            for count, category in stats['categories']:
                print(f"  - {category or 'Uncategorized'}: {count}")
        
        print("="*50 + "\n")
    
    finally:
        session.close()


def search_command(search_term: str):
    """Search for products."""
    session = db_manager.get_session()
    try:
        products = db_manager.search_products(session, search_term)
        
        if not products:
            logger.info(f"No products found for: {search_term}")
            return
        
        print(f"\nFound {len(products)} products:\n")
        for product in products[:10]:
            print(f"• {product.name}")
            if product.category:
                print(f"  Category: {product.category}")
            if product.calories:
                print(f"  Calories: {product.calories}")
            print()
    
    finally:
        session.close()


def ui_command():
    """Launch the Streamlit UI."""
    import subprocess
    import sys
    
    logger.info("Launching Streamlit UI...")
    subprocess.run([sys.executable, "-m", "streamlit", "run", "src/ui.py"])


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Food Nutrition Analytics Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py init                    # Initialize database
  python main.py import-csv data.csv     # Import products from CSV
  python main.py list                    # List all products
  python main.py stats                   # Show statistics
  python main.py search "chicken"        # Search for products
  python main.py ui                      # Launch web UI
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Initialize database
    subparsers.add_parser('init', help='Initialize the database')
    
    # Import CSV
    import_parser = subparsers.add_parser('import-csv', help='Import products from CSV file')
    import_parser.add_argument('filepath', help='Path to CSV file')
    
    # List products
    subparsers.add_parser('list', help='List all products')
    
    # Statistics
    subparsers.add_parser('stats', help='Show database statistics')
    
    # Search
    search_parser = subparsers.add_parser('search', help='Search for products')
    search_parser.add_argument('query', help='Search query')
    
    # UI
    subparsers.add_parser('ui', help='Launch web UI (Streamlit)')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(0)
    
    if args.command == 'init':
        init_command()
    elif args.command == 'import-csv':
        import_csv_command(args.filepath)
    elif args.command == 'list':
        list_products_command()
    elif args.command == 'stats':
        stats_command()
    elif args.command == 'search':
        search_command(args.query)
    elif args.command == 'ui':
        ui_command()


if __name__ == "__main__":
    main()
