# database.py
import sqlite3
import os

def init_db():
    conn = sqlite3.connect('orders.db')
    cursor = conn.cursor()
    
    # Check if the table exists and has the new columns
    cursor.execute("PRAGMA table_info(orders)")
    columns = [column[1] for column in cursor.fetchall()]
    
    # Create table if it doesn't exist
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            pincode TEXT NOT NULL,
            address TEXT NOT NULL,
            items TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            total_price REAL NOT NULL,
            order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'Pending'
        )
    ''')
    
    # Add missing columns if they don't exist
    if 'phone' not in columns:
        cursor.execute('ALTER TABLE orders ADD COLUMN phone TEXT')
    
    if 'pincode' not in columns:
        cursor.execute('ALTER TABLE orders ADD COLUMN pincode TEXT')
    
    if 'address' not in columns:
        cursor.execute('ALTER TABLE orders ADD COLUMN address TEXT')
    
    if 'items' not in columns:
        cursor.execute('ALTER TABLE orders ADD COLUMN items TEXT')
    
    if 'quantity' not in columns:
        cursor.execute('ALTER TABLE orders ADD COLUMN quantity INTEGER')
    
    if 'total_price' not in columns:
        cursor.execute('ALTER TABLE orders ADD COLUMN total_price REAL')
    
    if 'order_date' not in columns:
        cursor.execute('ALTER TABLE orders ADD COLUMN order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP')
    
    if 'status' not in columns:
        cursor.execute('ALTER TABLE orders ADD COLUMN status TEXT DEFAULT "Pending"')
    
    conn.commit()
    conn.close()

def add_order(customer_name, phone, pincode, address, items, quantity, total_price):
    conn = sqlite3.connect('orders.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO orders (customer_name, phone, pincode, address, items, quantity, total_price)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (customer_name, phone, pincode, address, items, quantity, total_price))
    conn.commit()
    conn.close()

def get_orders():
    conn = sqlite3.connect('orders.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM orders ORDER BY order_date DESC')
    orders = cursor.fetchall()
    conn.close()
    return orders
