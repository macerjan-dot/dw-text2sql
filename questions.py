"""Question set with reference (gold) SQL for the three warehouse variants.
Run `python validate_gold.py` to check that all three variants return identical results
and to export questions.json (used by run_experiment.py)."""

# ---- join fragments: star / snowflake
JS  = "JOIN dim_store s ON s.store_key = f.store_key"
JD  = "JOIN dim_date d ON d.date_key = f.date_key"
JP  = "JOIN dim_product p ON p.product_key = f.product_key"
JC  = "JOIN dim_cashier c ON c.cashier_key = f.cashier_key"
JT  = "JOIN dim_tax_group t ON t.tax_group_key = f.tax_group_key"
JTI = "JOIN dim_time ti ON ti.time_key = f.time_key"
# ---- snowflake only
JM  = "JOIN dim_month m ON m.month_key = d.month_key"
JQ  = "JOIN dim_quarter q ON q.quarter_key = m.quarter_key"
JW  = "JOIN dim_weekday w ON w.weekday_key = d.weekday_key"
JSU = "JOIN dim_supplier su ON su.supplier_key = p.supplier_key"
JST = "JOIN dim_supplier_type st ON st.supplier_type_key = su.supplier_type_key"
JU  = "JOIN dim_unit u ON u.unit_key = p.unit_key"
JDP = "JOIN dim_day_part dp ON dp.day_part_key = ti.day_part_key"
# ---- data vault
L    = "link_receipt_line l"
JSL  = "JOIN sat_receipt_line sl ON sl.receipt_line_hk = l.receipt_line_hk"
JSR  = "JOIN sat_receipt sr ON sr.receipt_hk = l.receipt_hk"
JCAL = "JOIN ref_calendar c ON c.full_date = sr.receipt_date"
JLRS = "JOIN link_receipt_store lrs ON lrs.receipt_hk = l.receipt_hk"
JSS  = "JOIN sat_store ss ON ss.store_hk = lrs.store_hk"
JLRC = "JOIN link_receipt_cashier lrc ON lrc.receipt_hk = l.receipt_hk"
JSC  = "JOIN sat_cashier sc ON sc.cashier_hk = lrc.cashier_hk"
JSP  = "JOIN sat_product sp ON sp.product_hk = l.product_hk"
JHP  = "JOIN hub_product hp ON hp.product_hk = l.product_hk"
JLPS = "JOIN link_product_supplier lps ON lps.product_hk = l.product_hk"
JSSU = "JOIN sat_supplier ssu ON ssu.supplier_hk = lps.supplier_hk"
JDPV = "JOIN ref_day_part dp ON dp.hour = sr.receipt_hour"

Q = []
def add(tier, question, star, snowflake, datavault):
    Q.append(dict(id=f"Q{len(Q)+1:02d}", tier=tier, question=question,
                  gold=dict(star=" ".join(star.split()), snowflake=" ".join(snowflake.split()),
                            datavault=" ".join(datavault.split()))))

# =============================================================== tier 1: simple
add("simple", "What is the total sales amount across both stores? Return a single value.",
    "SELECT SUM(sales_amount) FROM fact_sales",
    "SELECT SUM(sales_amount) FROM fact_sales",
    "SELECT SUM(sales_amount) FROM sat_receipt_line")

add("simple", "How many receipts were issued in each store? Return the store name and the number of receipts.",
    f"SELECT s.store_name, COUNT(DISTINCT f.receipt_no) FROM fact_sales f {JS} GROUP BY s.store_name",
    f"SELECT s.store_name, COUNT(DISTINCT f.receipt_no) FROM fact_sales f {JS} GROUP BY s.store_name",
    "SELECT ss.store_name, COUNT(*) FROM link_receipt_store lrs JOIN sat_store ss ON ss.store_hk = lrs.store_hk GROUP BY ss.store_name")

add("simple", "What was the total sales amount in each month of 2024? Return the month number and the total sales amount.",
    f"SELECT d.month_no, SUM(f.sales_amount) FROM fact_sales f {JD} WHERE d.year_no = 2024 GROUP BY d.month_no",
    f"SELECT m.month_no, SUM(f.sales_amount) FROM fact_sales f {JD} {JM} {JQ} WHERE q.year_no = 2024 GROUP BY m.month_no",
    f"SELECT c.month_no, SUM(sl.sales_amount) FROM {L} {JSL} {JSR} {JCAL} WHERE c.year_no = 2024 GROUP BY c.month_no")

add("simple", "How many distinct products were sold at least once? Products are store-specific, so the same item sold in two stores counts twice. Return a single value.",
    "SELECT COUNT(DISTINCT product_key) FROM fact_sales",
    "SELECT COUNT(DISTINCT product_key) FROM fact_sales",
    "SELECT COUNT(DISTINCT product_hk) FROM link_receipt_line")

add("simple", "What is the total sales amount for each day of the week? Return the day name and the total sales amount.",
    f"SELECT d.day_name, SUM(f.sales_amount) FROM fact_sales f {JD} GROUP BY d.day_name",
    f"SELECT w.day_name, SUM(f.sales_amount) FROM fact_sales f {JD} {JW} GROUP BY w.day_name",
    f"SELECT c.day_name, SUM(sl.sales_amount) FROM {L} {JSL} {JSR} {JCAL} GROUP BY c.day_name")

add("simple", "What is the total quantity sold of products measured in kilograms (unit 'KG')? Return a single value.",
    f"SELECT SUM(f.quantity) FROM fact_sales f {JP} WHERE p.unit = 'KG'",
    f"SELECT SUM(f.quantity) FROM fact_sales f {JP} {JU} WHERE u.unit = 'KG'",
    f"SELECT SUM(sl.quantity) FROM {L} {JSL} {JSP} WHERE sp.unit = 'KG'")

add("simple", "How many receipt lines are returns (negative quantity), and what is their total sales amount? Return the number of lines and the total sales amount.",
    "SELECT COUNT(*), SUM(sales_amount) FROM fact_sales WHERE quantity < 0",
    "SELECT COUNT(*), SUM(sales_amount) FROM fact_sales WHERE quantity < 0",
    "SELECT COUNT(*), SUM(sales_amount) FROM sat_receipt_line WHERE quantity < 0")

add("simple", "What is the total sales amount for each tax group? Return the tax group code and the total sales amount.",
    f"SELECT t.tax_group_code, SUM(f.sales_amount) FROM fact_sales f {JT} GROUP BY t.tax_group_code",
    f"SELECT t.tax_group_code, SUM(f.sales_amount) FROM fact_sales f {JT} GROUP BY t.tax_group_code",
    "SELECT tax_group_code, SUM(sales_amount) FROM sat_receipt_line GROUP BY tax_group_code")

add("simple", "What is the total sales amount handled by each cashier? Return the cashier name and the total sales amount.",
    f"SELECT c.cashier_name, SUM(f.sales_amount) FROM fact_sales f {JC} GROUP BY c.cashier_name",
    f"SELECT c.cashier_name, SUM(f.sales_amount) FROM fact_sales f {JC} GROUP BY c.cashier_name",
    f"SELECT sc.cashier_name, SUM(sl.sales_amount) FROM {L} {JSL} {JLRC} {JSC} GROUP BY sc.cashier_name")

