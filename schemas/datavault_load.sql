-- hash keys: MD5 over the business key parts joined with '|'
INSERT INTO hub_store SELECT md5(store_id::text), store_id, :'load_dts', 'POS' FROM stg.store;
INSERT INTO sat_store SELECT md5(store_id::text), :'load_dts', store_name, md5(store_name), 'POS' FROM stg.store;
INSERT INTO hub_cashier SELECT md5(store_id || '|' || cashier_code), store_id, cashier_code, :'load_dts', 'POS' FROM stg.cashier;
INSERT INTO sat_cashier SELECT md5(store_id || '|' || cashier_code), :'load_dts', cashier_name, md5(cashier_name), 'POS' FROM stg.cashier;
INSERT INTO link_cashier_store
  SELECT md5(store_id || '|' || cashier_code || '|' || store_id), md5(store_id || '|' || cashier_code), md5(store_id::text), :'load_dts', 'POS' FROM stg.cashier;
INSERT INTO hub_supplier SELECT md5(supplier_id::text), supplier_id, :'load_dts', 'POS' FROM stg.supplier;
INSERT INTO sat_supplier
  SELECT md5(supplier_id::text), :'load_dts', supplier_name, supplier_type, supplier_country,
         md5(supplier_name || '|' || supplier_type || '|' || supplier_country), 'POS' FROM stg.supplier;
INSERT INTO hub_product SELECT md5(store_id || '|' || product_code), store_id, product_code, :'load_dts', 'POS' FROM stg.product;
INSERT INTO sat_product
  SELECT md5(store_id || '|' || product_code), :'load_dts', product_name, ean, unit, retail_price, purchase_price,
         md5(concat_ws('|', product_name, ean, unit, retail_price, purchase_price)), 'POS' FROM stg.product;
INSERT INTO link_product_supplier
  SELECT md5(store_id || '|' || product_code || '|' || supplier_id), md5(store_id || '|' || product_code), md5(supplier_id::text), :'load_dts', 'POS' FROM stg.product;
INSERT INTO link_product_store
  SELECT md5(store_id || '|' || product_code || '|' || store_id), md5(store_id || '|' || product_code), md5(store_id::text), :'load_dts', 'POS' FROM stg.product;
INSERT INTO hub_receipt
  SELECT DISTINCT md5(store_id || '|' || receipt_no), store_id, receipt_no, :'load_dts'::timestamp, 'POS' FROM stg.line;
INSERT INTO sat_receipt
  SELECT DISTINCT md5(store_id || '|' || receipt_no), :'load_dts'::timestamp, receipt_date, receipt_hour,
         md5(receipt_date || '|' || receipt_hour), 'POS' FROM stg.line;
INSERT INTO link_receipt_store
  SELECT DISTINCT md5(store_id || '|' || receipt_no || '|' || store_id), md5(store_id || '|' || receipt_no), md5(store_id::text), :'load_dts'::timestamp, 'POS' FROM stg.line;
INSERT INTO link_receipt_cashier
  SELECT DISTINCT md5(store_id || '|' || receipt_no || '|' || cashier_code), md5(store_id || '|' || receipt_no),
         md5(store_id || '|' || cashier_code), :'load_dts'::timestamp, 'POS' FROM stg.line;
INSERT INTO link_receipt_line
  SELECT md5(store_id || '|' || receipt_no || '|' || line_no), md5(store_id || '|' || receipt_no),
         md5(store_id || '|' || product_code), line_no, :'load_dts', 'POS' FROM stg.line;
INSERT INTO sat_receipt_line
  SELECT md5(store_id || '|' || receipt_no || '|' || line_no), :'load_dts', quantity, unit_price, sales_amount, cost_amount, tax_group_code,
         md5(concat_ws('|', quantity, unit_price, sales_amount, cost_amount, tax_group_code)), 'POS' FROM stg.line;
INSERT INTO ref_tax_group SELECT tax_group_code, description FROM stg.tax_group;
INSERT INTO ref_calendar SELECT full_date, day_of_month, day_of_week, day_name, is_weekend, month_no, month_name, quarter_no, year_no FROM stg.calendar;
INSERT INTO ref_day_part SELECT hour, day_part FROM stg.hour;
