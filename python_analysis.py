
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Get project folder
BASE_DIR = Path(__file__).resolve().parent

# File paths
INPUT_FILE = BASE_DIR / "reports" / "sql_results" / "monthly_revenue.csv"
OUTPUT_DIR = BASE_DIR / "reports" / "charts"

# Create charts folder if needed
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load monthly revenue data
df = pd.read_csv(INPUT_FILE)

# Create a proper date column
df["date"] = pd.to_datetime(
    df["year"].astype(str) + "-" +
    df["month"].astype(str) + "-01"
)

# Sort data by date
df = df.sort_values("date")

# Create line chart
plt.figure(figsize=(12, 6))

plt.plot(
    df["date"],
    df["monthly_revenue"],
    marker="o",
    linewidth=2
)

plt.title("Monthly Revenue Trend (2009–2011)")
plt.xlabel("Month")
plt.ylabel("Revenue (GBP)")
plt.xticks(rotation=45)
plt.grid(True, linestyle="--", alpha=0.5)

plt.tight_layout()

# Save chart
chart_path = OUTPUT_DIR / "monthly_revenue_trend.png"
plt.savefig(chart_path, dpi=300)

plt.show()

print("Monthly revenue chart saved successfully!")
print("Location:", chart_path)

#------------------------

# --------------------------------
# Chart 2: Top 10 Countries by Revenue
# --------------------------------

# Load country revenue data
country_df = pd.read_csv(
    BASE_DIR / "reports" / "sql_results" / "revenue_by_country.csv"
)

# Select top 10 countries
top_countries = country_df.head(10).sort_values(
    by="revenue",
    ascending=True
)

# Create horizontal bar chart
plt.figure(figsize=(11, 7))

plt.barh(
    top_countries["country_name"],
    top_countries["revenue"]
)

plt.title("Top 10 Countries by Revenue")
plt.xlabel("Revenue (GBP)")
plt.ylabel("Country")

plt.grid(axis="x", linestyle="--", alpha=0.5)
plt.tight_layout()

# Save chart
country_chart_path = OUTPUT_DIR / "top_10_countries.png"
plt.savefig(country_chart_path, dpi=300)

plt.show()

print("Top 10 countries chart saved successfully!")

#-------------------------

# --------------------------------
# Chart 3: Top 10 Customers by Revenue
# --------------------------------

# Load customer revenue data
customer_df = pd.read_csv(
    BASE_DIR / "reports" / "sql_results" / "top_customers.csv"
)

# Sort customers by revenue
top_customers = customer_df.sort_values(
    by="revenue",
    ascending=True
)

# Create horizontal bar chart
plt.figure(figsize=(11, 7))

plt.barh(
    top_customers["customer_id"].astype(str),
    top_customers["revenue"]
)

plt.title("Top 10 Customers by Revenue")
plt.xlabel("Revenue (GBP)")
plt.ylabel("Customer ID")

plt.grid(axis="x", linestyle="--", alpha=0.5)
plt.tight_layout()

# Save chart
customer_chart_path = OUTPUT_DIR / "top_10_customers.png"
plt.savefig(customer_chart_path, dpi=300)

plt.show()

print("Top 10 customers chart saved successfully!")

#--------------------

# --------------------------------
# Chart 4: Top 10 Products by Revenue
# --------------------------------

# Load product revenue data
product_df = pd.read_csv(
    BASE_DIR / "reports" / "sql_results" / "top_products.csv"
)

# Sort products by revenue
top_products = product_df.sort_values(
    by="revenue",
    ascending=True
)

# Create horizontal bar chart
plt.figure(figsize=(12, 8))

plt.barh(
    top_products["stock_code"].astype(str),
    top_products["revenue"]
)

plt.title("Top 10 Products by Revenue")
plt.xlabel("Revenue (GBP)")
plt.ylabel("Product Stock Code")

plt.grid(axis="x", linestyle="--", alpha=0.5)
plt.tight_layout()

# Save chart
product_chart_path = OUTPUT_DIR / "top_10_products.png"
plt.savefig(product_chart_path, dpi=300)

plt.show()

print("Top 10 products chart saved successfully!")
