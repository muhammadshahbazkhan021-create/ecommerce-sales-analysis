# ============================================
# E-Commerce Sales Analysis Project
# Step 3: Run All SQL Analyses + Save Charts
# Run: python 03_analysis.py
# ============================================

import mysql.connector
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import os

# ---------- CONNECTION ----------
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="ecommerce_db"
)
print("Connected! Running analysis...\n")

os.makedirs("../charts", exist_ok=True)

STYLE_COLOR  = "#4F46E5"   # indigo
COLORS_MULTI = ["#4F46E5","#06B6D4","#10B981","#F59E0B","#EF4444","#8B5CF6","#EC4899","#14B8A6"]

plt.rcParams.update({
    "font.family":  "sans-serif",
    "axes.spines.top":    False,
    "axes.spines.right":  False,
    "axes.grid":          True,
    "grid.alpha":         0.3,
    "figure.dpi":         150
})

# ============================================
# QUERY 1 — Monthly Revenue Trend
# ============================================
print("1. Monthly Revenue Trend...")

df1 = pd.read_sql("""
    SELECT
        DATE_FORMAT(o.order_date, '%Y-%m') AS month,
        ROUND(SUM(oi.quantity * oi.unit_price), 2) AS revenue,
        COUNT(DISTINCT o.order_id) AS total_orders
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.status = 'delivered'
    GROUP BY month
    ORDER BY month
""", conn)

fig, ax1 = plt.subplots(figsize=(14, 5))
ax2 = ax1.twinx()
ax1.plot(df1["month"], df1["revenue"], color=STYLE_COLOR, linewidth=2.5, marker="o", markersize=5, label="Revenue")
ax1.fill_between(df1["month"], df1["revenue"], alpha=0.08, color=STYLE_COLOR)
ax2.bar(df1["month"], df1["total_orders"], alpha=0.25, color="#06B6D4", label="Orders")
ax1.set_xlabel("Month")
ax1.set_ylabel("Revenue ($)", color=STYLE_COLOR)
ax2.set_ylabel("Orders", color="#06B6D4")
ax1.tick_params(axis="x", rotation=45)
ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
plt.title("Monthly Revenue & Order Volume", fontsize=14, pad=12)
fig.tight_layout()
plt.savefig("../charts/01_monthly_revenue.png")
plt.close()
print(f"   Saved: charts/01_monthly_revenue.png")

# ============================================
# QUERY 2 — Top 10 Products by Revenue
# ============================================
print("2. Top 10 Products...")

df2 = pd.read_sql("""
    SELECT
        p.product_name,
        SUM(oi.quantity) AS units_sold,
        ROUND(SUM(oi.quantity * oi.unit_price), 2) AS revenue
    FROM order_items oi
    JOIN products p ON oi.product_id = p.product_id
    JOIN orders o   ON oi.order_id = o.order_id
    WHERE o.status = 'delivered'
    GROUP BY p.product_id, p.product_name
    ORDER BY revenue DESC
    LIMIT 10
""", conn)

fig, ax = plt.subplots(figsize=(12, 6))
bars = ax.barh(df2["product_name"][::-1], df2["revenue"][::-1], color=STYLE_COLOR, height=0.6)
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
for bar in bars:
    ax.text(bar.get_width() + 50, bar.get_y() + bar.get_height()/2,
            f"${bar.get_width():,.0f}", va="center", fontsize=9, color="#555")
plt.title("Top 10 Products by Revenue", fontsize=14, pad=12)
ax.set_xlabel("Revenue ($)")
fig.tight_layout()
plt.savefig("../charts/02_top_products.png")
plt.close()
print(f"   Saved: charts/02_top_products.png")

# ============================================
# QUERY 3 — Revenue by Category
# ============================================
print("3. Revenue by Category...")