add("simple", "What is the total sales amount for each supplier type? Return the supplier type and the total sales amount.",
    f"SELECT p.supplier_type, SUM(f.sales_amount) FROM fact_sales f {JP} GROUP BY p.supplier_type",
    f"SELECT st.supplier_type, SUM(f.sales_amount) FROM fact_sales f {JP} {JSU} {JST} GROUP BY st.supplier_type",
    f"SELECT ssu.supplier_type, SUM(sl.sales_amount) FROM {L} {JSL} {JLPS} {JSSU} GROUP BY ssu.supplier_type")

# =============================================================== tier 2: medium
add("medium", "For each store and each quarter of 2024, what were the total sales amount and the gross margin (sales amount minus cost amount)? Return the store name, quarter number, total sales amount and gross margin.",
    f"SELECT s.store_name, d.quarter_no, SUM(f.sales_amount), SUM(f.sales_amount - f.cost_amount) FROM fact_sales f {JS} {JD} WHERE d.year_no = 2024 GROUP BY s.store_name, d.quarter_no",
    f"SELECT s.store_name, q.quarter_no, SUM(f.sales_amount), SUM(f.sales_amount - f.cost_amount) FROM fact_sales f {JS} {JD} {JM} {JQ} WHERE q.year_no = 2024 GROUP BY s.store_name, q.quarter_no",
    f"SELECT ss.store_name, c.quarter_no, SUM(sl.sales_amount), SUM(sl.sales_amount - sl.cost_amount) FROM {L} {JSL} {JSR} {JCAL} {JLRS} {JSS} WHERE c.year_no = 2024 GROUP BY ss.store_name, c.quarter_no")

add("medium", "Which 10 products had the highest total sales amount in the store named 'Store 1'? Return the product code, product name and total sales amount.",
    f"SELECT p.product_code, p.product_name, SUM(f.sales_amount) AS total FROM fact_sales f {JS} {JP} WHERE s.store_name = 'Store 1' GROUP BY p.product_code, p.product_name ORDER BY total DESC LIMIT 10",
    f"SELECT p.product_code, p.product_name, SUM(f.sales_amount) AS total FROM fact_sales f {JS} {JP} WHERE s.store_name = 'Store 1' GROUP BY p.product_code, p.product_name ORDER BY total DESC LIMIT 10",
    f"SELECT hp.product_code, sp.product_name, SUM(sl.sales_amount) AS total FROM {L} {JSL} {JLRS} {JSS} {JHP} {JSP} WHERE ss.store_name = 'Store 1' GROUP BY hp.product_code, sp.product_name ORDER BY total DESC LIMIT 10")

add("medium", "On weekends (Saturday and Sunday), how many distinct products were sold and what was the total sales amount for each supplier type? Return the supplier type, number of distinct products and total sales amount.",
    f"SELECT p.supplier_type, COUNT(DISTINCT f.product_key), SUM(f.sales_amount) FROM fact_sales f {JD} {JP} WHERE d.is_weekend GROUP BY p.supplier_type",
    f"SELECT st.supplier_type, COUNT(DISTINCT f.product_key), SUM(f.sales_amount) FROM fact_sales f {JD} {JW} {JP} {JSU} {JST} WHERE w.is_weekend GROUP BY st.supplier_type",
    f"SELECT ssu.supplier_type, COUNT(DISTINCT l.product_hk), SUM(sl.sales_amount) FROM {L} {JSL} {JSR} {JCAL} {JLPS} {JSSU} WHERE c.is_weekend GROUP BY ssu.supplier_type")

add("medium", "What is the average receipt value in each store, i.e. the total sales amount divided by the number of receipts? Return the store name and the average receipt value rounded to 2 decimals.",
    f"SELECT s.store_name, ROUND(SUM(f.sales_amount) / COUNT(DISTINCT f.receipt_no), 2) FROM fact_sales f {JS} GROUP BY s.store_name",
    f"SELECT s.store_name, ROUND(SUM(f.sales_amount) / COUNT(DISTINCT f.receipt_no), 2) FROM fact_sales f {JS} GROUP BY s.store_name",
    f"SELECT ss.store_name, ROUND(SUM(sl.sales_amount) / COUNT(DISTINCT l.receipt_hk), 2) FROM {L} {JSL} {JLRS} {JSS} GROUP BY ss.store_name")

add("medium", "What is the total sales amount by store and part of the day (morning, afternoon, evening)? Return the store name, day part and total sales amount.",
    f"SELECT s.store_name, ti.day_part, SUM(f.sales_amount) FROM fact_sales f {JS} {JTI} GROUP BY s.store_name, ti.day_part",
    f"SELECT s.store_name, dp.day_part, SUM(f.sales_amount) FROM fact_sales f {JS} {JTI} {JDP} GROUP BY s.store_name, dp.day_part",
    f"SELECT ss.store_name, dp.day_part, SUM(sl.sales_amount) FROM {L} {JSL} {JSR} {JDPV} {JLRS} {JSS} GROUP BY ss.store_name, dp.day_part")

add("medium", "How many receipts did each cashier issue in each month of the first quarter of 2024? Return the cashier name, month number and number of receipts.",
    f"SELECT c.cashier_name, d.month_no, COUNT(DISTINCT f.receipt_no) FROM fact_sales f {JC} {JD} WHERE d.year_no = 2024 AND d.quarter_no = 1 GROUP BY c.cashier_name, d.month_no",
    f"SELECT c.cashier_name, m.month_no, COUNT(DISTINCT f.receipt_no) FROM fact_sales f {JC} {JD} {JM} {JQ} WHERE q.year_no = 2024 AND q.quarter_no = 1 GROUP BY c.cashier_name, m.month_no",
    "SELECT sc.cashier_name, c.month_no, COUNT(*) FROM link_receipt_cashier lrc JOIN sat_cashier sc ON sc.cashier_hk = lrc.cashier_hk JOIN sat_receipt sr ON sr.receipt_hk = lrc.receipt_hk JOIN ref_calendar c ON c.full_date = sr.receipt_date WHERE c.year_no = 2024 AND c.quarter_no = 1 GROUP BY sc.cashier_name, c.month_no")

add("medium", "Which 5 suppliers generated the highest gross margin (sales amount minus cost amount)? Return the supplier name and the gross margin.",
    f"SELECT p.supplier_name, SUM(f.sales_amount - f.cost_amount) AS margin FROM fact_sales f {JP} GROUP BY p.supplier_name ORDER BY margin DESC LIMIT 5",
    f"SELECT su.supplier_name, SUM(f.sales_amount - f.cost_amount) AS margin FROM fact_sales f {JP} {JSU} GROUP BY su.supplier_name ORDER BY margin DESC LIMIT 5",
    f"SELECT ssu.supplier_name, SUM(sl.sales_amount - sl.cost_amount) AS margin FROM {L} {JSL} {JLPS} {JSSU} GROUP BY ssu.supplier_name ORDER BY margin DESC LIMIT 5")

