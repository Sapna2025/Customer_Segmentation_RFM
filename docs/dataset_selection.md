
# Dataset Selection and Justification

## 1. Introduction

Selecting the right dataset is an important step in a data analytics project.

For this project, different retail datasets were considered based on their suitability for customer segmentation, transaction analysis, and RFM analysis.

## 2. Datasets Considered

| Dataset | Description | Suitability |
|---|---|---|
| UCI Online Retail II | Retail transaction data containing customer, product, invoice, date, and price information | Highly suitable |
| UCI Online Retail | Retail transaction data with similar customer and product information | Suitable |
| Brazilian E-Commerce Public Dataset by Olist | E-commerce data containing orders, customers, products, payments, and other information | Suitable but requires combining multiple tables |

## 3. Selected Dataset

**Dataset Name:** Online Retail II

**Source:** UCI Machine Learning Repository

**Dataset ID:** 502

**URL:** https://archive.ics.uci.edu/dataset/502/online+retail+ii

## 4. Reasons for Selection

Online Retail II was selected for the following reasons:

- Contains real-world retail transaction records.
- Provides customer identification information.
- Includes invoice dates needed to calculate Recency.
- Contains invoice numbers needed to calculate Frequency.
- Includes quantity and unit price needed to calculate Monetary value.
- Supports customer segmentation and sales analysis.
- Provides country information for geographical analysis.

## 5. Why It Is Suitable for RFM Analysis

RFM analysis requires three important measurements:

- **Recency:** Calculated using InvoiceDate.
- **Frequency:** Calculated using distinct InvoiceNo values.
- **Monetary:** Calculated using Quantity multiplied by UnitPrice for valid sales transactions.

The selected dataset provides the required transaction information for these calculations.

## 6. Final Decision

Online Retail II was selected because its transaction-level structure provides the necessary information for customer-level RFM analysis, sales performance analysis, and customer segmentation.
