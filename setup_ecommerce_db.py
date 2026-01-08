"""
E-Commerce Database Setup Script
This script creates the SQLite database and populates it with sample data.
Run this FIRST before testing the NLP to SQL system.
"""

import sqlite3
import os

# Database file path
DB_FILE = "ecommerce.db"

def create_database():
    """Create the e-commerce database with all tables and sample data."""
    
    # Delete existing database (fresh start)
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE)
        print(f"Deleted existing {DB_FILE}")
    
    # Connect to database (creates it if not exists)
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    print("Creating tables...")
    
    # ===== TABLE 1: USERS =====
    cursor.execute('''
    CREATE TABLE users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        country TEXT NOT NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        is_active INTEGER DEFAULT 1
    )
    ''')
    
    users_data = [
        ('John Doe', 'john@example.com', 'USA'),
        ('Alice Smith', 'alice@example.com', 'UK'),
        ('Bob Johnson', 'bob@example.com', 'Canada'),
        ('Sarah Williams', 'sarah@example.com', 'India'),
        ('Mike Brown', 'mike@example.com', 'Australia'),
        ('Emma Davis', 'emma@example.com', 'USA'),
        ('David Wilson', 'david@example.com', 'UK'),
        ('Lisa Anderson', 'lisa@example.com', 'India'),
        ('James Taylor', 'james@example.com', 'Canada'),
        ('Rachel Lee', 'rachel@example.com', 'USA'),
    ]
    cursor.executemany('INSERT INTO users (name, email, country) VALUES (?, ?, ?)', users_data)
    print(f"✓ Users table created with {len(users_data)} records")
    
    # ===== TABLE 2: PRODUCTS =====
    cursor.execute('''
    CREATE TABLE products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        category TEXT NOT NULL,
        price DECIMAL(10, 2) NOT NULL,
        stock_quantity INTEGER NOT NULL,
        description TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    products_data = [
        ('Laptop Pro', 'Electronics', 1200.00, 50, 'High performance laptop for professionals'),
        ('iPhone 13', 'Electronics', 800.00, 100, 'Latest smartphone from Apple'),
        ('Samsung Galaxy', 'Electronics', 700.00, 80, 'Android flagship smartphone'),
        ('Wireless Headphones', 'Electronics', 150.00, 200, 'Noise cancelling bluetooth headphones'),
        ('USB-C Cable', 'Electronics', 25.00, 500, 'High quality USB-C charging cable'),
        ('Winter Jacket', 'Clothing', 120.00, 60, 'Warm winter jacket for cold weather'),
        ('Blue Jeans', 'Clothing', 50.00, 150, 'Classic blue denim jeans'),
        ('T-Shirt', 'Clothing', 20.00, 300, 'Cotton casual t-shirt'),
        ('Running Shoes', 'Clothing', 100.00, 90, 'Comfortable running shoes for sports'),
        ('Coffee Maker', 'Home & Kitchen', 80.00, 40, 'Electric coffee maker with timer'),
        ('Microwave Oven', 'Home & Kitchen', 200.00, 25, 'Compact microwave oven'),
        ('Kitchen Knife Set', 'Home & Kitchen', 60.00, 100, 'Set of 6 stainless steel kitchen knives'),
        ('Desk Lamp', 'Home & Kitchen', 45.00, 120, 'LED desk lamp with adjustable brightness'),
        ('Book: Python Programming', 'Books', 35.00, 200, 'Learn Python from basics to advanced'),
        ('Book: Web Development', 'Books', 40.00, 150, 'Complete guide to modern web development'),
    ]
    cursor.executemany(
        'INSERT INTO products (name, category, price, stock_quantity, description) VALUES (?, ?, ?, ?, ?)',
        products_data
    )
    print(f"✓ Products table created with {len(products_data)} records")
    
    # ===== TABLE 3: ORDERS =====
    cursor.execute('''
    CREATE TABLE orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        order_date DATETIME NOT NULL,
        status TEXT DEFAULT 'pending',
        total_amount DECIMAL(10, 2) NOT NULL,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )
    ''')
    
    orders_data = [
        (1, '2024-01-05', 'delivered', 1200.00),
        (1, '2024-02-10', 'delivered', 150.00),
        (2, '2024-01-15', 'delivered', 800.00),
        (2, '2024-03-20', 'pending', 120.00),
        (3, '2024-02-01', 'delivered', 700.00),
        (3, '2024-03-15', 'delivered', 200.00),
        (4, '2024-01-20', 'delivered', 50.00),
        (4, '2024-02-25', 'pending', 100.00),
        (5, '2024-03-01', 'delivered', 80.00),
        (6, '2024-03-10', 'cancelled', 25.00),
        (7, '2024-01-10', 'delivered', 1200.00),
        (8, '2024-02-05', 'delivered', 60.00),
        (9, '2024-03-05', 'pending', 45.00),
        (10, '2024-03-12', 'delivered', 75.00),
        (1, '2024-03-25', 'pending', 200.00),
    ]
    cursor.executemany(
        'INSERT INTO orders (user_id, order_date, status, total_amount) VALUES (?, ?, ?, ?)',
        orders_data
    )
    print(f"✓ Orders table created with {len(orders_data)} records")
    
    # ===== TABLE 4: ORDER_ITEMS =====
    cursor.execute('''
    CREATE TABLE order_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL,
        unit_price DECIMAL(10, 2) NOT NULL,
        FOREIGN KEY (order_id) REFERENCES orders(id),
        FOREIGN KEY (product_id) REFERENCES products(id)
    )
    ''')
    
    order_items_data = [
        (1, 1, 1, 1200.00),
        (2, 4, 1, 150.00),
        (3, 2, 1, 800.00),
        (4, 6, 1, 120.00),
        (5, 3, 1, 700.00),
        (6, 11, 1, 200.00),
        (7, 7, 1, 50.00),
        (8, 9, 1, 100.00),
        (9, 10, 1, 80.00),
        (10, 5, 1, 25.00),
        (11, 1, 1, 1200.00),
        (12, 12, 1, 60.00),
        (13, 13, 1, 45.00),
        (14, 8, 3, 20.00),
        (14, 10, 1, 15.00),
        (15, 11, 1, 200.00),
    ]
    cursor.executemany(
        'INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES (?, ?, ?, ?)',
        order_items_data
    )
    print(f"✓ Order Items table created with {len(order_items_data)} records")
    
    # ===== TABLE 5: REVIEWS =====
    cursor.execute('''
    CREATE TABLE reviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        rating INTEGER CHECK(rating >= 1 AND rating <= 5),
        comment TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id),
        FOREIGN KEY (product_id) REFERENCES products(id)
    )
    ''')
    
    reviews_data = [
        (1, 1, 5, 'Excellent laptop, very fast and reliable'),
        (2, 2, 4, 'Great phone, good camera quality'),
        (3, 3, 4, 'Good value for money'),
        (4, 7, 5, 'Perfect fit and very comfortable'),
        (5, 10, 3, 'Works okay, nothing special'),
        (1, 4, 4, 'Good headphones, clear sound'),
        (2, 6, 5, 'Very warm and durable jacket'),
        (3, 9, 4, 'Comfortable shoes for running'),
        (6, 14, 5, 'Great book, learned a lot'),
        (7, 2, 5, 'Amazing phone, highly recommend'),
    ]
    cursor.executemany(
        'INSERT INTO reviews (user_id, product_id, rating, comment) VALUES (?, ?, ?, ?)',
        reviews_data
    )
    print(f"✓ Reviews table created with {len(reviews_data)} records")
    
    # Commit and close
    conn.commit()
    conn.close()
    
    print(f"\n✅ Database '{DB_FILE}' created successfully!")
    print(f"   Location: {os.path.abspath(DB_FILE)}")

def view_sample_data():
    """Display sample data from the database."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    print("\n" + "="*80)
    print("SAMPLE DATA FROM DATABASE")
    print("="*80)
    
    # Show users
    print("\n📦 USERS (First 5):")
    print("-" * 80)
    cursor.execute('SELECT id, name, email, country FROM users LIMIT 5')
    for row in cursor.fetchall():
        print(f"  ID: {row[0]}, Name: {row[1]}, Email: {row[2]}, Country: {row[3]}")
    
    # Show products
    print("\n📦 PRODUCTS (First 5):")
    print("-" * 80)
    cursor.execute('SELECT id, name, category, price FROM products LIMIT 5')
    for row in cursor.fetchall():
        print(f"  ID: {row[0]}, Name: {row[1]}, Category: {row[2]}, Price: ${row[3]}")
    
    # Show orders
    print("\n📦 ORDERS (First 5):")
    print("-" * 80)
    cursor.execute('SELECT id, user_id, order_date, status, total_amount FROM orders LIMIT 5')
    for row in cursor.fetchall():
        print(f"  ID: {row[0]}, User: {row[1]}, Date: {row[2]}, Status: {row[3]}, Amount: ${row[4]}")
    
    # Show statistics
    print("\n📊 DATABASE STATISTICS:")
    print("-" * 80)
    
    cursor.execute('SELECT COUNT(*) FROM users')
    print(f"  Total Users: {cursor.fetchone()[0]}")
    
    cursor.execute('SELECT COUNT(*) FROM products')
    print(f"  Total Products: {cursor.fetchone()[0]}")
    
    cursor.execute('SELECT COUNT(*) FROM orders')
    print(f"  Total Orders: {cursor.fetchone()[0]}")
    
    cursor.execute('SELECT COUNT(*) FROM order_items')
    print(f"  Total Order Items: {cursor.fetchone()[0]}")
    
    cursor.execute('SELECT COUNT(*) FROM reviews')
    print(f"  Total Reviews: {cursor.fetchone()[0]}")
    
    cursor.execute('SELECT AVG(total_amount) FROM orders')
    avg_order = cursor.fetchone()[0]
    print(f"  Average Order Value: ${avg_order:.2f}")
    
    cursor.execute('SELECT AVG(price) FROM products')
    avg_price = cursor.fetchone()[0]
    print(f"  Average Product Price: ${avg_price:.2f}")
    
    conn.close()

if __name__ == "__main__":
    print("="*80)
    print("E-COMMERCE DATABASE SETUP")
    print("="*80)
    
    # Create database
    create_database()
    
    # Show sample data
    view_sample_data()
    
    print("\n" + "="*80)
    print("✅ SETUP COMPLETE!")
    print("="*80)
    print("\nYou can now use this database with the NLP to SQL system.")
    print("The database file 'ecommerce.db' is ready in your current directory.")
