INSERT INTO dim_quarter SELECT DISTINCT year_no * 10 + quarter_no, quarter_no, year_no FROM stg.calendar;
INSERT INTO dim_month SELECT DISTINCT year_no * 100 + month_no, month_no, month_name, year_no * 10 + quarter_no FROM stg.calendar;
INSERT INTO dim_weekday SELECT DISTINCT day_of_week, day_name, is_weekend FROM stg.calendar;
INSERT INTO dim_date SELECT date_key, full_date, day_of_month, day_of_week, year_no * 100 + month_no FROM stg.calendar;
INSERT INTO dim_day_part VALUES (1, 'morning'), (2, 'afternoon'), (3, 'evening');
INSERT INTO dim_time SELECT h.hour, h.hour, dp.day_part_key FROM stg.hour h JOIN dim_day_part dp USING (day_part);
INSERT INTO dim_store SELECT store_id, store_name FROM stg.store;
INSERT INTO dim_cashier SELECT cashier_key, cashier_code, cashier_name, store_id FROM stg.cashier;
INSERT INTO dim_supplier_type VALUES (1, 'wholesaler'), (2, 'bakery'), (3, 'unknown');
INSERT INTO dim_supplier SELECT su.supplier_id, su.supplier_name, su.supplier_country, st.supplier_type_key FROM stg.supplier su JOIN dim_supplier_type st USING (supplier_type);
INSERT INTO dim_unit VALUES (1, 'PCS'), (2, 'KG');
INSERT INTO dim_product
  SELECT p.product_key, p.product_code, p.product_name, p.ean, p.retail_price, p.purchase_price, u.unit_key, p.supplier_id, p.store_id
  FROM stg.product p JOIN dim_unit u USING (unit);
INSERT INTO dim_tax_group SELECT tax_group_key, tax_group_code, description FROM stg.tax_group;
INSERT INTO fact_sales
  SELECT to_char(l.receipt_date, 'YYYYMMDD')::int, l.receipt_hour, l.store_id, c.cashier_key, p.product_key, t.tax_group_key,
         l.receipt_no, l.line_no, l.quantity, l.unit_price, l.sales_amount, l.cost_amount
  FROM stg.line l
  JOIN stg.cashier c USING (store_id, cashier_code)
  JOIN stg.product p USING (store_id, product_code)
  JOIN stg.tax_group t USING (tax_group_code);
