
import sqlite3
import pandas as pd
from pathlib import Path

# Project folders
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "clean" / "customer_segmentation.db"
OUTPUT_DIR = BASE_DIR / "reports" / "sql_results"

# Create output folder if it does not exist
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Connect to SQLite database
connection = sqlite3.connect(DB_PATH)

# SQL queries
queries = {
    "overall_kpis": """
        SELECT
            COUNT(DISTINCT invoice) AS total_invoices,
            COUNT(*) AS total_sales_records,
            COUNT(DISTINCT customer_key) AS total_customers,
            ROUND(SUM(total_amount), 2) AS total_revenue,
            ROUND(AVG(total_amount), 2) AS avg_line_value
        FROM fact_sales;
    """,

    "monthly_revenue": """
        SELECT
            d.year,
            d.month,
            ROUND(SUM(f.total_amount), 2) AS monthly_revenue
        FROM fact_sales f
        JOIN dim_date d ON f.date_key = d.date_key
        GROUP BY d.year, d.month
        ORDER BY d.year, d.month;
    """,

    "top_customers": """
        SELECT
            c.customer_id,
            ROUND(SUM(f.total_amount), 2) AS revenue
        FROM fact_sales f
        JOIN dim_customer c ON f.customer_key = c.customer_key
        GROUP BY c.customer_id
        ORDER BY revenue DESC
        LIMIT 10;
    """,

    "revenue_by_country": """
        SELECT
            co.country_name,
            ROUND(SUM(f.total_amount), 2) AS revenue
        FROM fact_sales f
        JOIN dim_country co ON f.country_key = co.country_key
        GROUP BY co.country_name
        ORDER BY revenue DESC;
    """,

    
"top_products": """
    SELECT
        p.stock_code,
        p.description,
        ROUND(SUM(f.total_amount), 2) AS revenue
    FROM fact_sales f
    JOIN dim_product p ON f.product_key = p.product_key
    WHERE p.stock_code NOT IN ('M', 'POST')
    GROUP BY p.stock_code, p.description
    ORDER BY revenue DESC
    LIMIT 10;
""",


    "repeat_vs_one_time": """
        WITH customer_orders AS (
            SELECT
                customer_key,
                COUNT(DISTINCT invoice) AS order_count
            FROM fact_sales
            GROUP BY customer_key
        )
        SELECT
            CASE
                WHEN order_count = 1 THEN 'One-time'
                ELSE 'Repeat'
            END AS customer_type,
            COUNT(*) AS customer_count
        FROM customer_orders
        GROUP BY customer_type;
    """,

    "customer_rfm": """
        SELECT
            c.customer_id,
            CAST(
                julianday(
                    (SELECT date(MAX(full_date), '+1 day') FROM dim_date)
                ) - julianday(MAX(d.full_date))
                AS INTEGER
            ) AS recency,
            COUNT(DISTINCT f.invoice) AS frequency,
            ROUND(SUM(f.total_amount), 2) AS monetary
        FROM fact_sales f
        JOIN dim_customer c ON f.customer_key = c.customer_key
        JOIN dim_date d ON f.date_key = d.date_key
        GROUP BY c.customer_id
        ORDER BY monetary DESC;
    """
}

# Execute each query and save its result
try:
    for query_name, sql in queries.items():
        result = pd.read_sql_query(sql, connection)

        output_file = OUTPUT_DIR / f"{query_name}.csv"
        result.to_csv(output_file, index=False)

        print(f"Saved: {output_file.name} | Rows: {len(result)}")

    print("\nAll SQL queries executed successfully!")

except Exception as error:
    print("An error occurred:", error)

finally:
    connection.close()
