import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent

# Input and output paths
INPUT_FILE = BASE_DIR / "reports" / "sql_results" / "customer_rfm.csv"
OUTPUT_DIR = BASE_DIR / "reports"

# Load customer RFM data
rfm = pd.read_csv(INPUT_FILE)

# Display basic information
print("RFM Dataset Shape:", rfm.shape)
print("\nFirst 5 records:")
print(rfm.head())

# Display summary statistics
print("\nRFM Summary:")
print(rfm[["recency", "frequency", "monetary"]].describe())

# Save a copy for the next stage
output_file = OUTPUT_DIR / "rfm_customer_data.csv"
rfm.to_csv(output_file, index=False)

print("\nRFM data loaded and saved successfully!")
print("Saved at:", output_file)

#---------------------

# --------------------------------
# RFM Scoring
# --------------------------------

# Calculate percentile-based scores
rfm["R_score"] = (
    6 - np.ceil(rfm["recency"].rank(pct=True) * 5)
).astype(int)

rfm["F_score"] = (
    np.ceil(rfm["frequency"].rank(pct=True) * 5)
).astype(int)

rfm["M_score"] = (
    np.ceil(rfm["monetary"].rank(pct=True) * 5)
).astype(int)

# Combine individual scores
rfm["RFM_Score"] = (
    rfm["R_score"].astype(str) +
    rfm["F_score"].astype(str) +
    rfm["M_score"].astype(str)
)

# Calculate total score
rfm["RFM_Total"] = (
    rfm["R_score"] +
    rfm["F_score"] +
    rfm["M_score"]
)

# Display scored customer data
print("\nFirst 10 Scored Customers:")
print(rfm.head(10))

print("\nRFM Score Distribution:")
print(rfm[["R_score", "F_score", "M_score"]].apply(
    pd.Series.value_counts
).fillna(0).astype(int))

#----------------

# --------------------------------
# Customer Segmentation
# --------------------------------

conditions = [
    # Champions
    (rfm["R_score"] >= 4) &
    (rfm["F_score"] >= 4) &
    (rfm["M_score"] >= 4),

    # At Risk
    (rfm["R_score"] <= 2) &
    (rfm["F_score"] >= 3),

    # Loyal Customers
    (rfm["R_score"] >= 3) &
    (rfm["F_score"] >= 4),

    # Potential Loyalists
    (rfm["R_score"] >= 4) &
    (rfm["F_score"].between(2, 3)),

    # New Customers
    (rfm["R_score"] >= 4) &
    (rfm["F_score"] == 1),

    # Big Spenders
    (rfm["M_score"] >= 4),

    # Lost Customers
    (rfm["R_score"] <= 2) &
    (rfm["F_score"] <= 2)
]

segment_names = [
    "Champions",
    "At Risk",
    "Loyal Customers",
    "Potential Loyalists",
    "New Customers",
    "Big Spenders",
    "Lost Customers"
]

# Assign one segment to each customer
rfm["Customer_Segment"] = np.select(
    conditions,
    segment_names,
    default="Others"
)

# Display segment counts
print("\nCustomer Segment Distribution:")
print(rfm["Customer_Segment"].value_counts())

# Calculate segment percentages
segment_summary = (
    rfm["Customer_Segment"]
    .value_counts()
    .reset_index()
)

segment_summary.columns = ["Customer_Segment", "Customer_Count"]

segment_summary["Percentage"] = (
    segment_summary["Customer_Count"] /
    len(rfm) * 100
).round(2)

print("\nSegment Summary:")
print(segment_summary)

# Save customer segmentation results
rfm.to_csv(output_file, index=False)

segment_summary.to_csv(
    OUTPUT_DIR / "customer_segment_summary.csv",
    index=False
)

print("\nCustomer segmentation completed successfully!")
#---------------------------
# Save scored RFM data
output_file = OUTPUT_DIR / "rfm_customer_data.csv"
rfm.to_csv(output_file, index=False)

print("\nRFM scoring completed successfully!")
print("Saved at:", output_file)

#----------------------

# --------------------------------
# Chart 5: Customer Segment Distribution
# --------------------------------

# Create horizontal bar chart
plt.figure(figsize=(11, 7))

plt.barh(
    segment_summary["Customer_Segment"],
    segment_summary["Customer_Count"]
)

plt.title("Customer Segment Distribution")
plt.xlabel("Number of Customers")
plt.ylabel("Customer Segment")

plt.grid(axis="x", linestyle="--", alpha=0.5)
plt.tight_layout()

# Save chart
chart_path = OUTPUT_DIR / "customer_segment_distribution.png"

plt.savefig(chart_path, dpi=300)
plt.show()

print("\nCustomer segment chart saved successfully!")
print("Location:", chart_path)