df3 = pd.read_sql("""
    SELECT
        c.category_name,
        COUNT(DISTINCT o.order_id)                  AS total_orders,
        ROUND(SUM(oi.quantity * oi.unit_price), 2)  AS revenue
    FROM order_items oi
    JOIN products p   ON oi.product_id = p.product_id
    JOIN categories c ON p.category_id = c.category_id
    JOIN orders o     ON oi.order_id = o.order_id
    WHERE o.status = 'delivered'
    GROUP BY c.category_id, c.category_name
    ORDER BY revenue DESC
""", conn)

fig, axes = plt.subplots(1, 2, figsize=(14, 6))
axes[0].bar(df3["category_name"], df3["revenue"], color=COLORS_MULTI[:len(df3)], width=0.6)
axes[0].set_xticklabels(df3["category_name"], rotation=35, ha="right")
axes[0].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
axes[0].set_title("Revenue by Category")
axes[0].set_ylabel("Revenue ($)")

wedges, texts, autotexts = axes[1].pie(
    df3["revenue"], labels=df3["category_name"],
    colors=COLORS_MULTI[:len(df3)], autopct="%1.1f%%",
    startangle=140, pctdistance=0.8
)
for t in autotexts:
    t.set_fontsize(8)
axes[1].set_title("Revenue Share by Category")

fig.suptitle("Category Performance", fontsize=14, y=1.01)
fig.tight_layout()
plt.savefig("../charts/03_category_revenue.png", bbox_inches="tight")
plt.close()
print(f"   Saved: charts/03_category_revenue.png")

# ============================================
# QUERY 4 — RFM Customer Segmentation
# ============================================
print("4. RFM Customer Segmentation...")

df4 = pd.read_sql("""
    SELECT
        c.customer_id,
        c.name,
        c.country,
        MAX(o.order_date)                           AS last_order_date,
        COUNT(DISTINCT o.order_id)                  AS frequency,
        ROUND(SUM(oi.quantity * oi.unit_price), 2)  AS monetary
    FROM customers c
    JOIN orders o       ON c.customer_id = o.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.status = 'delivered'
    GROUP BY c.customer_id, c.name, c.country
    ORDER BY monetary DESC
""", conn)

# Segment by spend
def segment(row):
    if row["monetary"] >= df4["monetary"].quantile(0.75):
        return "High Value"
    elif row["monetary"] >= df4["monetary"].quantile(0.40):
        return "Mid Value"
    else:
        return "Low Value"

df4["segment"] = df4.apply(segment, axis=1)
seg_counts = df4["segment"].value_counts()

fig, axes = plt.subplots(1, 2, figsize=(14, 5))
seg_colors = {"High Value": "#4F46E5", "Mid Value": "#06B6D4", "Low Value": "#E5E7EB"}
colors_list = [seg_colors[s] for s in seg_counts.index]
axes[0].bar(seg_counts.index, seg_counts.values, color=colors_list, width=0.5)
axes[0].set_title("Customer Segments (by spend)")
axes[0].set_ylabel("Number of Customers")
for i, v in enumerate(seg_counts.values):
    axes[0].text(i, v + 2, str(v), ha="center", fontsize=10)

top_countries = df4.groupby("country")["monetary"].sum().sort_values(ascending=True).tail(8)
axes[1].barh(top_countries.index, top_countries.values, color=STYLE_COLOR, height=0.6)
axes[1].xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
axes[1].set_title("Revenue by Country")
axes[1].set_xlabel("Total Revenue ($)")

fig.suptitle("Customer Analysis — RFM Segmentation", fontsize=14, y=1.01)
fig.tight_layout()
plt.savefig("../charts/04_customer_segments.png", bbox_inches="tight")
plt.close()
print(f"   Saved: charts/04_customer_segments.png")
print(f"   Top customer: {df4.iloc[0]['name']} — ${df4.iloc[0]['monetary']:,.2f}")

# ============================================
# QUERY 5 — Running (Cumulative) Revenue
# ============================================
print("5. Cumulative Revenue (Window Function)...")