add("medium", "For the store named 'Store 2', what was the monthly total sales amount in 2024 of products whose name contains 'PIVO' (beer)? Return the month number and the total sales amount.",
    f"SELECT d.month_no, SUM(f.sales_amount) FROM fact_sales f {JS} {JP} {JD} WHERE s.store_name = 'Store 2' AND p.product_name LIKE '%PIVO%' AND d.year_no = 2024 GROUP BY d.month_no",
    f"SELECT m.month_no, SUM(f.sales_amount) FROM fact_sales f {JS} {JP} {JD} {JM} {JQ} WHERE s.store_name = 'Store 2' AND p.product_name LIKE '%PIVO%' AND q.year_no = 2024 GROUP BY m.month_no",
    f"SELECT c.month_no, SUM(sl.sales_amount) FROM {L} {JSL} {JLRS} {JSS} {JSP} {JSR} {JCAL} WHERE ss.store_name = 'Store 2' AND sp.product_name LIKE '%PIVO%' AND c.year_no = 2024 GROUP BY c.month_no")

add("medium", "Within each store, what percentage of the total sales amount falls into each tax group? Return the store name, tax group code and percentage rounded to 2 decimals.",
    f"SELECT s.store_name, t.tax_group_code, ROUND(100.0 * SUM(f.sales_amount) / SUM(SUM(f.sales_amount)) OVER (PARTITION BY s.store_name), 2) FROM fact_sales f {JS} {JT} GROUP BY s.store_name, t.tax_group_code",
    f"SELECT s.store_name, t.tax_group_code, ROUND(100.0 * SUM(f.sales_amount) / SUM(SUM(f.sales_amount)) OVER (PARTITION BY s.store_name), 2) FROM fact_sales f {JS} {JT} GROUP BY s.store_name, t.tax_group_code",
    f"SELECT ss.store_name, sl.tax_group_code, ROUND(100.0 * SUM(sl.sales_amount) / SUM(SUM(sl.sales_amount)) OVER (PARTITION BY ss.store_name), 2) FROM {L} {JSL} {JLRS} {JSS} GROUP BY ss.store_name, sl.tax_group_code")

add("medium", "How many distinct products of each supplier type were sold in each store? Return the store name, supplier type and number of distinct products.",
    f"SELECT s.store_name, p.supplier_type, COUNT(DISTINCT f.product_key) FROM fact_sales f {JS} {JP} GROUP BY s.store_name, p.supplier_type",
    f"SELECT s.store_name, st.supplier_type, COUNT(DISTINCT f.product_key) FROM fact_sales f {JS} {JP} {JSU} {JST} GROUP BY s.store_name, st.supplier_type",
    f"SELECT ss.store_name, ssu.supplier_type, COUNT(DISTINCT l.product_hk) FROM {L} {JLRS} {JSS} {JLPS} {JSSU} GROUP BY ss.store_name, ssu.supplier_type")

# =============================================================== tier 3: hard
RANK1 = "SELECT store_name, month_no, total FROM (SELECT m.*, RANK() OVER (PARTITION BY store_name ORDER BY total DESC) AS r FROM m) x WHERE r = 1"
add("hard", "For each store, which month of 2024 had the highest total sales amount? Return the store name, month number and total sales amount of that month.",
    f"WITH m AS (SELECT s.store_name, d.month_no, SUM(f.sales_amount) AS total FROM fact_sales f {JS} {JD} WHERE d.year_no = 2024 GROUP BY s.store_name, d.month_no) {RANK1}",
    f"WITH m AS (SELECT s.store_name, mo.month_no, SUM(f.sales_amount) AS total FROM fact_sales f {JS} {JD} JOIN dim_month mo ON mo.month_key = d.month_key JOIN dim_quarter q ON q.quarter_key = mo.quarter_key WHERE q.year_no = 2024 GROUP BY s.store_name, mo.month_no) {RANK1}",
    f"WITH m AS (SELECT ss.store_name, c.month_no, SUM(sl.sales_amount) AS total FROM {L} {JSL} {JSR} {JCAL} {JLRS} {JSS} WHERE c.year_no = 2024 GROUP BY ss.store_name, c.month_no) {RANK1}")

add("hard", "How many distinct EAN codes were sold in both stores? Ignore products without an EAN. Return a single value.",
    f"SELECT COUNT(*) FROM (SELECT p.ean FROM fact_sales f {JP} WHERE p.ean IS NOT NULL GROUP BY p.ean HAVING COUNT(DISTINCT f.store_key) = 2) x",
    f"SELECT COUNT(*) FROM (SELECT p.ean FROM fact_sales f {JP} WHERE p.ean IS NOT NULL GROUP BY p.ean HAVING COUNT(DISTINCT f.store_key) = 2) x",
    f"SELECT COUNT(*) FROM (SELECT sp.ean FROM {L} {JSP} JOIN hub_receipt hr ON hr.receipt_hk = l.receipt_hk WHERE sp.ean IS NOT NULL GROUP BY sp.ean HAVING COUNT(DISTINCT hr.store_id) = 2) x")

add("hard", "Among EAN codes sold in both stores, which 5 have the highest combined sales amount? Return the EAN, the sales amount in 'Store 1' and the sales amount in 'Store 2'.",
    f"SELECT p.ean, SUM(f.sales_amount) FILTER (WHERE s.store_name = 'Store 1'), SUM(f.sales_amount) FILTER (WHERE s.store_name = 'Store 2') FROM fact_sales f {JP} {JS} WHERE p.ean IS NOT NULL GROUP BY p.ean HAVING COUNT(DISTINCT f.store_key) = 2 ORDER BY SUM(f.sales_amount) DESC LIMIT 5",
    f"SELECT p.ean, SUM(f.sales_amount) FILTER (WHERE s.store_name = 'Store 1'), SUM(f.sales_amount) FILTER (WHERE s.store_name = 'Store 2') FROM fact_sales f {JP} {JS} WHERE p.ean IS NOT NULL GROUP BY p.ean HAVING COUNT(DISTINCT f.store_key) = 2 ORDER BY SUM(f.sales_amount) DESC LIMIT 5",
    f"SELECT sp.ean, SUM(sl.sales_amount) FILTER (WHERE ss.store_name = 'Store 1'), SUM(sl.sales_amount) FILTER (WHERE ss.store_name = 'Store 2') FROM {L} {JSL} {JSP} {JLRS} {JSS} WHERE sp.ean IS NOT NULL GROUP BY sp.ean HAVING COUNT(DISTINCT lrs.store_hk) = 2 ORDER BY SUM(sl.sales_amount) DESC LIMIT 5")

MOM = "SELECT month_no, total, ROUND(100.0 * (total - LAG(total) OVER (ORDER BY month_no)) / LAG(total) OVER (ORDER BY month_no), 2) FROM m"
add("hard", "For the store named 'Store 1', what was the month-over-month change of the total sales amount in 2024? Return the month number, the total sales amount and the percentage change from the previous month rounded to 2 decimals (NULL for the first month).",
    f"WITH m AS (SELECT d.month_no, SUM(f.sales_amount) AS total FROM fact_sales f {JS} {JD} WHERE s.store_name = 'Store 1' AND d.year_no = 2024 GROUP BY d.month_no) {MOM}",
    f"WITH m AS (SELECT mo.month_no, SUM(f.sales_amount) AS total FROM fact_sales f {JS} {JD} JOIN dim_month mo ON mo.month_key = d.month_key JOIN dim_quarter q ON q.quarter_key = mo.quarter_key WHERE s.store_name = 'Store 1' AND q.year_no = 2024 GROUP BY mo.month_no) {MOM}",
    f"WITH m AS (SELECT c.month_no, SUM(sl.sales_amount) AS total FROM {L} {JSL} {JSR} {JCAL} {JLRS} {JSS} WHERE ss.store_name = 'Store 1' AND c.year_no = 2024 GROUP BY c.month_no) {MOM}")

