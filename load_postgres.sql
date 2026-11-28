\encoding UTF8
\set ON_ERROR_STOP on
-- Izvorna (operativna) baza: blagajnički podaci dviju trgovina, očišćeno i anonimizirano
-- Pokretanje iz mape u kojoj je ova datoteka:
--   psql -d <baza> -f load_postgres.sql
-- Iznosi su u EUR.

DROP SCHEMA IF EXISTS pos CASCADE;
CREATE SCHEMA pos;
SET search_path TO pos;

CREATE TABLE store (
    store_id      smallint PRIMARY KEY,
    store_name    varchar(30) NOT NULL
);

CREATE TABLE cashier (
    store_id      smallint NOT NULL REFERENCES store,
    cashier_code  char(2)  NOT NULL,
    cashier_name  varchar(30) NOT NULL,
    PRIMARY KEY (store_id, cashier_code)
);

CREATE TABLE supplier (
    supplier_id   integer PRIMARY KEY,
    supplier_name varchar(40) NOT NULL,
    supplier_type varchar(60) NOT NULL,
    country       varchar(20)
);

CREATE TABLE tax_group (
    tax_group     char(1) PRIMARY KEY,
    description   varchar(60) NOT NULL
);

CREATE TABLE product (
    store_id       smallint    NOT NULL REFERENCES store,
    product_code   varchar(13) NOT NULL,          -- šifra iz blagajne (EAN ili interna šifra)
    product_name   varchar(40) NOT NULL,
    ean            varchar(13),                   -- samo valjani EAN-8/EAN-13, inače NULL
    unit           varchar(3)  NOT NULL CHECK (unit IN ('KOM', 'KG')),
    retail_price   numeric(10,2) NOT NULL,        -- zadnja maloprodajna cijena u šifrarniku
    purchase_price numeric(12,4) NOT NULL,        -- zadnja nabavna cijena u šifrarniku
    supplier_id    integer     NOT NULL REFERENCES supplier,
    PRIMARY KEY (store_id, product_code)
);

CREATE TABLE receipt (
    store_id       smallint NOT NULL REFERENCES store,
    receipt_no     integer  NOT NULL,
    receipt_date   date     NOT NULL,
    receipt_time   time     NOT NULL,
    total_amount   numeric(12,2) NOT NULL,
    payment_method varchar(10) NOT NULL,
    cashier_code   char(2)  NOT NULL,
    PRIMARY KEY (store_id, receipt_no),
    FOREIGN KEY (store_id, cashier_code) REFERENCES cashier
);

CREATE TABLE receipt_line (
    store_id       smallint NOT NULL,
    receipt_no     integer  NOT NULL,
    line_no        smallint NOT NULL,
    product_code   varchar(13) NOT NULL,
    quantity       numeric(10,3) NOT NULL,        -- negativno = storno
    unit           varchar(3) NOT NULL,
    unit_price     numeric(12,4) NOT NULL,        -- cijena u trenutku prodaje (4 dec. zbog preračuna u EUR)
    line_amount    numeric(12,2) NOT NULL,
    tax_group      char(1) NOT NULL REFERENCES tax_group,
    purchase_value numeric(12,2) NOT NULL,        -- nabavna vrijednost stavke
    PRIMARY KEY (store_id, receipt_no, line_no),
    FOREIGN KEY (store_id, receipt_no)   REFERENCES receipt,
    FOREIGN KEY (store_id, product_code) REFERENCES product
);

\copy store        FROM 'data/store.csv'        WITH (FORMAT csv, HEADER true)
\copy cashier      FROM 'data/cashier.csv'      WITH (FORMAT csv, HEADER true)
\copy supplier     FROM 'data/supplier.csv'     WITH (FORMAT csv, HEADER true)
\copy tax_group    FROM 'data/tax_group.csv'    WITH (FORMAT csv, HEADER true)
\copy product      FROM 'data/product.csv'      WITH (FORMAT csv, HEADER true)
\copy receipt      FROM 'data/receipt.csv'      WITH (FORMAT csv, HEADER true)
\copy receipt_line FROM 'data/receipt_line.csv' WITH (FORMAT csv, HEADER true)

ANALYZE;

SELECT 'store' AS tablica, count(*) FROM store
UNION ALL SELECT 'cashier', count(*) FROM cashier
UNION ALL SELECT 'supplier', count(*) FROM supplier
UNION ALL SELECT 'product', count(*) FROM product
UNION ALL SELECT 'receipt', count(*) FROM receipt
UNION ALL SELECT 'receipt_line', count(*) FROM receipt_line;
