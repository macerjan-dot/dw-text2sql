"""First-pass (rule-based) proposal of error categories for errors_for_coding.csv.

    python precode_errors.py            # writes errors_precoded.csv

Every row gets a category and the rule that produced it (column rule). Cases that no rule settles are
classified in MANUAL below after reading the query. Rows where no specific rule fired get 'misc' with rule 'default' and should be
looked at first. Categories as in Sect. 3.5 / UPUTE.md: schema_linking, join, group_by, nesting, invalid_sql,
fan_out, hierarchy_level, misc, plus two sub-types of misc that emerged during coding:
zero_fill (empty periods/groups added with zero values) and returns_excluded (return lines left out of 'sold')."""
import csv, json, re
from collections import Counter
from decimal import Decimal
from common import connect, run_query, same_result

SQLSTATE_RULES = {"42P01": "schema_linking", "42703": "schema_linking", "42702": "schema_linking",
                  "42803": "group_by", "42601": "invalid_sql", "42883": "invalid_sql", "42804": "invalid_sql",
                  "42P10": "invalid_sql", "42846": "invalid_sql", "22012": "misc", "21000": "nesting"}


def nums(rows):
    out = []
    for r in rows:
        for v in r:
            if isinstance(v, (int, float, Decimal)) and not isinstance(v, bool):
                out.append(float(v))
    return out


def classify(r, q, conn):
    st = r["status"]
    if st == "exec_error":
        if r.get("sqlstate") == "42P01" and "missing FROM-clause entry" in (r.get("error") or ""):
            return "invalid_sql", "sqlstate 42P01: table alias used but not defined in the query"
        return SQLSTATE_RULES.get(r.get("sqlstate"), "invalid_sql"), f"sqlstate {r.get('sqlstate')}"
    if st == "timeout":
        return "join", "timeout (usually a missing join condition)"
    if st == "no_sql":
        return "misc", "no SQL returned"
    sql, gold = r["sql"], q["gold"][r["variant"]]
    try:
        g = run_query(conn, r["variant"], gold)
        p = run_query(conn, r["variant"], sql)
    except Exception as e:
        conn.rollback()
        return "misc", f"could not re-run ({type(e).__name__})"
    from common import normalize
    ng, npred = normalize(g), normalize(p)
    extra = npred - ng
    if len(p) > len(g) and not (ng - npred):
        # every ground-truth row is present; check that the extra rows only carry zero/NULL measures
        def zero_row(row):
            vals = [v for v in row if v is None or (isinstance(v, (int, float, Decimal)) and not isinstance(v, bool))]
            return any(v is None or float(v) == 0.0 for v in vals)
        extra_rows = [row for row in p if normalize([row]) <= extra]
        if extra_rows and all(zero_row(row) for row in extra_rows):
            return "zero_fill", f"ground truth plus {len(p) - len(g)} added rows with zero/NULL measures"
    if re.search(r"quantity\s*>=?\s*0\b", sql, re.I) and not re.search(r"quantity\s*>", gold, re.I):
        return "returns_excluded", "excludes return lines (quantity > 0) not excluded by the ground truth"
    gcols = len(g[0]) if g else 0
    pcols = len(p[0]) if p else 0
    if gcols and pcols and gcols != pcols:
        return "misc", f"{pcols} columns instead of {gcols}"
    if "2024" in q["question"] and "2024" not in sql and not re.search(r"year", sql, re.I):
        return "hierarchy_level", "year filter missing (data run into 2025)"
    if len(p) != len(g):
        if re.search(r"\b(RANK|ROW_NUMBER|DENSE_RANK|OVER)\b", gold, re.I) or re.search(r"\bWITH\b|\(\s*SELECT", gold, re.I):
            return "nesting", f"{len(p)} rows instead of {len(g)} (query with subquery/window)"
        return "group_by", f"{len(p)} rows instead of {len(g)}"
    gn, pn = sorted(nums(g)), sorted(nums(p))
    if gn and len(gn) == len(pn):
        ratios = [b / a for a, b in zip(gn, pn) if a not in (0.0,) and b not in (0.0,)]
        if ratios and all(x > 1.0001 for x in ratios) and sum(x > 1.0001 for x in ratios) == len(ratios):
            return "fan_out", "all values larger than ground truth (double counting)"
    gold_tables = set(re.findall(r"\b(?:FROM|JOIN)\s+(\w+)", gold, re.I))
    pred_tables = set(re.findall(r"\b(?:FROM|JOIN)\s+(\w+)", sql, re.I))
    if pred_tables - gold_tables and not (gold_tables - pred_tables):
        return "fan_out" if len(pred_tables) > len(gold_tables) else "schema_linking", "extra tables joined"
    if gold_tables - pred_tables:
        return "schema_linking", "different tables than the ground truth: " + ", ".join(sorted(gold_tables ^ pred_tables))[:80]
    return "misc", "default"


