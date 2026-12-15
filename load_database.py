
import sqlite3
import pandas as pd
from pathlib import Path

# ==========================================
# 1. DEFINE FILE PATHS
# ==========================================

data_file = Path("data/clean/transactions_cleaned.csv")
schema_file = Path("sql/schema.sql")
database_file = Path("data/clean/customer_segmentation.db")

# ==========================================
# 2. LOAD CLEANED DATA
# ==========================================

print("Loading cleaned dataset...")

df = pd.read_csv(
    data_file,
    dtype={
        "Invoice": "string",
        "StockCode": "string"
    },
    parse_dates=["InvoiceDate"]
)

print("Records loaded:", len(df))

# Create date-only column for date dimension
df["full_date"] = df["InvoiceDate"].dt.strftime("%Y-%m-%d")

# ==========================================
# 3. CONNECT TO SQLITE DATABASE
# ==========================================

database_file.parent.mkdir(parents=True, exist_ok=True)

conn = sqlite3.connect(database_file)
cursor = conn.cursor()

# Enable foreign keys
cursor.execute("PRAGMA foreign_keys = ON")

# Rebuild tables when this script is run again
cursor.executescript("""
DROP TABLE IF EXISTS fact_sales;
DROP TABLE IF EXISTS dim_customer;
DROP TABLE IF EXISTS dim_product;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_country;
""")

# Execute the schema file
with open(schema_file, "r", encoding="utf-8") as file:
    schema_sql = file.read()

cursor.executescript(schema_sql)

print("Database tables created successfully!")

# ==========================================
# 4. POPULATE CUSTOMER DIMENSION
# ==========================================

customers = sorted(df["Customer ID"].unique())

cursor.executemany(
    "INSERT INTO dim_customer (customer_id) VALUES (?)",
    [(int(customer),) for customer in customers]
)

customer_map = {
    customer: index
    for index, customer in enumerate(customers, start=1)
}

print("Customers inserted:", len(customers))

# ==========================================
# 5. POPULATE PRODUCT DIMENSION
# ==========================================

products = (
    df.groupby("StockCode", as_index=False)["Description"]
    .first()
    .sort_values("StockCode")
)

cursor.executemany(
    """
    INSERT INTO dim_product (stock_code, description)
    VALUES (?, ?)
    """,
    [
        (row.StockCode, row.Description)
        for row in products.itertuples(index=False)
    ]
)

product_map = {
    code: index
    for index, code in enumerate(products["StockCode"], start=1)
}

print("Products inserted:", len(products))

# ==========================================
# 6. POPULATE DATE DIMENSION
# ==========================================

dates = sorted(df["full_date"].unique())

date_rows = []

for date in dates:
    date_value = pd.Timestamp(date)

    date_rows.append((
        date,
        date_value.year,
        date_value.month,
        date_value.day
    ))

cursor.executemany(
    """
    INSERT INTO dim_date (full_date, year, month, day)
    VALUES (?, ?, ?, ?)
    """,
    date_rows
)

date_map = {
    date: index
    for index, date in enumerate(dates, start=1)
}

print("Dates inserted:", len(dates))

# ==========================================
# 7. POPULATE COUNTRY DIMENSION
# ==========================================

countries = sorted(df["Country"].unique())

cursor.executemany(
    "INSERT INTO dim_country (country_name) VALUES (?)",
    [(country,) for country in countries]
)

country_map = {
    country: index
    for index, country in enumerate(countries, start=1)
}

print("Countries inserted:", len(countries))

# ==========================================
# 8. PREPARE FACT TABLE RECORDS
# ==========================================

df["customer_key"] = df["Customer ID"].map(customer_map)
df["product_key"] = df["StockCode"].map(product_map)
df["date_key"] = df["full_date"].map(date_map)
df["country_key"] = df["Country"].map(country_map)

fact_columns = [
    "Invoice",
    "customer_key",
    "product_key",
    "date_key",
    "country_key",
    "Quantity",
    "Price",
    "TotalAmount"
]

fact_data = df[fact_columns]

# ==========================================
# 9. INSERT FACT TABLE IN BATCHES
# ==========================================

insert_query = """
INSERT INTO fact_sales (
    invoice,
    customer_key,
    product_key,
    date_key,
    country_key,
    quantity,
    price,
    total_amount
)
VALUES (?, ?, ?, ?, ?, ?, ?, ?)
"""

batch_size = 10000

for start in range(0, len(fact_data), batch_size):
    batch = fact_data.iloc[start:start + batch_size]

    cursor.executemany(
        insert_query,
        batch.itertuples(index=False, name=None)
    )

    print(
        f"Inserted {min(start + batch_size, len(fact_data))}"
        f" / {len(fact_data)} sales records"
    )

# ==========================================
# 10. VERIFY DATABASE RECORD COUNTS
# ==========================================

conn.commit()

print("\n========== DATABASE SUMMARY ==========")

tables = [
    "dim_customer",
    "dim_product",
    "dim_date",
    "dim_country",
    "fact_sales"
]

for table in tables:
    cursor.execute(f"SELECT COUNT(*) FROM {table}")
    count = cursor.fetchone()[0]

    print(f"{table}: {count}")

# Check foreign key violations
cursor.execute("PRAGMA foreign_key_check")
violations = cursor.fetchall()

print("\nForeign key violations:", len(violations))

conn.close()

print("\nDatabase created successfully!")
print("Database location:", database_file)