add("hard", "Which cashiers have an average receipt value above the average receipt value of their own store? The average receipt value is the total sales amount divided by the number of receipts. Return the cashier name and the cashier's average receipt value rounded to 2 decimals.",
    f"WITH ca AS (SELECT c.cashier_name, c.store_name, SUM(f.sales_amount) / COUNT(DISTINCT f.receipt_no) AS avg_c FROM fact_sales f {JC} GROUP BY c.cashier_name, c.store_name), sa AS (SELECT s.store_name, SUM(f.sales_amount) / COUNT(DISTINCT f.receipt_no) AS avg_s FROM fact_sales f {JS} GROUP BY s.store_name) SELECT ca.cashier_name, ROUND(ca.avg_c, 2) FROM ca JOIN sa ON sa.store_name = ca.store_name WHERE ca.avg_c > sa.avg_s",
    f"WITH ca AS (SELECT c.cashier_name, c.store_key, SUM(f.sales_amount) / COUNT(DISTINCT f.receipt_no) AS avg_c FROM fact_sales f {JC} GROUP BY c.cashier_name, c.store_key), sa AS (SELECT f.store_key, SUM(f.sales_amount) / COUNT(DISTINCT f.receipt_no) AS avg_s FROM fact_sales f GROUP BY f.store_key) SELECT ca.cashier_name, ROUND(ca.avg_c, 2) FROM ca JOIN sa ON sa.store_key = ca.store_key WHERE ca.avg_c > sa.avg_s",
    f"WITH r AS (SELECT l.receipt_hk, SUM(sl.sales_amount) AS total FROM {L} {JSL} GROUP BY l.receipt_hk), ca AS (SELECT sc.cashier_name, hr.store_id, AVG(r.total) AS avg_c FROM r JOIN hub_receipt hr ON hr.receipt_hk = r.receipt_hk JOIN link_receipt_cashier lrc ON lrc.receipt_hk = r.receipt_hk JOIN sat_cashier sc ON sc.cashier_hk = lrc.cashier_hk GROUP BY sc.cashier_name, hr.store_id), sa AS (SELECT hr.store_id, AVG(r.total) AS avg_s FROM r JOIN hub_receipt hr ON hr.receipt_hk = r.receipt_hk GROUP BY hr.store_id) SELECT ca.cashier_name, ROUND(ca.avg_c, 2) FROM ca JOIN sa ON sa.store_id = ca.store_id WHERE ca.avg_c > sa.avg_s")

TOP1 = "SELECT supplier_type, product_name, total FROM (SELECT t.*, RANK() OVER (PARTITION BY supplier_type ORDER BY total DESC) AS r FROM t) x WHERE r = 1"
add("hard", "For each supplier type, which product had the highest total sales amount? Return the supplier type, product name and total sales amount.",
    f"WITH t AS (SELECT p.supplier_type, p.product_key, p.product_name, SUM(f.sales_amount) AS total FROM fact_sales f {JP} GROUP BY p.supplier_type, p.product_key, p.product_name) {TOP1}",
    f"WITH t AS (SELECT st.supplier_type, p.product_key, p.product_name, SUM(f.sales_amount) AS total FROM fact_sales f {JP} {JSU} {JST} GROUP BY st.supplier_type, p.product_key, p.product_name) {TOP1}",
    f"WITH t AS (SELECT ssu.supplier_type, l.product_hk, sp.product_name, SUM(sl.sales_amount) AS total FROM {L} {JSL} {JSP} {JLPS} {JSSU} GROUP BY ssu.supplier_type, l.product_hk, sp.product_name) {TOP1}")

add("hard", "In each store, what percentage of receipts contains at least one product measured in kilograms (unit 'KG')? Return the store name and the percentage rounded to 2 decimals.",
    f"SELECT s.store_name, ROUND(100.0 * COUNT(DISTINCT f.receipt_no) FILTER (WHERE p.unit = 'KG') / COUNT(DISTINCT f.receipt_no), 2) FROM fact_sales f {JS} {JP} GROUP BY s.store_name",
    f"SELECT s.store_name, ROUND(100.0 * COUNT(DISTINCT f.receipt_no) FILTER (WHERE u.unit = 'KG') / COUNT(DISTINCT f.receipt_no), 2) FROM fact_sales f {JS} {JP} {JU} GROUP BY s.store_name",
    f"SELECT ss.store_name, ROUND(100.0 * COUNT(DISTINCT l.receipt_hk) FILTER (WHERE sp.unit = 'KG') / COUNT(DISTINCT l.receipt_hk), 2) FROM {L} {JSP} {JLRS} {JSS} GROUP BY ss.store_name")

add("hard", "On how many days of 2024 was the total sales amount of 'Store 2' higher than that of 'Store 1'? Consider only days on which both stores had sales. Return a single value.",
    f"WITH dd AS (SELECT f.date_key, SUM(f.sales_amount) FILTER (WHERE s.store_name = 'Store 1') AS s1, SUM(f.sales_amount) FILTER (WHERE s.store_name = 'Store 2') AS s2 FROM fact_sales f {JS} {JD} WHERE d.year_no = 2024 GROUP BY f.date_key) SELECT COUNT(*) FROM dd WHERE s2 > s1",
    f"WITH dd AS (SELECT f.date_key, SUM(f.sales_amount) FILTER (WHERE s.store_name = 'Store 1') AS s1, SUM(f.sales_amount) FILTER (WHERE s.store_name = 'Store 2') AS s2 FROM fact_sales f {JS} {JD} {JM} {JQ} WHERE q.year_no = 2024 GROUP BY f.date_key) SELECT COUNT(*) FROM dd WHERE s2 > s1",
    f"WITH dd AS (SELECT sr.receipt_date, SUM(sl.sales_amount) FILTER (WHERE ss.store_name = 'Store 1') AS s1, SUM(sl.sales_amount) FILTER (WHERE ss.store_name = 'Store 2') AS s2 FROM {L} {JSL} {JSR} {JCAL} {JLRS} {JSS} WHERE c.year_no = 2024 GROUP BY sr.receipt_date) SELECT COUNT(*) FROM dd WHERE s2 > s1")

CUM = "SELECT store_name, month_no, total, SUM(total) OVER (PARTITION BY store_name ORDER BY month_no) FROM m"
add("hard", "For each store, what is the running cumulative total of the monthly sales amount over the months of 2024? Return the store name, month number, monthly sales amount and cumulative sales amount.",
    f"WITH m AS (SELECT s.store_name, d.month_no, SUM(f.sales_amount) AS total FROM fact_sales f {JS} {JD} WHERE d.year_no = 2024 GROUP BY s.store_name, d.month_no) {CUM}",
    f"WITH m AS (SELECT s.store_name, mo.month_no, SUM(f.sales_amount) AS total FROM fact_sales f {JS} {JD} JOIN dim_month mo ON mo.month_key = d.month_key JOIN dim_quarter q ON q.quarter_key = mo.quarter_key WHERE q.year_no = 2024 GROUP BY s.store_name, mo.month_no) {CUM}",
    f"WITH m AS (SELECT ss.store_name, c.month_no, SUM(sl.sales_amount) AS total FROM {L} {JSL} {JSR} {JCAL} {JLRS} {JSS} WHERE c.year_no = 2024 GROUP BY ss.store_name, c.month_no) {CUM}")

