# Two-store grocery POS dataset

Point-of-sale data from two small grocery stores in Croatia, cleaned and anonymized for research use.

| | Store 1 | Store 2 | Total |
|---|---:|---:|---:|
| Receipts | 4,652 | 4,598 | 9,250 |
| Receipt lines | 11,688 | 12,887 | 24,575 |
| Products | 1,998 | 1,846 | 3,844 |
| Period covered | 12 months | 8 months | |

793 products appear in both stores and can be matched by EAN.

## Anonymization

- Cashier and supplier names are replaced with pseudonyms.
- All dates are shifted by a constant offset that preserves the day of the week.
- Monetary values are in EUR.
- VAT rates are given as groups (A = standard, B = preferential) rather than percentages.

## Files

`data/` holds one UTF-8 CSV per table. `load_postgres.sql` creates schema `pos` with primary and foreign keys and loads the CSVs. Run it from this folder:

```
psql -d <database> -f load_postgres.sql
```

## Tables

**store** (`store_id`, `store_name`)

**cashier** (`store_id`, `cashier_code`, `cashier_name`). Primary key: (`store_id`, `cashier_code`).

**supplier** (`supplier_id`, `supplier_name`, `supplier_type`, `country`). Suppliers referenced by products but missing from the stores' supplier lists are kept as separate "unknown" suppliers, one per store-local code.

**tax_group** (`tax_group`, `description`)

**product** (`store_id`, `product_code`, `product_name`, `ean`, `unit`, `retail_price`, `purchase_price`, `supplier_id`). Primary key: (`store_id`, `product_code`).
- `product_code` is the store's POS code. Short internal codes are store-local and can collide across stores.
- `ean` holds only codes with a valid EAN-8/EAN-13 check digit and is NULL otherwise.
- `unit` is `KOM` (piece) or `KG` (weighed goods).
- `retail_price` and `purchase_price` are the latest values in the product master. Historical prices are on the receipt lines.

**receipt** (`store_id`, `receipt_no`, `receipt_date`, `receipt_time`, `total_amount`, `payment_method`, `cashier_code`). Primary key: (`store_id`, `receipt_no`).
- Receipt numbers are not contiguous: the dataset contains a subset of all receipts issued.
- All receipts in the source were cash payments.

**receipt_line** (`store_id`, `receipt_no`, `line_no`, `product_code`, `quantity`, `unit`, `unit_price`, `line_amount`, `tax_group`, `purchase_value`). Primary key: (`store_id`, `receipt_no`, `line_no`).
- A negative `quantity` is a void or return (66 lines).
- `unit_price` has 4 decimals so that `quantity × unit_price` matches `line_amount` to the cent.
- `total_amount` on a receipt can differ from the sum of its lines by at most €0.04 because of rounding (8 receipts).
- 197 lines have `purchase_value` above `line_amount`. These are kept as recorded at the till.
