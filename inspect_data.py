
import pandas as pd

file_path = "data/clean/transactions_cleaned.csv"

df = pd.read_csv(file_path)

print("========== CLEANED DATA VALIDATION ==========")

print("\n1. Dataset shape:")
print(df.shape)

print("\n2. Missing Customer IDs:")
print(df["Customer ID"].isna().sum())

print("\n3. Duplicate rows:")
print(df.duplicated().sum())

print("\n4. Cancellation invoices:")
print(
    df["Invoice"].astype(str).str.startswith("C").sum()
)

print("\n5. Invalid quantities:")
print((df["Quantity"] <= 0).sum())

print("\n6. Invalid prices:")
print((df["Price"] <= 0).sum())

print("\n7. TotalAmount verification:")
expected_amount = df["Quantity"] * df["Price"]

print(
    "Incorrect TotalAmount values:",
    (~(df["TotalAmount"].round(6) ==
       expected_amount.round(6))).sum()
)

print("\n8. Missing descriptions:")
print(df["Description"].isna().sum())

print("\nValidation completed!")

# import pandas as pd
# from pathlib import Path

# file_path = Path("data/raw/online_retail_II.xlsx")

# # Load the complete dataset
# df = pd.read_excel(file_path)

# print("========== DATASET OVERVIEW ==========")
# print("Total rows and columns:", df.shape)

# print("\n========== FIRST 5 ROWS ==========")
# print(df.head())

# print("\n========== DATA TYPES ==========")
# print(df.dtypes)

# print("\n========== MISSING VALUES ==========")
# print(df.isnull().sum())

# print("\n========== DUPLICATE ROWS ==========")
# print("Duplicate rows:", df.duplicated().sum())

# print("\n========== NUMERIC SUMMARY ==========")
# print(df[["Quantity", "Price"]].describe())

# print("\n========== DATE RANGE ==========")
# print("Earliest date:", df["InvoiceDate"].min())
# print("Latest date:", df["InvoiceDate"].max())

# print("\n========== DATA QUALITY CHECKS ==========")
# print("Negative quantities:", (df["Quantity"] < 0).sum())
# print("Zero quantities:", (df["Quantity"] == 0).sum())
# print("Negative prices:", (df["Price"] < 0).sum())
# print("Zero prices:", (df["Price"] == 0).sum())

# print("\n========== INVOICE CHECK ==========")
# print(
#     "Invoices beginning with C:",
#     df["Invoice"].astype(str).str.startswith("C").sum()
# )

# print("\nDataset inspection completed!")