# Manual review of the cases the rules could not settle (proposal; the author confirms or changes them).
# key: (model, variant, qid) -> (category, note)
MANUAL = {
    ("openai/gpt-6-luna", "snowflake", "Q31"): ("join", "manual: supplier-type condition placed in a LEFT JOIN, so every store total is repeated for each supplier type"),
    ("openai/gpt-6-luna", "snowflake", "Q34"): ("join", "manual: quarter filter placed in the ON clause of a LEFT JOIN, so receipts from all quarters are counted"),
    ("openai/gpt-6-luna", "snowflake", "Q36"): ("misc", "manual: tries to add empty hours, but COUNT(DISTINCT (store_key, receipt_no)) counts the all-NULL row as 1, so empty hours get 1 instead of 0"),
    ("deepseek/deepseek-v4.1-flash", "snowflake", "Q36"): ("misc", "manual: tries to add empty hours, but COUNT(DISTINCT (store_key, receipt_no)) counts the all-NULL row as 1, so empty hours get 1 instead of 0"),
    ("anthropic/claude-haiku-5.5", "star", "Q08"): ("misc", "manual: answer starts with prose instead of SQL, so no query was extracted (the SQL after the prose is correct)"),
    ("deepseek/deepseek-v4.1-flash", "star", "Q58"): ("misc", "manual: empty answer, output limit of 16,000 tokens reached"),
}


def main():
    qs = {q["id"]: q for q in json.load(open("questions.json", encoding="utf-8"))}
    rows = list(csv.DictReader(open("errors_for_coding.csv", encoding="utf-8-sig")))
    runs = {}
    import glob
    for f in glob.glob("results/*.jsonl"):
        for l in open(f, encoding="utf-8"):
            r = json.loads(l)
            runs[(r["model"], r["variant"], r["qid"], str(r["rep"]))] = r
    conn = connect()
    col = next(h for h in rows[0] if h.startswith("error_category"))
    out = []
    cache = {}
    for row in rows:
        r = runs[(row["model"], row["variant"], row["qid"], row["rep"])]
        key = (r["variant"], r["qid"], r.get("sql"), r["status"], r.get("sqlstate"))
        if key not in cache:
            cache[key] = classify(r, qs[r["qid"]], conn)
        cat, rule = cache[key]
        mk = (row["model"], row["variant"], row["qid"])
        if mk in MANUAL and cat in ("group_by", "fan_out", "misc"):   # only the cases the rules left open
            cat, rule = MANUAL[mk]
        row[col] = cat
        row["rule"] = rule
        row["coding_status"] = "reviewed" if (cat in ("zero_fill", "returns_excluded") or rule.startswith("manual:") or rule.startswith("sqlstate")) else "check"
        out.append(row)
    with open("errors_precoded.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader(); w.writerows(out)
    c = Counter(r[col] for r in out)
    print(f"{len(out)} failed runs, {len(cache)} distinct (variant, question, SQL) cases ->", dict(c))


if __name__ == "__main__":
    main()