HAV = "HAVING COUNT(DISTINCT {k}) >= 20 AND 100.0 * SUM({a}.sales_amount - {a}.cost_amount) / SUM({a}.sales_amount) < 25"
add("hard", "Which suppliers had at least 20 distinct products sold and a gross margin percentage below 25? The gross margin percentage is the gross margin (sales amount minus cost amount) divided by the sales amount, times 100. Return the supplier name, number of distinct products sold and gross margin percentage rounded to 2 decimals.",
    f"SELECT p.supplier_name, COUNT(DISTINCT f.product_key), ROUND(100.0 * SUM(f.sales_amount - f.cost_amount) / SUM(f.sales_amount), 2) FROM fact_sales f {JP} GROUP BY p.supplier_name " + HAV.format(k="f.product_key", a="f"),
    f"SELECT su.supplier_name, COUNT(DISTINCT f.product_key), ROUND(100.0 * SUM(f.sales_amount - f.cost_amount) / SUM(f.sales_amount), 2) FROM fact_sales f {JP} {JSU} GROUP BY su.supplier_name " + HAV.format(k="f.product_key", a="f"),
    f"SELECT ssu.supplier_name, COUNT(DISTINCT l.product_hk), ROUND(100.0 * SUM(sl.sales_amount - sl.cost_amount) / SUM(sl.sales_amount), 2) FROM {L} {JSL} {JLPS} {JSSU} GROUP BY ssu.supplier_name " + HAV.format(k="l.product_hk", a="sl"))

# =============================================================== extension: 30 further questions (Q31-Q60)
def top1(cte, part, cols):
    """rank-1 per group from a CTE named t with value column v"""
    return f"WITH t AS ({cte}) SELECT {cols} FROM (SELECT t.*, RANK() OVER (PARTITION BY {part} ORDER BY v DESC) AS r FROM t) x WHERE r = 1"

# ---- simple
add("simple", "What is the total cost amount across both stores? Return a single value.",
    "SELECT SUM(cost_amount) FROM fact_sales",
    "SELECT SUM(cost_amount) FROM fact_sales",
    "SELECT SUM(cost_amount) FROM sat_receipt_line")

add("simple", "How many receipt lines were recorded in each store? Return the store name and the number of receipt lines.",
    f"SELECT s.store_name, COUNT(*) FROM fact_sales f {JS} GROUP BY s.store_name",
    f"SELECT s.store_name, COUNT(*) FROM fact_sales f {JS} GROUP BY s.store_name",
    f"SELECT ss.store_name, COUNT(*) FROM {L} {JLRS} {JSS} GROUP BY ss.store_name")

add("simple", "What was the total sales amount in each quarter of 2024? Return the quarter number and the total sales amount.",
    f"SELECT d.quarter_no, SUM(f.sales_amount) FROM fact_sales f {JD} WHERE d.year_no = 2024 GROUP BY d.quarter_no",
    f"SELECT q.quarter_no, SUM(f.sales_amount) FROM fact_sales f {JD} {JM} {JQ} WHERE q.year_no = 2024 GROUP BY q.quarter_no",
    f"SELECT c.quarter_no, SUM(sl.sales_amount) FROM {L} {JSL} {JSR} {JCAL} WHERE c.year_no = 2024 GROUP BY c.quarter_no")

add("simple", "What is the total sales amount for each part of the day (morning, afternoon, evening)? Return the day part and the total sales amount.",
    f"SELECT ti.day_part, SUM(f.sales_amount) FROM fact_sales f {JTI} GROUP BY ti.day_part",
    f"SELECT dp.day_part, SUM(f.sales_amount) FROM fact_sales f {JTI} {JDP} GROUP BY dp.day_part",
    f"SELECT dp.day_part, SUM(sl.sales_amount) FROM {L} {JSL} {JSR} {JDPV} GROUP BY dp.day_part")

add("simple", "What is the average unit price over all receipt lines of products measured in pieces (unit 'PCS')? Return a single value rounded to 2 decimals.",
    f"SELECT ROUND(AVG(f.unit_price), 2) FROM fact_sales f {JP} WHERE p.unit = 'PCS'",
    f"SELECT ROUND(AVG(f.unit_price), 2) FROM fact_sales f {JP} {JU} WHERE u.unit = 'PCS'",
    f"SELECT ROUND(AVG(sl.unit_price), 2) FROM {L} {JSL} {JSP} WHERE sp.unit = 'PCS'")

add("simple", "How many products of each supplier type are there in the product master, whether sold or not? Return the supplier type and the number of products.",
    "SELECT supplier_type, COUNT(*) FROM dim_product GROUP BY supplier_type",
    f"SELECT st.supplier_type, COUNT(*) FROM dim_product p {JSU} {JST} GROUP BY st.supplier_type",
    "SELECT ssu.supplier_type, COUNT(*) FROM link_product_supplier lps JOIN sat_supplier ssu ON ssu.supplier_hk = lps.supplier_hk GROUP BY ssu.supplier_type")

add("simple", "What is the total sales amount on weekend days (Saturday and Sunday) compared with the other days? Return a true/false weekend indicator and the total sales amount.",
    f"SELECT d.is_weekend, SUM(f.sales_amount) FROM fact_sales f {JD} GROUP BY d.is_weekend",
    f"SELECT w.is_weekend, SUM(f.sales_amount) FROM fact_sales f {JD} {JW} GROUP BY w.is_weekend",
    f"SELECT c.is_weekend, SUM(sl.sales_amount) FROM {L} {JSL} {JSR} {JCAL} GROUP BY c.is_weekend")

add("simple", "What is the highest unit price recorded on any receipt line? Return a single value.",
    "SELECT MAX(unit_price) FROM fact_sales",
    "SELECT MAX(unit_price) FROM fact_sales",
    "SELECT MAX(unit_price) FROM sat_receipt_line")

add("simple", "How many receipt lines belong to the tax group described as 'standard VAT rate'? Return a single value.",
    f"SELECT COUNT(*) FROM fact_sales f {JT} WHERE t.description = 'standard VAT rate'",
    f"SELECT COUNT(*) FROM fact_sales f {JT} WHERE t.description = 'standard VAT rate'",
    "SELECT COUNT(*) FROM sat_receipt_line sl JOIN ref_tax_group t ON t.tax_group_code = sl.tax_group_code WHERE t.description = 'standard VAT rate'")

add("simple", "On how many distinct days did each store have at least one sale? Return the store name and the number of days.",
    f"SELECT s.store_name, COUNT(DISTINCT f.date_key) FROM fact_sales f {JS} GROUP BY s.store_name",
    f"SELECT s.store_name, COUNT(DISTINCT f.date_key) FROM fact_sales f {JS} GROUP BY s.store_name",
    "SELECT ss.store_name, COUNT(DISTINCT sr.receipt_date) FROM link_receipt_store lrs JOIN sat_store ss ON ss.store_hk = lrs.store_hk JOIN sat_receipt sr ON sr.receipt_hk = lrs.receipt_hk GROUP BY ss.store_name")

