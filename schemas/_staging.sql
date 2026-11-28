-- Shared staging views over the cleaned source schema (pos). English labels are assigned here
-- so that all three warehouse variants hold exactly the same values.
CREATE SCHEMA IF NOT EXISTS stg;
CREATE OR REPLACE VIEW stg.store AS
  SELECT store_id, 'Store ' || store_id AS store_name FROM pos.store;
CREATE OR REPLACE VIEW stg.cashier AS
  SELECT row_number() OVER (ORDER BY store_id, cashier_code)::smallint AS cashier_key, store_id,
         cashier_code::varchar(2) AS cashier_code, 'Cashier S' || store_id || '-' || cashier_code AS cashier_name
  FROM pos.cashier;
CREATE OR REPLACE VIEW stg.supplier AS
  SELECT supplier_id,
         replace(replace(replace(supplier_name, 'Veletrgovina', 'Wholesaler'), 'Pekara', 'Bakery'), 'Dobavljač T', 'Supplier S') AS supplier_name,
         CASE supplier_type WHEN 'veletrgovina' THEN 'wholesaler' WHEN 'pekara' THEN 'bakery' ELSE 'unknown' END AS supplier_type,
         'Croatia'::varchar(20) AS supplier_country
  FROM pos.supplier;
CREATE OR REPLACE VIEW stg.product AS
  SELECT row_number() OVER (ORDER BY store_id, product_code)::int AS product_key, store_id, product_code, product_name, ean,
         CASE unit WHEN 'KOM' THEN 'PCS' ELSE unit END AS unit, retail_price, purchase_price, supplier_id
  FROM pos.product;
CREATE OR REPLACE VIEW stg.tax_group AS
  SELECT CASE tax_group WHEN 'A' THEN 1 ELSE 2 END::smallint AS tax_group_key, tax_group AS tax_group_code,
         CASE tax_group WHEN 'A' THEN 'standard VAT rate' ELSE 'preferential VAT rate (bread, milk)' END AS description
  FROM pos.tax_group;
CREATE OR REPLACE VIEW stg.calendar AS
  SELECT d::date AS full_date, to_char(d, 'YYYYMMDD')::int AS date_key,
         extract(day FROM d)::smallint AS day_of_month, extract(isodow FROM d)::smallint AS day_of_week,
         trim(to_char(d, 'Day')) AS day_name, extract(isodow FROM d) >= 6 AS is_weekend,
         extract(month FROM d)::smallint AS month_no, trim(to_char(d, 'Month')) AS month_name,
         extract(quarter FROM d)::smallint AS quarter_no, extract(year FROM d)::smallint AS year_no
  FROM generate_series((SELECT min(receipt_date) FROM pos.receipt), (SELECT max(receipt_date) FROM pos.receipt), interval '1 day') d;
CREATE OR REPLACE VIEW stg.hour AS
  SELECT h::smallint AS hour, CASE WHEN h < 12 THEN 'morning' WHEN h < 17 THEN 'afternoon' ELSE 'evening' END AS day_part
  FROM generate_series(0, 23) h;
CREATE OR REPLACE VIEW stg.line AS
  SELECT l.store_id, l.receipt_no, l.line_no, l.product_code, l.quantity, l.unit_price,
         l.line_amount AS sales_amount, l.purchase_value AS cost_amount, l.tax_group AS tax_group_code,
         r.receipt_date, extract(hour FROM r.receipt_time)::smallint AS receipt_hour, r.cashier_code::varchar(2) AS cashier_code
  FROM pos.receipt_line l JOIN pos.receipt r USING (store_id, receipt_no);
