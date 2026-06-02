kj# E-Commerce Sales Analysis Project
### Built with: MySQL (XAMPP) + Python + pandas + matplotlib

---

```
E-Commerce_Project/
│
├── ERD/
│   └── erd_diagram.png
│
├── Running_Queries/
│   ├── query_run_1.png
│   ├── query_run_2.png
│   └── query_run_3.png
│
├── Charts/
│   ├── 01_monthly_revenue.png
│   ├── 02_top_products.png
│   ├── 03_category_revenue.png
│   ├── 04_customer_segments.png
│   ├── 05_cumulative_revenue.png
│   └── 06_behaviour.png
│
├── data/
│   ├── load_data.py
│   └── analysis_and_charts.py
│
├── SQL/
│   └── database.sql
│
└── README.md
---

## Step-by-Step Setup

### Step 1 — Start XAMPP
- Open XAMPP Control Panel
- Click **Start** on **Apache** and **MySQL**

### Step 2 — Create the Database & Tables
- Open your browser → go to `http://localhost/phpmyadmin`
- Click **SQL** tab at the top
- Open `sql/database.sql`, copy all content, paste it, click **Go**
- You should see: *"Tables created successfully!"*

### Step 3 — Install Python libraries
Open VS Code terminal and run:
```bash
pip install mysql-connector-python pandas matplotlib
```

### Step 4 — Load Sample Data
In VS Code terminal, navigate to the python folder:
```bash
cd ecommerce_project/data
python load_data.py
```
Expected output:
```
Connected to MySQL successfully!
✅ Done! Database loaded with:
   - 8 categories
   - 40 products
   - 500 customers
   - 2,000 orders
   - ~5,000+ order items
```

### Step 5 — Run the Analysis
```bash
python analysis_and_charts.py
```
This runs all 6 queries and saves 6 charts to the `/charts` folder.

---

## What This Project Covers

| # | Analysis | SQL Concepts Used |
|---|----------|-------------------|
| 1 | Monthly Revenue Trend | GROUP BY, DATE_FORMAT, JOIN |
| 2 | Top 10 Products by Revenue | JOIN, ORDER BY, LIMIT |
| 3 | Revenue by Category | Multi-table JOIN, aggregation |
| 4 | RFM Customer Segmentation | GROUP BY, MAX, COUNT, SUM |
| 5 | Cumulative Revenue | Python cumsum (window function equivalent) |
| 6 | Repeat vs One-time Customers | Subquery, CASE WHEN |

---


## Troubleshooting

**"Can't connect to MySQL"**
→ Make sure XAMPP MySQL is running (green light in XAMPP control panel)

**"Module not found"**
→ Run: `pip install mysql-connector-python pandas matplotlib`

**"Access denied for user root"**
→ Your XAMPP MySQL might have a password. Open XAMPP → MySQL → Config → my.ini and check, or try `password="root"` in the Python files.

Author:
Muhammad Shahbaz Khan