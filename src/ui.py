"""Streamlit UI for Food Nutrition Analytics."""

import streamlit as st
import pandas as pd
from src.config import STREAMLIT_PAGE_CONFIG, NUTRITION_COLUMNS
from src.database import db_manager
from src.scraper import CustomCSVImporter
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def initialize_session_state():
    """Initialize Streamlit session state variables."""
    if 'products_df' not in st.session_state:
        st.session_state.products_df = None
    if 'db_initialized' not in st.session_state:
        st.session_state.db_initialized = False


def load_products_dataframe():
    """Load products from database as DataFrame."""
    session = db_manager.get_session()
    try:
        products = db_manager.get_all_products(session)
        if products:
            data = [p.to_dict() for p in products]
            return pd.DataFrame(data)
        return pd.DataFrame()
    finally:
        session.close()


def display_main_page():
    """Display main analytics page."""
    st.title("🥗 Food Nutrition Analytics")
    
    # Sidebar for navigation
    st.sidebar.header("Navigation")
    page = st.sidebar.radio(
        "Select a page",
        ["Dashboard", "Search & Filter", "Import Data", "Statistics", "Settings"]
    )
    
    if page == "Dashboard":
        display_dashboard()
    elif page == "Search & Filter":
        display_search_filter()
    elif page == "Import Data":
        display_import_data()
    elif page == "Statistics":
        display_statistics()
    elif page == "Settings":
        display_settings()


def display_dashboard():
    """Display main dashboard."""
    st.header("Dashboard")
    
    session = db_manager.get_session()
    try:
        products = db_manager.get_all_products(session)
        
        if not products:
            st.info("📊 No products in database yet. Go to 'Import Data' to add products.")
            return
        
        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Products", len(products))
        
        with col2:
            avg_calories = sum(p.calories or 0 for p in products if p.calories) / len([p for p in products if p.calories]) if products else 0
            st.metric("Avg Calories", f"{avg_calories:.0f}" if avg_calories else "N/A")
        
        with col3:
            avg_protein = sum(p.protein or 0 for p in products if p.protein) / len([p for p in products if p.protein]) if products else 0
            st.metric("Avg Protein (g)", f"{avg_protein:.1f}" if avg_protein else "N/A")
        
        with col4:
            categories = len(set(p.category for p in products if p.category))
            st.metric("Categories", categories if categories > 0 else "N/A")
        
        # Recent products
        st.subheader("Recent Products")
        recent = sorted(products, key=lambda x: x.created_at, reverse=True)[:10]
        df = pd.DataFrame([p.to_dict() for p in recent])
        st.dataframe(df[['name', 'category', 'brand', 'calories', 'protein']], use_container_width=True)
    
    finally:
        session.close()


def display_search_filter():
    """Display search and filter page."""
    st.header("Search & Filter Products")
    
    session = db_manager.get_session()
    try:
        products = db_manager.get_all_products(session)
        
        if not products:
            st.warning("No products in database.")
            return
        
        # Search box
        search_term = st.text_input("🔍 Search by name or description")
        if search_term:
            products = db_manager.search_products(session, search_term)
            st.success(f"Found {len(products)} products")
        
        # Filter by nutrition
        st.subheader("Filter by Nutrition")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("Protein (g)")
            protein_min = st.slider("Min Protein", 0, 100, 0)
            protein_max = st.slider("Max Protein", 0, 100, 100)
        
        with col2:
            st.write("Calories")
            cal_min = st.slider("Min Calories", 0, 1000, 0)
            cal_max = st.slider("Max Calories", 0, 1000, 1000)
        
        # Apply filters
        filters = {
            'protein__gte': protein_min,
            'protein__lte': protein_max,
            'calories__gte': cal_min,
            'calories__lte': cal_max,
        }
        
        filtered_products = db_manager.filter_by_nutrition(session, **filters)
        
        # Display results
        if filtered_products:
            df = pd.DataFrame([p.to_dict() for p in filtered_products])
            
            # Sort options
            sort_column = st.selectbox("Sort by", df.columns if not df.empty else [])
            sort_ascending = st.checkbox("Ascending", value=True)
            
            if sort_column:
                df = df.sort_values(by=sort_column, ascending=sort_ascending)
            
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No products match your filters.")
    
    finally:
        session.close()


def display_import_data():
    """Display data import page."""
    st.header("Import Data")
    
    import_method = st.radio("Select import method", ["CSV File", "Web URL (Coming Soon)"])
    
    if import_method == "CSV File":
        st.subheader("Import from CSV")
        st.write("Upload a CSV file with the following columns:")
        st.code("name, category, brand, calories, protein, carbohydrates, fat, fiber, sugar, sodium, description, price")
        
        uploaded_file = st.file_uploader("Choose a CSV file", type="csv")
        
        if uploaded_file is not None:
            if st.button("Import Products"):
                with st.spinner("Importing..."):
                    # Save uploaded file temporarily
                    import tempfile
                    import os
                    
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as tmp:
                        tmp.write(uploaded_file.getbuffer())
                        tmp_path = tmp.name
                    
                    try:
                        # Import products
                        products_data = CustomCSVImporter.import_csv(tmp_path)
                        if products_data:
                            count = db_manager.add_products_bulk(products_data)
                            st.success(f"✅ Successfully imported {count} products!")
                        else:
                            st.error("Failed to import CSV.")
                    finally:
                        os.remove(tmp_path)
    
    else:
        st.info("Web scraping feature coming soon!")


def display_statistics():
    """Display statistics page."""
    st.header("Nutrition Statistics")
    
    session = db_manager.get_session()
    try:
        stats = db_manager.get_nutrition_stats(session)
        
        if not stats:
            st.warning("No nutrition data available.")
            return
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            avg_cal = stats.get('avg_calories', 0)
            st.metric("Avg Calories", f"{avg_cal:.0f}" if avg_cal else "N/A")
        
        with col2:
            avg_protein = stats.get('avg_protein', 0)
            st.metric("Avg Protein (g)", f"{avg_protein:.1f}" if avg_protein else "N/A")
        
        with col3:
            avg_carbs = stats.get('avg_carbs', 0)
            st.metric("Avg Carbs (g)", f"{avg_carbs:.1f}" if avg_carbs else "N/A")
        
        with col4:
            avg_fat = stats.get('avg_fat', 0)
            st.metric("Avg Fat (g)", f"{avg_fat:.1f}" if avg_fat else "N/A")
        
        # Category breakdown
        if stats.get('categories'):
            st.subheader("Products by Category")
            category_data = stats['categories']
            df_categories = pd.DataFrame(category_data, columns=['Count', 'Category'])
            st.bar_chart(df_categories.set_index('Category')['Count'])
    
    finally:
        session.close()


def display_settings():
    """Display settings page."""
    st.header("Settings")
    
    st.subheader("Database Management")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Initialize Database"):
            db_manager.init_db()
            st.success("✅ Database initialized!")
    
    with col2:
        session = db_manager.get_session()
        try:
            product_count = len(db_manager.get_all_products(session))
            st.metric("Total Products in DB", product_count)
        finally:
            session.close()
    
    st.subheader("About")
    st.write("Food Nutrition Analytics Tool v1.0")
    st.write("A simple tool to scrape, store, and analyze food nutrition data.")


def main():
    """Main Streamlit app."""
    st.set_page_config(**STREAMLIT_PAGE_CONFIG)
    
    initialize_session_state()
    
    # Initialize database on first run
    if not st.session_state.db_initialized:
        db_manager.init_db()
        st.session_state.db_initialized = True
    
    display_main_page()


if __name__ == "__main__":
    main()