# ---- medium
add("medium", "For each store, what is the total sales amount of each supplier type? Return the store name, supplier type and total sales amount.",
    f"SELECT s.store_name, p.supplier_type, SUM(f.sales_amount) FROM fact_sales f {JS} {JP} GROUP BY s.store_name, p.supplier_type",
    f"SELECT s.store_name, st.supplier_type, SUM(f.sales_amount) FROM fact_sales f {JS} {JP} {JSU} {JST} GROUP BY s.store_name, st.supplier_type",
    f"SELECT ss.store_name, ssu.supplier_type, SUM(sl.sales_amount) FROM {L} {JSL} {JLRS} {JSS} {JLPS} {JSSU} GROUP BY ss.store_name, ssu.supplier_type")

add("medium", "Which 5 products measured in kilograms (unit 'KG') had the highest total quantity sold? Products are store-specific. Return the product code, product name, store name and total quantity.",
    f"SELECT p.product_code, p.product_name, p.store_name, SUM(f.quantity) AS q FROM fact_sales f {JP} WHERE p.unit = 'KG' GROUP BY p.product_key, p.product_code, p.product_name, p.store_name ORDER BY q DESC LIMIT 5",
    f"SELECT p.product_code, p.product_name, s.store_name, SUM(f.quantity) AS qty FROM fact_sales f {JP} {JU} JOIN dim_store s ON s.store_key = p.store_key WHERE u.unit = 'KG' GROUP BY p.product_key, p.product_code, p.product_name, s.store_name ORDER BY qty DESC LIMIT 5",
    f"SELECT hp.product_code, sp.product_name, ss.store_name, SUM(sl.quantity) AS q FROM {L} {JSL} {JSP} {JHP} JOIN link_product_store lpst ON lpst.product_hk = l.product_hk JOIN sat_store ss ON ss.store_hk = lpst.store_hk WHERE sp.unit = 'KG' GROUP BY l.product_hk, hp.product_code, sp.product_name, ss.store_name ORDER BY q DESC LIMIT 5")

add("medium", "What is the total sales amount for each day of the week in the store named 'Store 2'? Return the day name and the total sales amount.",
    f"SELECT d.day_name, SUM(f.sales_amount) FROM fact_sales f {JS} {JD} WHERE s.store_name = 'Store 2' GROUP BY d.day_name",
    f"SELECT w.day_name, SUM(f.sales_amount) FROM fact_sales f {JS} {JD} {JW} WHERE s.store_name = 'Store 2' GROUP BY w.day_name",
    f"SELECT c.day_name, SUM(sl.sales_amount) FROM {L} {JSL} {JSR} {JCAL} {JLRS} {JSS} WHERE ss.store_name = 'Store 2' GROUP BY c.day_name")

add("medium", "For each cashier, how many receipts were issued and what was the total sales amount in the second quarter of 2024? Return the cashier name, number of receipts and total sales amount.",
    f"SELECT c.cashier_name, COUNT(DISTINCT f.receipt_no), SUM(f.sales_amount) FROM fact_sales f {JC} {JD} WHERE d.year_no = 2024 AND d.quarter_no = 2 GROUP BY c.cashier_name",
    f"SELECT c.cashier_name, COUNT(DISTINCT f.receipt_no), SUM(f.sales_amount) FROM fact_sales f {JC} {JD} {JM} {JQ} WHERE q.year_no = 2024 AND q.quarter_no = 2 GROUP BY c.cashier_name",
    f"SELECT sc.cashier_name, COUNT(DISTINCT l.receipt_hk), SUM(sl.sales_amount) FROM {L} {JSL} {JLRC} {JSC} {JSR} {JCAL} WHERE c.year_no = 2024 AND c.quarter_no = 2 GROUP BY sc.cashier_name")

add("medium", "For each store and tax group, what is the gross margin percentage, i.e. the gross margin (sales amount minus cost amount) divided by the sales amount, times 100? Return the store name, tax group code and percentage rounded to 2 decimals.",
    f"SELECT s.store_name, t.tax_group_code, ROUND(100.0 * SUM(f.sales_amount - f.cost_amount) / SUM(f.sales_amount), 2) FROM fact_sales f {JS} {JT} GROUP BY s.store_name, t.tax_group_code",
    f"SELECT s.store_name, t.tax_group_code, ROUND(100.0 * SUM(f.sales_amount - f.cost_amount) / SUM(f.sales_amount), 2) FROM fact_sales f {JS} {JT} GROUP BY s.store_name, t.tax_group_code",
    f"SELECT ss.store_name, sl.tax_group_code, ROUND(100.0 * SUM(sl.sales_amount - sl.cost_amount) / SUM(sl.sales_amount), 2) FROM {L} {JSL} {JLRS} {JSS} GROUP BY ss.store_name, sl.tax_group_code")

add("medium", "How many receipts were issued in each hour of the day across both stores? Return the hour and the number of receipts.",
    f"SELECT ti.hour, COUNT(DISTINCT (f.store_key, f.receipt_no)) FROM fact_sales f {JTI} GROUP BY ti.hour",
    f"SELECT ti.hour, COUNT(DISTINCT (f.store_key, f.receipt_no)) FROM fact_sales f {JTI} GROUP BY ti.hour",
    "SELECT sr.receipt_hour, COUNT(*) FROM sat_receipt sr GROUP BY sr.receipt_hour")

add("medium", "What is the average number of lines per receipt in each store? Return the store name and the average rounded to 2 decimals.",
    f"SELECT s.store_name, ROUND(COUNT(*)::numeric / COUNT(DISTINCT f.receipt_no), 2) FROM fact_sales f {JS} GROUP BY s.store_name",
    f"SELECT s.store_name, ROUND(COUNT(*)::numeric / COUNT(DISTINCT f.receipt_no), 2) FROM fact_sales f {JS} GROUP BY s.store_name",
    f"SELECT ss.store_name, ROUND(COUNT(*)::numeric / COUNT(DISTINCT l.receipt_hk), 2) FROM {L} {JLRS} {JSS} GROUP BY ss.store_name")

add("medium", "What was the total sales amount of products from the supplier named 'Bakery C' in each month of 2024? Return the month number and the total sales amount.",
    f"SELECT d.month_no, SUM(f.sales_amount) FROM fact_sales f {JP} {JD} WHERE p.supplier_name = 'Bakery C' AND d.year_no = 2024 GROUP BY d.month_no",
    f"SELECT m.month_no, SUM(f.sales_amount) FROM fact_sales f {JP} {JSU} {JD} {JM} {JQ} WHERE su.supplier_name = 'Bakery C' AND q.year_no = 2024 GROUP BY m.month_no",
    f"SELECT c.month_no, SUM(sl.sales_amount) FROM {L} {JSL} {JLPS} {JSSU} {JSR} {JCAL} WHERE ssu.supplier_name = 'Bakery C' AND c.year_no = 2024 GROUP BY c.month_no")

add("medium", "Which 3 suppliers had the most distinct products sold in the store named 'Store 1'? Return the supplier name and the number of distinct products.",
    f"SELECT p.supplier_name, COUNT(DISTINCT f.product_key) AS n FROM fact_sales f {JS} {JP} WHERE s.store_name = 'Store 1' GROUP BY p.supplier_name ORDER BY n DESC LIMIT 3",
    f"SELECT su.supplier_name, COUNT(DISTINCT f.product_key) AS n FROM fact_sales f {JS} {JP} {JSU} WHERE s.store_name = 'Store 1' GROUP BY su.supplier_name ORDER BY n DESC LIMIT 3",
    f"SELECT ssu.supplier_name, COUNT(DISTINCT l.product_hk) AS n FROM {L} {JLRS} {JSS} {JLPS} {JSSU} WHERE ss.store_name = 'Store 1' GROUP BY ssu.supplier_name ORDER BY n DESC LIMIT 3")

