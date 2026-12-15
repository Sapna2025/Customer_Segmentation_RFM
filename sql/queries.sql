
-- ==========================================
-- CUSTOMER SEGMENTATION RFM
-- SQL ANALYSIS QUERIES
-- ==========================================

-- 1. OVERALL BUSINESS KPIs

SELECT
    COUNT(*) AS total_transactions,
    COUNT(DISTINCT invoice) AS total_invoices,
    COUNT(DISTINCT customer_key) AS total_customers,
    SUM(quantity) AS total_quantity_sold,
    ROUND(SUM(total_amount), 2) AS total_revenue,
    ROUND(AVG(total_amount), 2) AS average_transaction_value
FROM fact_sales;


-- 2. MONTHLY REVENUE TREND

SELECT
    d.year,
    d.month,
    ROUND(SUM(f.total_amount), 2) AS monthly_revenue
FROM fact_sales f
JOIN dim_date d
    ON f.date_key = d.date_key
GROUP BY d.year, d.month
ORDER BY d.year, d.month;


-- 3. TOP 10 CUSTOMERS BY REVENUE

SELECT
    c.customer_id,
    ROUND(SUM(f.total_amount), 2) AS total_spending,
    COUNT(DISTINCT f.invoice) AS total_orders
FROM fact_sales f
JOIN dim_customer c
    ON f.customer_key = c.customer_key
GROUP BY c.customer_id
ORDER BY total_spending DESC
LIMIT 10;


-- 4. REVENUE BY COUNTRY

SELECT
    co.country_name,
    ROUND(SUM(f.total_amount), 2) AS total_revenue,
    COUNT(DISTINCT f.invoice) AS total_orders
FROM fact_sales f
JOIN dim_country co
    ON f.country_key = co.country_key
GROUP BY co.country_name
ORDER BY total_revenue DESC;


-- 5. TOP 10 PRODUCTS BY REVENUE

SELECT
    p.stock_code,
    p.description,
    SUM(f.quantity) AS total_quantity,
    ROUND(SUM(f.total_amount), 2) AS total_revenue
FROM fact_sales f
JOIN dim_product p
    ON f.product_key = p.product_key
GROUP BY p.stock_code, p.description
ORDER BY total_revenue DESC
LIMIT 10;


-- 6. REPEAT VS ONE-TIME CUSTOMERS

WITH customer_orders AS (
    SELECT
        customer_key,
        COUNT(DISTINCT invoice) AS order_count
    FROM fact_sales
    GROUP BY customer_key
)

SELECT
    CASE
        WHEN order_count = 1 THEN 'One-time Customer'
        ELSE 'Repeat Customer'
    END AS customer_type,

    COUNT(*) AS number_of_customers

FROM customer_orders
GROUP BY customer_type;


-- 7. CUSTOMER RFM METRICS

-- Reference date = one day after the latest
-- transaction date in the dataset.

WITH customer_rfm AS (
    SELECT
        c.customer_id,

        CAST(
            julianday(
                (SELECT date(MAX(full_date), '+1 day')
                 FROM dim_date)
            )
            -
            julianday(MAX(d.full_date))
            AS INTEGER
        ) AS recency,

        COUNT(DISTINCT f.invoice) AS frequency,

        ROUND(SUM(f.total_amount), 2) AS monetary

    FROM fact_sales f

    JOIN dim_customer c
        ON f.customer_key = c.customer_key

    JOIN dim_date d
        ON f.date_key = d.date_key

    GROUP BY c.customer_id
)

SELECT *
FROM customer_rfm
ORDER BY monetary DESC;
