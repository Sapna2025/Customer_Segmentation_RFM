
import streamlit as st
import pandas as pd
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = PROJECT_ROOT / "data" / "clean" / "transactions_cleaned.csv"
RFM_PATH = PROJECT_ROOT / "reports" / "rfm_customer_data.csv"
SEGMENT_PATH = PROJECT_ROOT / "reports" / "customer_segment_summary.csv"


# ==========================================
# 2. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Customer Segmentation Dashboard",
    page_icon="📊",
    layout="wide"
)


# ==========================================
# 3. DASHBOARD TITLE
# ==========================================

st.title("📊 Customer Segmentation & RFM Analysis")
st.write("Online Retail II Dataset | 2009–2011")


# ==========================================
# 4. LOAD DATASETS
# ==========================================

@st.cache_data
def load_data():

    transactions = pd.read_csv(DATA_PATH)

    transactions["InvoiceDate"] = pd.to_datetime(
        transactions["InvoiceDate"]
    )

    rfm = pd.read_csv(RFM_PATH)

    segments = pd.read_csv(SEGMENT_PATH)

    return transactions, rfm, segments


df, rfm, segment_summary = load_data()

st.success("All datasets loaded successfully!")


# ==========================================
# 5. BUSINESS OVERVIEW - KPIs
# ==========================================

total_revenue = df["TotalAmount"].sum()
total_customers = df["Customer ID"].nunique()
total_invoices = df["Invoice"].nunique()
total_products = df["StockCode"].nunique()

st.subheader("Business Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Revenue", f"£{total_revenue:,.2f}")
col2.metric("Total Customers", f"{total_customers:,}")
col3.metric("Total Invoices", f"{total_invoices:,}")
col4.metric("Total Products", f"{total_products:,}")


# ==========================================
# 6. SIDEBAR FILTERS
# ==========================================

st.sidebar.header("Dashboard Filters")

# Date Filter

min_date = df["InvoiceDate"].min().date()
max_date = df["InvoiceDate"].max().date()

selected_dates = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Country Filter

countries = sorted(df["Country"].unique())

selected_countries = st.sidebar.multiselect(
    "Select Countries",
    options=countries,
    default=countries
)


# ==========================================
# 7. APPLY FILTERS
# ==========================================

if len(selected_dates) == 2:

    start_date, end_date = selected_dates

    filtered_df = df[
        (df["InvoiceDate"].dt.date >= start_date) &
        (df["InvoiceDate"].dt.date <= end_date) &
        (df["Country"].isin(selected_countries))
    ]

else:

    filtered_df = df.iloc[0:0].copy()


# ==========================================
# 8. FILTERED TRANSACTION DATA
# ==========================================

st.subheader("Filtered Transaction Data")

st.write(
    f"Records after filtering: {len(filtered_df):,}"
)

st.dataframe(
    filtered_df.head(100),
    use_container_width=True
)


# ==========================================
# 9. REVENUE ANALYSIS
# ==========================================

st.subheader("Revenue Analysis")

if not filtered_df.empty:

    # Create a copy
    filtered_df = filtered_df.copy()

    # Monthly Revenue Trend

    filtered_df["Year_Month"] = (
        filtered_df["InvoiceDate"]
        .dt.to_period("M")
        .astype(str)
    )

    monthly_revenue = (
        filtered_df.groupby("Year_Month")["TotalAmount"]
        .sum()
        .reset_index()
    )

    st.write("### Monthly Revenue Trend")

    if len(monthly_revenue) > 1:

        st.line_chart(
            monthly_revenue.set_index("Year_Month")["TotalAmount"]
        )

    else:

        st.bar_chart(
            monthly_revenue.set_index("Year_Month")["TotalAmount"]
        )

    # Country-wise Revenue

    country_revenue = (
        filtered_df.groupby("Country")["TotalAmount"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    st.write("### Top 10 Countries by Revenue")

    st.bar_chart(country_revenue)

else:

    st.warning("No transactions found for the selected filters.")


# ==========================================
# 10. CUSTOMER AND PRODUCT ANALYSIS
# ==========================================

st.subheader("Customer and Product Analysis")

if not filtered_df.empty:

    # Top 10 Customers

    customer_revenue = (
        filtered_df.groupby("Customer ID")["TotalAmount"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    st.write("### Top 10 Customers by Revenue")

    customer_revenue.index = customer_revenue.index.astype(str)

    st.bar_chart(customer_revenue)

    # Top 10 Products

    product_revenue = (
        filtered_df.groupby("StockCode")
        .agg(
            Revenue=("TotalAmount", "sum"),
            Description=("Description", lambda x: x.mode().iloc[0])
        )
        .reset_index()
        .sort_values(
            by="Revenue",
            ascending=False
        )
    )

    # Exclude Manual and Postage

    product_revenue = product_revenue[
        ~product_revenue["StockCode"].isin(["M", "POST"])
    ]

    top_10_products = product_revenue.head(10)

    st.write("### Top 10 Products by Revenue")

    product_chart = top_10_products.set_index(
        "Description"
    )["Revenue"]

    st.bar_chart(product_chart)

else:

    st.info("No customer or product data available for these filters.")


# ==========================================
# 11. CUSTOMER SEGMENTATION ANALYSIS
# ==========================================

st.subheader("Customer Segmentation Analysis")

if not segment_summary.empty:

    # Customer Segment Distribution

    st.write("### Customer Segment Distribution")

    segment_chart = segment_summary.set_index(
        "Segment"
    )["Customer_Count"]

    st.bar_chart(segment_chart)

    # Segment Summary Table

    st.write("### Customer Segment Summary")

    st.dataframe(
        segment_summary,
        use_container_width=True
    )

else:

    st.warning("Customer segmentation data is unavailable.")


# ==========================================
# 12. RFM CUSTOMER DETAILS
# ==========================================

st.subheader("RFM Customer Details")

customer_ids = sorted(rfm["Customer ID"].unique())

selected_customer = st.selectbox(
    "Select Customer ID",
    options=customer_ids
)

# Selected Customer Information

customer_details = rfm[
    rfm["Customer ID"] == selected_customer
]

st.write("### Selected Customer Information")

st.dataframe(
    customer_details,
    use_container_width=True
)


# ==========================================
# 13. CSV DOWNLOADS
# ==========================================

st.subheader("Download Reports")

col1, col2 = st.columns(2)

# Download RFM Data

with col1:

    rfm_csv = rfm.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="Download RFM Customer Data",
        data=rfm_csv,
        file_name="rfm_customer_data.csv",
        mime="text/csv"
    )


# Download Segment Summary

with col2:

    summary_csv = segment_summary.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="Download Segment Summary",
        data=summary_csv,
        file_name="customer_segment_summary.csv",
        mime="text/csv"
    )


# ==========================================
# 14. DASHBOARD FOOTER
# ==========================================

st.divider()

st.caption(
    "Customer Segmentation Using RFM Analysis | "
    "Online Retail II Dataset | Python, Pandas and Streamlit"
)
