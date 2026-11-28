-- DATA VAULT 2.0 (raw vault): hubs hold business keys, links hold relationships,
-- satellites hold descriptive attributes. Hash keys are MD5 hex strings.
-- The vault was filled by a single load, so every satellite has exactly one row per parent key.
CREATE TABLE hub_store (
    store_hk       char(32) PRIMARY KEY,
    store_id       smallint NOT NULL UNIQUE,            -- business key
    load_dts       timestamp NOT NULL,
    record_source  varchar(20) NOT NULL
);
CREATE TABLE sat_store (
    store_hk       char(32) NOT NULL REFERENCES hub_store,
    load_dts       timestamp NOT NULL,
    store_name     varchar(30) NOT NULL,                -- 'Store 1', 'Store 2'
    hash_diff      char(32) NOT NULL,
    record_source  varchar(20) NOT NULL,
    PRIMARY KEY (store_hk, load_dts)
);
CREATE TABLE hub_cashier (
    cashier_hk     char(32) PRIMARY KEY,
    store_id       smallint NOT NULL,                   -- business key, part 1
    cashier_code   varchar(2) NOT NULL,                 -- business key, part 2
    load_dts       timestamp NOT NULL,
    record_source  varchar(20) NOT NULL,
    UNIQUE (store_id, cashier_code)
);
CREATE TABLE sat_cashier (
    cashier_hk     char(32) NOT NULL REFERENCES hub_cashier,
    load_dts       timestamp NOT NULL,
    cashier_name   varchar(30) NOT NULL,                -- unique across stores
    hash_diff      char(32) NOT NULL,
    record_source  varchar(20) NOT NULL,
    PRIMARY KEY (cashier_hk, load_dts)
);
CREATE TABLE link_cashier_store (                       -- store the cashier works in
    cashier_store_hk char(32) PRIMARY KEY,
    cashier_hk     char(32) NOT NULL REFERENCES hub_cashier,
    store_hk       char(32) NOT NULL REFERENCES hub_store,
    load_dts       timestamp NOT NULL,
    record_source  varchar(20) NOT NULL
);
CREATE TABLE hub_supplier (
    supplier_hk    char(32) PRIMARY KEY,
    supplier_id    integer NOT NULL UNIQUE,             -- business key
    load_dts       timestamp NOT NULL,
    record_source  varchar(20) NOT NULL
);
CREATE TABLE sat_supplier (
    supplier_hk      char(32) NOT NULL REFERENCES hub_supplier,
    load_dts         timestamp NOT NULL,
    supplier_name    varchar(40) NOT NULL,
    supplier_type    varchar(12) NOT NULL,              -- 'wholesaler', 'bakery', 'unknown'
    supplier_country varchar(20) NOT NULL,
    hash_diff        char(32) NOT NULL,
    record_source    varchar(20) NOT NULL,
    PRIMARY KEY (supplier_hk, load_dts)
);
CREATE TABLE hub_product (
    product_hk     char(32) PRIMARY KEY,
    store_id       smallint NOT NULL,                   -- business key, part 1: store whose product master the product belongs to
    product_code   varchar(13) NOT NULL,                -- business key, part 2: POS code, unique within a store
    load_dts       timestamp NOT NULL,
    record_source  varchar(20) NOT NULL,
    UNIQUE (store_id, product_code)
);
CREATE TABLE sat_product (
    product_hk          char(32) NOT NULL REFERENCES hub_product,
    load_dts            timestamp NOT NULL,
    product_name        varchar(40) NOT NULL,           -- in Croatian, upper case
    ean                 varchar(13),                    -- valid EAN-8/EAN-13 or NULL; the same EAN can exist in both stores
    unit                varchar(3) NOT NULL,            -- 'PCS' (piece) or 'KG' (weighed goods)
    list_retail_price   numeric(10,2) NOT NULL,         -- latest price in the product master
    list_purchase_price numeric(12,4) NOT NULL,
    hash_diff           char(32) NOT NULL,
    record_source       varchar(20) NOT NULL,
    PRIMARY KEY (product_hk, load_dts)
);
CREATE TABLE link_product_supplier (
    product_supplier_hk char(32) PRIMARY KEY,
    product_hk     char(32) NOT NULL REFERENCES hub_product,
    supplier_hk    char(32) NOT NULL REFERENCES hub_supplier,
    load_dts       timestamp NOT NULL,
    record_source  varchar(20) NOT NULL
);
CREATE TABLE link_product_store (                       -- store whose product master the product belongs to
    product_store_hk char(32) PRIMARY KEY,
    product_hk     char(32) NOT NULL REFERENCES hub_product,
    store_hk       char(32) NOT NULL REFERENCES hub_store,
    load_dts       timestamp NOT NULL,
    record_source  varchar(20) NOT NULL
);
CREATE TABLE hub_receipt (
    receipt_hk     char(32) PRIMARY KEY,
    store_id       smallint NOT NULL,                   -- business key, part 1
    receipt_no     integer NOT NULL,                    -- business key, part 2: receipt number, unique within a store
    load_dts       timestamp NOT NULL,
    record_source  varchar(20) NOT NULL,
    UNIQUE (store_id, receipt_no)
);
CREATE TABLE sat_receipt (
    receipt_hk     char(32) NOT NULL REFERENCES hub_receipt,
    load_dts       timestamp NOT NULL,
    receipt_date   date NOT NULL,
    receipt_hour   smallint NOT NULL,                   -- 0-23
    hash_diff      char(32) NOT NULL,
    record_source  varchar(20) NOT NULL,
    PRIMARY KEY (receipt_hk, load_dts)
);
CREATE TABLE link_receipt_store (
    receipt_store_hk char(32) PRIMARY KEY,
    receipt_hk     char(32) NOT NULL REFERENCES hub_receipt,
    store_hk       char(32) NOT NULL REFERENCES hub_store,
    load_dts       timestamp NOT NULL,
    record_source  varchar(20) NOT NULL
);
CREATE TABLE link_receipt_cashier (
    receipt_cashier_hk char(32) PRIMARY KEY,
    receipt_hk     char(32) NOT NULL REFERENCES hub_receipt,
    cashier_hk     char(32) NOT NULL REFERENCES hub_cashier,
    load_dts       timestamp NOT NULL,
    record_source  varchar(20) NOT NULL
);
CREATE TABLE link_receipt_line (                        -- one row per receipt line
    receipt_line_hk char(32) PRIMARY KEY,
    receipt_hk     char(32) NOT NULL REFERENCES hub_receipt,
    product_hk     char(32) NOT NULL REFERENCES hub_product,
    line_no        smallint NOT NULL,                   -- dependent child key
    load_dts       timestamp NOT NULL,
    record_source  varchar(20) NOT NULL
);
CREATE TABLE sat_receipt_line (
    receipt_line_hk char(32) NOT NULL REFERENCES link_receipt_line,
    load_dts       timestamp NOT NULL,
    quantity       numeric(10,3) NOT NULL,              -- negative = return
    unit_price     numeric(12,4) NOT NULL,              -- EUR
    sales_amount   numeric(12,2) NOT NULL,              -- EUR
    cost_amount    numeric(12,2) NOT NULL,              -- EUR, purchase value of the goods sold
    tax_group_code char(1) NOT NULL,                    -- 'A', 'B' (see ref_tax_group)
    hash_diff      char(32) NOT NULL,
    record_source  varchar(20) NOT NULL,
    PRIMARY KEY (receipt_line_hk, load_dts)
);
CREATE TABLE ref_tax_group (                            -- reference table
    tax_group_code char(1) PRIMARY KEY,                 -- 'A', 'B'
    description    varchar(60) NOT NULL
);
CREATE TABLE ref_calendar (                             -- reference table, one row per calendar day
    full_date     date PRIMARY KEY,
    day_of_month  smallint NOT NULL,
    day_of_week   smallint NOT NULL,                    -- ISO: 1 = Monday ... 7 = Sunday
    day_name      varchar(10) NOT NULL,                 -- 'Monday' ... 'Sunday'
    is_weekend    boolean NOT NULL,                     -- true for Saturday and Sunday
    month_no      smallint NOT NULL,                    -- 1-12
    month_name    varchar(10) NOT NULL,                 -- 'January' ... 'December'
    quarter_no    smallint NOT NULL,                    -- 1-4
    year_no       smallint NOT NULL
);
CREATE TABLE ref_day_part (                             -- reference table, one row per hour of day
    hour          smallint PRIMARY KEY,                 -- 0-23
    day_part      varchar(10) NOT NULL                  -- 'morning' (before 12), 'afternoon' (12-16), 'evening' (17 and later)
);
