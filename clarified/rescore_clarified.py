"""Re-scores the saved SQL of the follow-up run without calling any model.
Needed because the local PostgreSQL server stopped during the cloud run (from 08:15 on 28 Nov 2026), so later
runs were recorded as exec_error 'connection already closed'. The generated SQL had already been saved for every
run, so each query is executed again against the ground truth exactly as run_clarified.py does; the original
status is kept in the field status_at_run.

    python clarified/rescore_clarified.py"""
import glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT); os.chdir(ROOT)
import psycopg2
from common import connect, run_query, same_result
qs = {q["id"]: q for q in json.load(open("questions.json", encoding="utf-8"))}
conn = connect(); changed = 0
for path in sorted(glob.glob(os.path.join(HERE, "results_clarified", "*.jsonl"))):
    if path.endswith(".mock.jsonl"): continue
    recs = [json.loads(l) for l in open(path, encoding="utf-8")]
    for r in recs:
        r.setdefault("status_at_run", r["status"])
        for k in ("sqlstate", "error", "rows"): r.pop(k, None)
        sql = r["sql"]
        if not sql or not re.match(r"^\s*(SELECT|WITH)\b", sql, flags=re.I):
            r["status"] = "no_sql"; continue
        gold = run_query(conn, r["variant"], qs[r["qid"]]["gold"][r["variant"]])
        try:
            rows = run_query(conn, r["variant"], sql, 30000)
            r["status"] = "correct" if same_result(rows, gold) else "wrong_result"; r["rows"] = len(rows)
        except psycopg2.errors.QueryCanceled:
            conn.rollback(); r["status"] = "timeout"
        except psycopg2.Error as e:
            conn.rollback(); r.update(status="exec_error", sqlstate=e.pgcode, error=(e.pgerror or str(e)).strip()[:300])
        changed += r["status"] != r["status_at_run"]
    with open(path, "w", encoding="utf-8") as f:
        for r in recs: f.write(json.dumps(r, ensure_ascii=False) + "\n")
print("re-scored; status changed for", changed, "runs")
