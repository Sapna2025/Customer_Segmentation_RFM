
-- ==========================================
-- CUSTOMER SEGMENTATION RFM
-- STAR SCHEMA DATABASE DESIGN
-- ==========================================

-- Enable foreign key constraints
PRAGMA foreign_keys = ON;


-- ==========================================
-- 1. CUSTOMER DIMENSION
-- ==========================================

CREATE TABLE IF NOT EXISTS dim_customer (
    customer_key INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL UNIQUE
);


-- ==========================================
-- 2. PRODUCT DIMENSION
-- ==========================================

CREATE TABLE IF NOT EXISTS dim_product (
    product_key INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_code TEXT NOT NULL UNIQUE,
    description TEXT
);


-- ==========================================
-- 3. DATE DIMENSION
-- ==========================================

CREATE TABLE IF NOT EXISTS dim_date (
    date_key INTEGER PRIMARY KEY AUTOINCREMENT,
    full_date TEXT NOT NULL UNIQUE,
    year INTEGER NOT NULL,
    month INTEGER NOT NULL,
    day INTEGER NOT NULL,

    CHECK (month BETWEEN 1 AND 12),
    CHECK (day BETWEEN 1 AND 31)
);


-- ==========================================
-- 4. COUNTRY DIMENSION
-- ==========================================

CREATE TABLE IF NOT EXISTS dim_country (
    country_key INTEGER PRIMARY KEY AUTOINCREMENT,
    country_name TEXT NOT NULL UNIQUE
);


-- ==========================================
-- 5. SALES FACT TABLE
-- ==========================================

CREATE TABLE IF NOT EXISTS fact_sales (
    sales_key INTEGER PRIMARY KEY AUTOINCREMENT,

    invoice TEXT NOT NULL,

    customer_key INTEGER NOT NULL,
    product_key INTEGER NOT NULL,
    date_key INTEGER NOT NULL,
    country_key INTEGER NOT NULL,

    quantity INTEGER NOT NULL,
    price REAL NOT NULL,
    total_amount REAL NOT NULL,

    FOREIGN KEY (customer_key)
        REFERENCES dim_customer(customer_key),

    FOREIGN KEY (product_key)
        REFERENCES dim_product(product_key),

    FOREIGN KEY (date_key)
        REFERENCES dim_date(date_key),

    FOREIGN KEY (country_key)
        REFERENCES dim_country(country_key),

    CHECK (quantity > 0),
    CHECK (price > 0),
    CHECK (total_amount > 0)
);

-- ==========================================
-- END OF SCHEMA
-- ==========================================
