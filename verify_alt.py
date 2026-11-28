"""Checks the two alternative-reading categories: returns_excluded runs must equal the ground truth once the
quantity > 0 filter is replaced by TRUE; zero_fill was already checked by the rule itself."""
import csv, json, re, collections
from common import connect, run_query, same_result
qs = {q["id"]: q for q in json.load(open("questions.json", encoding="utf-8"))}
rows = list(csv.DictReader(open("errors_precoded.csv", encoding="utf-8-sig")))
col = next(h for h in rows[0] if h.startswith("error_category"))
conn = connect(); cache = {}; res = collections.Counter()
for r in rows:
    if r[col] != "returns_excluded": continue
    k = (r["variant"], r["qid"], r["sql"])
    if k not in cache:
        sql2 = re.sub(r"(\w+\.)?quantity\s*>=?\s*0\b", "TRUE", r["sql"], flags=re.I)
        try:
            ok = same_result(run_query(conn, r["variant"], sql2), run_query(conn, r["variant"], r["gold_sql"]))
        except Exception as e:
            conn.rollback(); ok = f"err {type(e).__name__}"
        cache[k] = ok
    res[(r["qid"], r["variant"], cache[k])] += 1
for k, v in sorted(res.items()): print(k, v)
