-- STAR SCHEMA: one fact table, fully denormalized dimensions.
CREATE TABLE dim_date (
    date_key      integer PRIMARY KEY,      -- YYYYMMDD
    full_date     date NOT NULL,
    day_of_month  smallint NOT NULL,
    day_of_week   smallint NOT NULL,        -- ISO: 1 = Monday ... 7 = Sunday
    day_name      varchar(10) NOT NULL,     -- 'Monday' ... 'Sunday'
    is_weekend    boolean NOT NULL,         -- true for Saturday and Sunday
    month_no      smallint NOT NULL,        -- 1-12
    month_name    varchar(10) NOT NULL,     -- 'January' ... 'December'
    quarter_no    smallint NOT NULL,        -- 1-4
    year_no       smallint NOT NULL
);
CREATE TABLE dim_time (
    time_key      smallint PRIMARY KEY,     -- hour of day
    hour          smallint NOT NULL,        -- 0-23
    day_part      varchar(10) NOT NULL      -- 'morning' (before 12), 'afternoon' (12-16), 'evening' (17 and later)
);
CREATE TABLE dim_store (
    store_key     smallint PRIMARY KEY,
    store_name    varchar(30) NOT NULL      -- 'Store 1', 'Store 2'
);
CREATE TABLE dim_cashier (
    cashier_key   smallint PRIMARY KEY,
    cashier_code  varchar(2) NOT NULL,
    cashier_name  varchar(30) NOT NULL,     -- unique across stores
    store_name    varchar(30) NOT NULL      -- store the cashier works in
);
CREATE TABLE dim_product (
    product_key         integer PRIMARY KEY,
    product_code        varchar(13) NOT NULL,   -- POS code, unique within a store
    product_name        varchar(40) NOT NULL,   -- in Croatian, upper case
    ean                 varchar(13),            -- valid EAN-8/EAN-13 or NULL; the same EAN can exist in both stores
    unit                varchar(3) NOT NULL,    -- 'PCS' (piece) or 'KG' (weighed goods)
    list_retail_price   numeric(10,2) NOT NULL, -- latest price in the product master
    list_purchase_price numeric(12,4) NOT NULL,
    store_name          varchar(30) NOT NULL,   -- store whose product master the product belongs to
    supplier_name       varchar(40) NOT NULL,
    supplier_type       varchar(12) NOT NULL,   -- 'wholesaler', 'bakery', 'unknown'
    supplier_country    varchar(20) NOT NULL
);
CREATE TABLE dim_tax_group (
    tax_group_key   smallint PRIMARY KEY,
    tax_group_code  char(1) NOT NULL,       -- 'A', 'B'
    description     varchar(60) NOT NULL
);
CREATE TABLE fact_sales (                   -- grain: one receipt line
    date_key       integer  NOT NULL REFERENCES dim_date,
    time_key       smallint NOT NULL REFERENCES dim_time,
    store_key      smallint NOT NULL REFERENCES dim_store,
    cashier_key    smallint NOT NULL REFERENCES dim_cashier,
    product_key    integer  NOT NULL REFERENCES dim_product,
    tax_group_key  smallint NOT NULL REFERENCES dim_tax_group,
    receipt_no     integer  NOT NULL,       -- receipt number, unique within a store
    line_no        smallint NOT NULL,
    quantity       numeric(10,3) NOT NULL,  -- negative = return
    unit_price     numeric(12,4) NOT NULL,  -- EUR
    sales_amount   numeric(12,2) NOT NULL,  -- EUR
    cost_amount    numeric(12,2) NOT NULL,  -- EUR, purchase value of the goods sold
    PRIMARY KEY (store_key, receipt_no, line_no)
);