df5 = pd.read_sql("""
    SELECT
        DATE_FORMAT(o.order_date, '%Y-%m') AS month,
        ROUND(SUM(oi.quantity * oi.unit_price), 2) AS monthly_revenue
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.status = 'delivered'
    GROUP BY month
    ORDER BY month
""", conn)

df5["cumulative_revenue"] = df5["monthly_revenue"].cumsum().round(2)

fig, ax = plt.subplots(figsize=(14, 5))
ax.fill_between(df5["month"], df5["cumulative_revenue"], alpha=0.12, color=STYLE_COLOR)
ax.plot(df5["month"], df5["cumulative_revenue"], color=STYLE_COLOR, linewidth=2.5, marker="o", markersize=4)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
ax.tick_params(axis="x", rotation=45)
ax.set_title("Cumulative Revenue Over Time", fontsize=14, pad=12)
ax.set_ylabel("Cumulative Revenue ($)")
ax.set_xlabel("Month")
fig.tight_layout()
plt.savefig("../charts/05_cumulative_revenue.png")
plt.close()
print(f"   Saved: charts/05_cumulative_revenue.png")

# ============================================
# QUERY 6 — Repeat vs One-time Customers
# ============================================
print("6. Repeat vs One-time Customers...")

df6 = pd.read_sql("""
    SELECT
        CASE WHEN order_count = 1 THEN 'One-time' ELSE 'Repeat' END AS customer_type,
        COUNT(*) AS customer_count
    FROM (
        SELECT customer_id, COUNT(order_id) AS order_count
        FROM orders
        GROUP BY customer_id
    ) sub
    GROUP BY customer_type
""", conn)

fig, axes = plt.subplots(1, 2, figsize=(12, 5))
pie_colors = ["#4F46E5", "#E5E7EB"]
axes[0].pie(df6["customer_count"], labels=df6["customer_type"],
            colors=pie_colors, autopct="%1.1f%%", startangle=90,
            wedgeprops={"linewidth": 1, "edgecolor": "white"})
axes[0].set_title("Customer Purchase Behaviour")

payment_df = pd.read_sql("""
    SELECT payment_method, COUNT(*) AS count
    FROM orders GROUP BY payment_method ORDER BY count DESC
""", conn)
axes[1].bar(payment_df["payment_method"], payment_df["count"],
            color=COLORS_MULTI[:len(payment_df)], width=0.6)
axes[1].set_title("Orders by Payment Method")
axes[1].set_ylabel("Number of Orders")
axes[1].set_xticklabels(payment_df["payment_method"], rotation=20, ha="right")

fig.suptitle("Customer Behaviour Analysis", fontsize=14, y=1.01)
fig.tight_layout()
plt.savefig("../charts/06_behaviour.png", bbox_inches="tight")
plt.close()
print(f"   Saved: charts/06_behaviour.png")

# ============================================
# SUMMARY STATS
# ============================================
print("\n" + "="*50)
print("PROJECT SUMMARY")
print("="*50)

summary = pd.read_sql("""
    SELECT
        COUNT(DISTINCT c.customer_id)               AS total_customers,
        COUNT(DISTINCT o.order_id)                  AS total_orders,
        ROUND(SUM(oi.quantity * oi.unit_price), 2)  AS total_revenue,
        ROUND(AVG(oi.quantity * oi.unit_price), 2)  AS avg_order_value
    FROM customers c
    JOIN orders o       ON c.customer_id = o.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.status = 'delivered'
""", conn)

print(f"  Total Customers : {summary['total_customers'][0]:,}")
print(f"  Total Orders    : {summary['total_orders'][0]:,}")
print(f"  Total Revenue   : ${summary['total_revenue'][0]:,.2f}")
print(f"  Avg Order Value : ${summary['avg_order_value'][0]:,.2f}")
print("="*50)
print("\n✅ All 6 charts saved to the /charts folder!")
print("   Open charts/ to see your visualizations.")

conn.close()
