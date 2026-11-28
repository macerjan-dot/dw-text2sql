INSERT INTO dim_date SELECT date_key, full_date, day_of_month, day_of_week, day_name, is_weekend, month_no, month_name, quarter_no, year_no FROM stg.calendar;
INSERT INTO dim_time SELECT hour, hour, day_part FROM stg.hour;
INSERT INTO dim_store SELECT store_id, store_name FROM stg.store;
INSERT INTO dim_cashier SELECT c.cashier_key, c.cashier_code, c.cashier_name, s.store_name FROM stg.cashier c JOIN stg.store s USING (store_id);
INSERT INTO dim_product
  SELECT p.product_key, p.product_code, p.product_name, p.ean, p.unit, p.retail_price, p.purchase_price,
         s.store_name, su.supplier_name, su.supplier_type, su.supplier_country
  FROM stg.product p JOIN stg.store s USING (store_id) JOIN stg.supplier su USING (supplier_id);
INSERT INTO dim_tax_group SELECT tax_group_key, tax_group_code, description FROM stg.tax_group;
INSERT INTO fact_sales
  SELECT to_char(l.receipt_date, 'YYYYMMDD')::int, l.receipt_hour, l.store_id, c.cashier_key, p.product_key, t.tax_group_key,
         l.receipt_no, l.line_no, l.quantity, l.unit_price, l.sales_amount, l.cost_amount
  FROM stg.line l
  JOIN stg.cashier c USING (store_id, cashier_code)
  JOIN stg.product p USING (store_id, product_code)
  JOIN stg.tax_group t USING (tax_group_code);