add("medium", "For returns (receipt lines with negative quantity), what are the total sales amount and the total cost amount in each store? Return the store name, total sales amount and total cost amount.",
    f"SELECT s.store_name, SUM(f.sales_amount), SUM(f.cost_amount) FROM fact_sales f {JS} WHERE f.quantity < 0 GROUP BY s.store_name",
    f"SELECT s.store_name, SUM(f.sales_amount), SUM(f.cost_amount) FROM fact_sales f {JS} WHERE f.quantity < 0 GROUP BY s.store_name",
    f"SELECT ss.store_name, SUM(sl.sales_amount), SUM(sl.cost_amount) FROM {L} {JSL} {JLRS} {JSS} WHERE sl.quantity < 0 GROUP BY ss.store_name")

# ---- hard
add("hard", "For each store, which cashier issued the most receipts? Return the store name, cashier name and number of receipts.",
    top1(f"SELECT s.store_name, ca.cashier_name, COUNT(DISTINCT f.receipt_no) AS v FROM fact_sales f {JS} JOIN dim_cashier ca ON ca.cashier_key = f.cashier_key GROUP BY s.store_name, ca.cashier_name", "store_name", "store_name, cashier_name, v"),
    top1(f"SELECT s.store_name, ca.cashier_name, COUNT(DISTINCT f.receipt_no) AS v FROM fact_sales f {JS} JOIN dim_cashier ca ON ca.cashier_key = f.cashier_key GROUP BY s.store_name, ca.cashier_name", "store_name", "store_name, cashier_name, v"),
    top1("SELECT ss.store_name, sc.cashier_name, COUNT(*) AS v FROM link_receipt_cashier lrc JOIN sat_cashier sc ON sc.cashier_hk = lrc.cashier_hk JOIN link_receipt_store lrs ON lrs.receipt_hk = lrc.receipt_hk JOIN sat_store ss ON ss.store_hk = lrs.store_hk GROUP BY ss.store_name, sc.cashier_name", "store_name", "store_name, cashier_name, v"))

add("hard", "For each store, which day of the week has the highest average daily sales amount? The average daily sales amount is the total sales amount on that day of the week divided by the number of distinct dates with sales on that day of the week. Return the store name, day name and average daily sales amount rounded to 2 decimals.",
    top1(f"SELECT s.store_name, d.day_name, SUM(f.sales_amount) / COUNT(DISTINCT f.date_key) AS v FROM fact_sales f {JS} {JD} GROUP BY s.store_name, d.day_name", "store_name", "store_name, day_name, ROUND(v, 2)"),
    top1(f"SELECT s.store_name, w.day_name, SUM(f.sales_amount) / COUNT(DISTINCT f.date_key) AS v FROM fact_sales f {JS} {JD} {JW} GROUP BY s.store_name, w.day_name", "store_name", "store_name, day_name, ROUND(v, 2)"),
    top1(f"SELECT ss.store_name, c.day_name, SUM(sl.sales_amount) / COUNT(DISTINCT sr.receipt_date) AS v FROM {L} {JSL} {JSR} {JCAL} {JLRS} {JSS} GROUP BY ss.store_name, c.day_name", "store_name", "store_name, day_name, ROUND(v, 2)"))

add("hard", "In each store, what percentage of the total sales amount comes from the 10 products with the highest sales amount in that store? Return the store name and the percentage rounded to 2 decimals.",
    "WITH t AS (SELECT f.store_key, f.product_key, SUM(f.sales_amount) AS v, ROW_NUMBER() OVER (PARTITION BY f.store_key ORDER BY SUM(f.sales_amount) DESC) AS rn FROM fact_sales f GROUP BY f.store_key, f.product_key) SELECT s.store_name, ROUND(100.0 * SUM(t.v) FILTER (WHERE t.rn <= 10) / SUM(t.v), 2) FROM t JOIN dim_store s ON s.store_key = t.store_key GROUP BY s.store_name",
    "WITH t AS (SELECT f.store_key, f.product_key, SUM(f.sales_amount) AS v, ROW_NUMBER() OVER (PARTITION BY f.store_key ORDER BY SUM(f.sales_amount) DESC) AS rn FROM fact_sales f GROUP BY f.store_key, f.product_key) SELECT s.store_name, ROUND(100.0 * SUM(t.v) FILTER (WHERE t.rn <= 10) / SUM(t.v), 2) FROM t JOIN dim_store s ON s.store_key = t.store_key GROUP BY s.store_name",
    f"WITH t AS (SELECT lrs.store_hk, l.product_hk, SUM(sl.sales_amount) AS v, ROW_NUMBER() OVER (PARTITION BY lrs.store_hk ORDER BY SUM(sl.sales_amount) DESC) AS rn FROM {L} {JSL} {JLRS} GROUP BY lrs.store_hk, l.product_hk) SELECT ss.store_name, ROUND(100.0 * SUM(t.v) FILTER (WHERE t.rn <= 10) / SUM(t.v), 2) FROM t JOIN sat_store ss ON ss.store_hk = t.store_hk GROUP BY ss.store_name")

add("hard", "For each month of 2024, what percentage of the total sales amount of the store named 'Store 1' was generated on weekends (Saturday and Sunday)? Return the month number and the percentage rounded to 2 decimals.",
    f"SELECT d.month_no, ROUND(100.0 * SUM(f.sales_amount) FILTER (WHERE d.is_weekend) / SUM(f.sales_amount), 2) FROM fact_sales f {JS} {JD} WHERE s.store_name = 'Store 1' AND d.year_no = 2024 GROUP BY d.month_no",
    f"SELECT m.month_no, ROUND(100.0 * SUM(f.sales_amount) FILTER (WHERE w.is_weekend) / SUM(f.sales_amount), 2) FROM fact_sales f {JS} {JD} {JW} {JM} {JQ} WHERE s.store_name = 'Store 1' AND q.year_no = 2024 GROUP BY m.month_no",
    f"SELECT c.month_no, ROUND(100.0 * SUM(sl.sales_amount) FILTER (WHERE c.is_weekend) / SUM(sl.sales_amount), 2) FROM {L} {JSL} {JSR} {JCAL} {JLRS} {JSS} WHERE ss.store_name = 'Store 1' AND c.year_no = 2024 GROUP BY c.month_no")

add("hard", "How many products of the store named 'Store 1' appear on at least one receipt line but never on a weekend (Saturday or Sunday)? Return a single value.",
    f"SELECT COUNT(*) FROM (SELECT f.product_key FROM fact_sales f {JS} {JD} WHERE s.store_name = 'Store 1' GROUP BY f.product_key HAVING NOT BOOL_OR(d.is_weekend)) x",
    f"SELECT COUNT(*) FROM (SELECT f.product_key FROM fact_sales f {JS} {JD} {JW} WHERE s.store_name = 'Store 1' GROUP BY f.product_key HAVING NOT BOOL_OR(w.is_weekend)) x",
    f"SELECT COUNT(*) FROM (SELECT l.product_hk FROM {L} {JSR} {JCAL} {JLRS} {JSS} WHERE ss.store_name = 'Store 1' GROUP BY l.product_hk HAVING NOT BOOL_OR(c.is_weekend)) x")

