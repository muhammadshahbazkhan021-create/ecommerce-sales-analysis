# ============================================
# E-Commerce Sales Analysis Project
# Step 2: Generate Sample Data & Load into MySQL
# Run: python 02_load_data.py
# ============================================

import mysql.connector
import random
from datetime import date, timedelta

# ---------- DB CONNECTION ----------
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",          # XAMPP default is empty
    database="ecommerce_db"
)
cursor = conn.cursor()
print("Connected to MySQL successfully!")

# ---------- SAMPLE DATA ----------

categories = [
    "Electronics", "Clothing", "Books", "Home & Kitchen",
    "Sports", "Beauty", "Toys", "Furniture"
]

products_by_category = {
    "Electronics":   ["Wireless Earbuds", "Laptop Stand", "USB Hub", "Webcam", "Mechanical Keyboard"],
    "Clothing":      ["Denim Jacket", "Sports T-Shirt", "Running Shoes", "Wool Sweater", "Cargo Pants"],
    "Books":         ["Python Crash Course", "SQL for Beginners", "Data Science Handbook", "Clean Code", "Deep Learning"],
    "Home & Kitchen":["Air Fryer", "Coffee Maker", "Blender", "Non-stick Pan", "Knife Set"],
    "Sports":        ["Yoga Mat", "Resistance Bands", "Jump Rope", "Water Bottle", "Gym Gloves"],
    "Beauty":        ["Face Moisturizer", "Sunscreen SPF50", "Lip Balm", "Hair Serum", "Body Lotion"],
    "Toys":          ["Lego Set", "Puzzle 1000pc", "Remote Car", "Board Game", "Stuffed Animal"],
    "Furniture":     ["Office Chair", "Bookshelf", "Desk Lamp", "Side Table", "Wall Mirror"]
}

prices_by_category = {
    "Electronics":    (30, 300),
    "Clothing":       (15, 120),
    "Books":          (10, 50),
    "Home & Kitchen": (25, 200),
    "Sports":         (10, 80),
    "Beauty":         (8, 60),
    "Toys":           (12, 100),
    "Furniture":      (50, 400)
}

countries   = ["Pakistan", "India", "USA", "UK", "Germany", "Canada", "Australia", "UAE"]
statuses    = ["delivered", "delivered", "delivered", "shipped", "cancelled", "returned"]
payments    = ["credit_card", "debit_card", "paypal", "cash_on_delivery", "bank_transfer"]

first_names = ["Ali", "Sara", "Ahmed", "Fatima", "Omar", "Zara", "Hassan", "Ayesha",
               "James", "Emma", "Noah", "Olivia", "Liam", "Sophia", "Lucas", "Mia"]
last_names  = ["Khan", "Ahmed", "Hassan", "Shah", "Ali", "Smith", "Johnson",
               "Brown", "Davis", "Wilson", "Taylor", "Anderson", "Thomas"]

# ---------- INSERT CATEGORIES ----------
print("Inserting categories...")
cursor.execute("DELETE FROM order_items")
cursor.execute("DELETE FROM orders")
cursor.execute("DELETE FROM products")
cursor.execute("DELETE FROM customers")
cursor.execute("DELETE FROM categories")
cursor.execute("ALTER TABLE categories AUTO_INCREMENT = 1")
cursor.execute("ALTER TABLE products    AUTO_INCREMENT = 1")
cursor.execute("ALTER TABLE customers   AUTO_INCREMENT = 1")
cursor.execute("ALTER TABLE orders      AUTO_INCREMENT = 1")
cursor.execute("ALTER TABLE order_items AUTO_INCREMENT = 1")

for cat in categories:
    cursor.execute("INSERT INTO categories (category_name) VALUES (%s)", (cat,))
conn.commit()

# ---------- INSERT PRODUCTS ----------
print("Inserting products...")
category_ids = {}
cursor.execute("SELECT category_id, category_name FROM categories")
for cid, cname in cursor.fetchall():
    category_ids[cname] = cid

product_ids = []
for cat_name, prod_list in products_by_category.items():
    low, high = prices_by_category[cat_name]
    for prod in prod_list:
        price = round(random.uniform(low, high), 2)
        stock = random.randint(10, 500)
        cursor.execute(
            "INSERT INTO products (category_id, product_name, price, stock_qty) VALUES (%s,%s,%s,%s)",
            (category_ids[cat_name], prod, price, stock)
        )
        product_ids.append(cursor.lastrowid)
conn.commit()

# ---------- INSERT CUSTOMERS (500) ----------
print("Inserting 500 customers...")
customer_ids = []
used_emails = set()
start_date = date(2022, 1, 1)
end_date   = date(2024, 12, 31)

for i in range(500):
    fname = random.choice(first_names)
    lname = random.choice(last_names)
    name  = f"{fname} {lname}"
    email = f"{fname.lower()}.{lname.lower()}{i}@email.com"
    country = random.choice(countries)
    days = (end_date - start_date).days
    signup = start_date + timedelta(days=random.randint(0, days))
    cursor.execute(
        "INSERT INTO customers (name, email, country, signup_date) VALUES (%s,%s,%s,%s)",
        (name, email, country, signup)
    )
    customer_ids.append(cursor.lastrowid)
conn.commit()

# ---------- INSERT ORDERS & ORDER ITEMS (2000 orders) ----------
print("Inserting 2000 orders and order items...")
order_start = date(2023, 1, 1)
order_end   = date(2024, 12, 31)

for _ in range(2000):
    cust_id = random.choice(customer_ids)
    days    = (order_end - order_start).days
    odate   = order_start + timedelta(days=random.randint(0, days))
    status  = random.choice(statuses)
    payment = random.choice(payments)

    cursor.execute(
        "INSERT INTO orders (customer_id, order_date, status, payment_method) VALUES (%s,%s,%s,%s)",
        (cust_id, odate, status, payment)
    )
    order_id = cursor.lastrowid

    num_items = random.randint(1, 5)
    chosen_products = random.sample(product_ids, num_items)
    for pid in chosen_products:
        qty        = random.randint(1, 4)
        cursor.execute("SELECT price FROM products WHERE product_id=%s", (pid,))
        base_price = cursor.fetchone()[0]
        unit_price = round(float(base_price) * random.uniform(0.85, 1.15), 2)
        cursor.execute(
            "INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES (%s,%s,%s,%s)",
            (order_id, pid, qty, unit_price)
        )

conn.commit()
cursor.close()
conn.close()

print("\n✅ Done! Database loaded with:")
print("   - 8 categories")
print("   - 40 products")
print("   - 500 customers")
print("   - 2,000 orders")
print("   - ~5,000+ order items")
print("\nNow run:  analysis_and_creating charts.py"
      ," Now see the magic it will give you the charts of monthly revenue,category and a lot of other things ")
