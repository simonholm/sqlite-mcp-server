#!/usr/bin/env python3
"""
Example script showing how to create and populate a sample database
"""

import sqlite3
from pathlib import Path
import csv
from datetime import datetime, timedelta
import random

def create_sample_database(db_path: str):
    """Create a sample inventory database with test data"""
    
    # Connect to database
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA journal_mode=WAL")
    
    # Create products table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT,
            price REAL,
            quantity INTEGER,
            supplier_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Create suppliers table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS suppliers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            contact_email TEXT,
            phone TEXT,
            address TEXT
        )
    """)
    
    # Create sales table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            quantity_sold INTEGER,
            sale_price REAL,
            sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
    """)
    
    # Insert sample suppliers
    suppliers = [
        ("TechCorp Inc", "orders@techcorp.com", "+1-555-0101", "123 Tech St, Silicon Valley, CA"),
        ("Office Supplies Co", "sales@officesupplies.com", "+1-555-0102", "456 Business Ave, Chicago, IL"),
        ("Furniture World", "info@furnitureworld.com", "+1-555-0103", "789 Home Blvd, Austin, TX"),
        ("Electronics Plus", "contact@electronicsplus.com", "+1-555-0104", "321 Digital Dr, Seattle, WA")
    ]
    
    conn.executemany("""
        INSERT INTO suppliers (name, contact_email, phone, address) 
        VALUES (?, ?, ?, ?)
    """, suppliers)
    
    # Insert sample products
    products = [
        ("Laptop Pro 15", "Electronics", 1299.99, 15, 1),
        ("Wireless Mouse", "Electronics", 29.99, 50, 1),
        ("Office Chair Deluxe", "Furniture", 399.00, 8, 3),
        ("Standing Desk", "Furniture", 599.99, 5, 3),
        ("Coffee Mug Set", "Office", 24.99, 30, 2),
        ("Notebook Pack", "Office", 12.50, 100, 2),
        ("Monitor 27inch", "Electronics", 299.99, 12, 4),
        ("Keyboard Mechanical", "Electronics", 89.99, 25, 4),
        ("Desk Lamp LED", "Office", 45.00, 20, 2),
        ("Ergonomic Cushion", "Furniture", 35.99, 15, 3)
    ]
    
    conn.executemany("""
        INSERT INTO products (name, category, price, quantity, supplier_id) 
        VALUES (?, ?, ?, ?, ?)
    """, products)
    
    # Generate sample sales data for the last 30 days
    product_ids = list(range(1, len(products) + 1))
    sales_data = []
    
    for i in range(50):  # 50 random sales
        product_id = random.choice(product_ids)
        quantity = random.randint(1, 5)
        # Get product price for realistic sale price
        cursor = conn.execute("SELECT price FROM products WHERE id = ?", (product_id,))
        base_price = cursor.fetchone()[0]
        # Add some variation to sale price (±10%)
        sale_price = base_price * random.uniform(0.9, 1.1)
        # Random date in last 30 days
        days_ago = random.randint(0, 30)
        sale_date = datetime.now() - timedelta(days=days_ago)
        
        sales_data.append((product_id, quantity, round(sale_price, 2), sale_date))
    
    conn.executemany("""
        INSERT INTO sales (product_id, quantity_sold, sale_price, sale_date) 
        VALUES (?, ?, ?, ?)
    """, sales_data)
    
    conn.commit()
    conn.close()
    
    print(f"✅ Sample database created at: {db_path}")
    print(f"✅ Created {len(suppliers)} suppliers")
    print(f"✅ Created {len(products)} products") 
    print(f"✅ Generated {len(sales_data)} sales records")

def create_sample_csv(csv_path: str):
    """Create a sample CSV file for testing imports"""
    
    # Sample product data for CSV import
    csv_data = [
        ["name", "category", "price", "quantity", "description"],
        ["Bluetooth Headphones", "Electronics", "79.99", "20", "Wireless noise-canceling headphones"],
        ["Plant Pot Large", "Office", "18.50", "12", "Ceramic pot for office plants"],
        ["Whiteboard Markers", "Office", "8.99", "45", "Set of 4 colored markers"],
        ["USB-C Hub", "Electronics", "49.99", "18", "7-port USB-C hub with HDMI"],
        ["Desk Organizer", "Office", "22.00", "25", "Bamboo desk organizer with compartments"]
    ]
    
    Path(csv_path).parent.mkdir(parents=True, exist_ok=True)
    
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerows(csv_data)
    
    print(f"✅ Sample CSV created at: {csv_path}")

if __name__ == "__main__":
    # Create sample database
    db_path = "sample_inventory.db"
    create_sample_database(db_path)
    
    # Create sample CSV
    csv_path = "sample_products.csv"
    create_sample_csv(csv_path)
    
    print("\n🎉 Sample data created!")
    print("\nYou can now test the SQLite MCP with:")
    print("• Import the CSV: 'Import sample_products.csv into the database'")
    print("• Query data: 'Show me all products with price > $50'")
    print("• Export results: 'Export electronics products to a CSV file'")
