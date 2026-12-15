
import pandas as pd
from pathlib import Path

# ==========================================
# 1. DEFINE FILE PATHS
# ==========================================

input_file = Path("data/raw/online_retail_combined.csv")

clean_folder = Path("data/clean")
rejected_folder = Path("data/rejected")

# Create output folders if they do not exist
clean_folder.mkdir(parents=True, exist_ok=True)
rejected_folder.mkdir(parents=True, exist_ok=True)

clean_file = clean_folder / "transactions_cleaned.csv"
rejected_file = rejected_folder / "transactions_excluded.csv"
log_file = clean_folder / "data_quality_log.csv"


# ==========================================
# 2. LOAD THE COMBINED DATASET
# ==========================================

df = pd.read_csv(
    input_file,
    dtype={
        "Invoice": "string",
        "StockCode": "string"
    },
    parse_dates=["InvoiceDate"]
)

initial_rows = len(df)

print("Original dataset rows:", initial_rows)


# ==========================================
# 3. REMOVE EXACT DUPLICATES
# ==========================================

duplicate_mask = df.duplicated(keep="first")

duplicates = df[duplicate_mask].copy()
duplicates["ExclusionReason"] = "Exact duplicate row"

df = df[~duplicate_mask].copy()

duplicate_count = len(duplicates)

print("Exact duplicate rows removed:", duplicate_count)


# ==========================================
# 4. IDENTIFY RECORDS TO EXCLUDE
# ==========================================

# Identify different data quality issues
missing_customer = df["Customer ID"].isna()

cancellation = df["Invoice"].str.startswith(
    "C", na=False
)

invalid_quantity = df["Quantity"] <= 0

invalid_price = df["Price"] <= 0

# Store the individual issue counts
issue_counts = {
    "Missing Customer ID": int(missing_customer.sum()),
    "Cancellation Invoice": int(cancellation.sum()),
    "Non-positive Quantity": int(invalid_quantity.sum()),
    "Non-positive Price": int(invalid_price.sum())
}

# Build exclusion reasons for each record
reasons = pd.Series("", index=df.index, dtype="string")

checks = [
    (missing_customer, "Missing Customer ID"),
    (cancellation, "Cancellation Invoice"),
    (invalid_quantity, "Non-positive Quantity"),
    (invalid_price, "Non-positive Price")
]

for mask, reason in checks:
    reasons.loc[mask] = reasons.loc[mask].apply(
        lambda existing: (
            existing + "; " + reason if existing else reason
        )
    )

# Separate valid and excluded records
exclude_mask = reasons != ""

excluded = df[exclude_mask].copy()
excluded["ExclusionReason"] = reasons[exclude_mask]

cleaned = df[~exclude_mask].copy()


# ==========================================
# 5. ADD TOTAL AMOUNT COLUMN
# ==========================================

cleaned["TotalAmount"] = (
    cleaned["Quantity"] * cleaned["Price"]
)


# Convert Customer ID to an integer identifier
cleaned["Customer ID"] = pd.to_numeric(
    cleaned["Customer ID"]
).astype("Int64")


# ==========================================
# 6. COMBINE ALL EXCLUDED RECORDS
# ==========================================

all_excluded = pd.concat(
    [duplicates, excluded],
    ignore_index=True
)

# Number of records excluded after duplicate removal
excluded_after_duplicates = len(excluded)

total_excluded = len(all_excluded)


# ==========================================
# 7. CREATE DATA QUALITY LOG
# ==========================================

log_data = [
    {
        "Check": "Original rows",
        "Records": initial_rows
    },
    {
        "Check": "Exact duplicate rows",
        "Records": duplicate_count
    },
    {
        "Check": "Rows after duplicate removal",
        "Records": initial_rows - duplicate_count
    }
]

for issue, count in issue_counts.items():
    log_data.append({
        "Check": issue,
        "Records": count
    })

log_data.extend([
    {
        "Check": "Excluded after duplicate removal",
        "Records": excluded_after_duplicates
    },
    {
        "Check": "Total excluded records",
        "Records": total_excluded
    },
    {
        "Check": "Final cleaned records",
        "Records": len(cleaned)
    }
])

quality_log = pd.DataFrame(log_data)


# ==========================================
# 8. SAVE OUTPUT FILES
# ==========================================

cleaned.to_csv(clean_file, index=False)

all_excluded.to_csv(rejected_file, index=False)

quality_log.to_csv(log_file, index=False)


# ==========================================
# 9. DISPLAY FINAL RESULTS
# ==========================================

print("\n========== CLEANING SUMMARY ==========")

print("Original rows:", initial_rows)
print("Duplicate rows:", duplicate_count)

print("\nIndividual exclusion checks:")
for issue, count in issue_counts.items():
    print(f"{issue}: {count}")

print("\nExcluded after duplicate removal:",
      excluded_after_duplicates)

print("Total excluded records:", total_excluded)
print("Final cleaned records:", len(cleaned))

print("\n========== SAVED FILES ==========")
print("Cleaned data:", clean_file)
print("Excluded data:", rejected_file)
print("Quality log:", log_file)

print("\nData cleaning completed successfully!")