add("hard", "For each store, in which quarter of 2024 was the gross margin percentage (gross margin divided by sales amount, times 100) the highest? Return the store name, quarter number and percentage rounded to 2 decimals.",
    top1(f"SELECT s.store_name, d.quarter_no, 100.0 * SUM(f.sales_amount - f.cost_amount) / SUM(f.sales_amount) AS v FROM fact_sales f {JS} {JD} WHERE d.year_no = 2024 GROUP BY s.store_name, d.quarter_no", "store_name", "store_name, quarter_no, ROUND(v, 2)"),
    top1(f"SELECT s.store_name, q.quarter_no, 100.0 * SUM(f.sales_amount - f.cost_amount) / SUM(f.sales_amount) AS v FROM fact_sales f {JS} {JD} {JM} {JQ} WHERE q.year_no = 2024 GROUP BY s.store_name, q.quarter_no", "store_name", "store_name, quarter_no, ROUND(v, 2)"),
    top1(f"SELECT ss.store_name, c.quarter_no, 100.0 * SUM(sl.sales_amount - sl.cost_amount) / SUM(sl.sales_amount) AS v FROM {L} {JSL} {JSR} {JCAL} {JLRS} {JSS} WHERE c.year_no = 2024 GROUP BY ss.store_name, c.quarter_no", "store_name", "store_name, quarter_no, ROUND(v, 2)"))

add("hard", "How many receipts in each store have a total sales amount above 20 EUR, where the total is the sum of the receipt's lines? Return the store name and the number of receipts.",
    "SELECT s.store_name, COUNT(*) FROM (SELECT f.store_key, f.receipt_no FROM fact_sales f GROUP BY f.store_key, f.receipt_no HAVING SUM(f.sales_amount) > 20) r JOIN dim_store s ON s.store_key = r.store_key GROUP BY s.store_name",
    "SELECT s.store_name, COUNT(*) FROM (SELECT f.store_key, f.receipt_no FROM fact_sales f GROUP BY f.store_key, f.receipt_no HAVING SUM(f.sales_amount) > 20) r JOIN dim_store s ON s.store_key = r.store_key GROUP BY s.store_name",
    f"SELECT ss.store_name, COUNT(*) FROM (SELECT l.receipt_hk FROM {L} {JSL} GROUP BY l.receipt_hk HAVING SUM(sl.sales_amount) > 20) r JOIN link_receipt_store lrs ON lrs.receipt_hk = r.receipt_hk JOIN sat_store ss ON ss.store_hk = lrs.store_hk GROUP BY ss.store_name")

add("hard", "For each store, what is the difference between the average receipt value on weekends and on weekdays (weekend minus weekday)? The receipt value is the sum of the receipt's lines. Return the store name and the difference rounded to 2 decimals.",
    f"WITH r AS (SELECT f.store_key, f.receipt_no, d.is_weekend, SUM(f.sales_amount) AS v FROM fact_sales f {JD} GROUP BY f.store_key, f.receipt_no, d.is_weekend) SELECT s.store_name, ROUND(AVG(r.v) FILTER (WHERE r.is_weekend) - AVG(r.v) FILTER (WHERE NOT r.is_weekend), 2) FROM r JOIN dim_store s ON s.store_key = r.store_key GROUP BY s.store_name",
    f"WITH r AS (SELECT f.store_key, f.receipt_no, w.is_weekend, SUM(f.sales_amount) AS v FROM fact_sales f {JD} {JW} GROUP BY f.store_key, f.receipt_no, w.is_weekend) SELECT s.store_name, ROUND(AVG(r.v) FILTER (WHERE r.is_weekend) - AVG(r.v) FILTER (WHERE NOT r.is_weekend), 2) FROM r JOIN dim_store s ON s.store_key = r.store_key GROUP BY s.store_name",
    f"WITH r AS (SELECT l.receipt_hk, c.is_weekend, SUM(sl.sales_amount) AS v FROM {L} {JSL} {JSR} {JCAL} GROUP BY l.receipt_hk, c.is_weekend) SELECT ss.store_name, ROUND(AVG(r.v) FILTER (WHERE r.is_weekend) - AVG(r.v) FILTER (WHERE NOT r.is_weekend), 2) FROM r JOIN link_receipt_store lrs ON lrs.receipt_hk = r.receipt_hk JOIN sat_store ss ON ss.store_hk = lrs.store_hk GROUP BY ss.store_name")

add("hard", "Among EAN codes sold in both stores, for how many is the average unit price over receipt lines higher in the store named 'Store 1' than in the store named 'Store 2'? Return a single value.",
    f"WITH e AS (SELECT p.ean, AVG(f.unit_price) FILTER (WHERE s.store_name = 'Store 1') AS a1, AVG(f.unit_price) FILTER (WHERE s.store_name = 'Store 2') AS a2 FROM fact_sales f {JP} {JS} WHERE p.ean IS NOT NULL GROUP BY p.ean) SELECT COUNT(*) FROM e WHERE a1 > a2",
    f"WITH e AS (SELECT p.ean, AVG(f.unit_price) FILTER (WHERE s.store_name = 'Store 1') AS a1, AVG(f.unit_price) FILTER (WHERE s.store_name = 'Store 2') AS a2 FROM fact_sales f {JP} {JS} WHERE p.ean IS NOT NULL GROUP BY p.ean) SELECT COUNT(*) FROM e WHERE a1 > a2",
    f"WITH e AS (SELECT sp.ean, AVG(sl.unit_price) FILTER (WHERE ss.store_name = 'Store 1') AS a1, AVG(sl.unit_price) FILTER (WHERE ss.store_name = 'Store 2') AS a2 FROM {L} {JSL} {JSP} {JLRS} {JSS} WHERE sp.ean IS NOT NULL GROUP BY sp.ean) SELECT COUNT(*) FROM e WHERE a1 > a2")

add("hard", "For each supplier type, which month of 2024 had the highest total sales amount across both stores? Return the supplier type, month number and total sales amount.",
    top1(f"SELECT p.supplier_type, d.month_no, SUM(f.sales_amount) AS v FROM fact_sales f {JP} {JD} WHERE d.year_no = 2024 GROUP BY p.supplier_type, d.month_no", "supplier_type", "supplier_type, month_no, v"),
    top1(f"SELECT st.supplier_type, m.month_no, SUM(f.sales_amount) AS v FROM fact_sales f {JP} {JSU} {JST} {JD} {JM} {JQ} WHERE q.year_no = 2024 GROUP BY st.supplier_type, m.month_no", "supplier_type", "supplier_type, month_no, v"),
    top1(f"SELECT ssu.supplier_type, c.month_no, SUM(sl.sales_amount) AS v FROM {L} {JSL} {JLPS} {JSSU} {JSR} {JCAL} WHERE c.year_no = 2024 GROUP BY ssu.supplier_type, c.month_no", "supplier_type", "supplier_type, month_no, v"))

# ---- keep tiers contiguous: Q01-Q20 simple, Q21-Q40 medium, Q41-Q60 hard (stable within a tier)
_TIER_ORDER = {"simple": 0, "medium": 1, "hard": 2}
Q.sort(key=lambda q: (_TIER_ORDER[q["tier"]], int(q["id"][1:])))
for _i, _q in enumerate(Q, 1):
    _q["id"] = f"Q{_i:02d}"
