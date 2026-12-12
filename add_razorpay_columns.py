import sqlite3
import os

# Existing FoodEase database
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(
    BASE_DIR,
    "database",
    "food_ordering.db"
)

connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

# Get existing columns in the orders table
cursor.execute("PRAGMA table_info(orders)")
existing_columns = [
    column[1] for column in cursor.fetchall()
]

# Add Razorpay Order ID column if missing
if "razorpay_order_id" not in existing_columns:
    cursor.execute("""
        ALTER TABLE orders
        ADD COLUMN razorpay_order_id VARCHAR(100)
    """)
    print("Razorpay Order ID column added successfully.")
else:
    print("Razorpay Order ID column already exists.")

# Add Razorpay Payment ID column if missing
if "razorpay_payment_id" not in existing_columns:
    cursor.execute("""
        ALTER TABLE orders
        ADD COLUMN razorpay_payment_id VARCHAR(100)
    """)
    print("Razorpay Payment ID column added successfully.")
else:
    print("Razorpay Payment ID column already exists.")

connection.commit()
connection.close()

print("\nFoodEase database migration completed!")