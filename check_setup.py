"""Checks everything the experiment needs before any model is called. Makes no API calls.

    python check_setup.py
"""
import importlib, json, os, sys

problems = []
def check(ok, good, bad):
    print(("  ok    " if ok else "  FIX   ") + (good if ok else bad))
    if not ok:
        problems.append(bad)

print("Python and packages")
check(sys.version_info >= (3, 10), f"Python {sys.version.split()[0]}", "Python 3.10 or newer is needed")
for pkg in ("psycopg2", "openai"):
    try:
        importlib.import_module(pkg); check(True, pkg, "")
    except ImportError:
        check(False, "", f"package {pkg} missing: python -m pip install -r requirements.txt")
for pkg in ("pandas", "statsmodels"):
    try:
        importlib.import_module(pkg); print(f"  ok    {pkg} (for the GEE check in stats.py)")
    except ImportError:
        print(f"  note  {pkg} not installed: stats.py will skip the GEE check")

print("Database")
try:
    from common import connect, run_query, VARIANTS, READER_ROLE
    conn = connect()
    with conn.cursor() as cur:
        cur.execute("SHOW server_version"); ver = cur.fetchone()[0]
        cur.execute("SHOW server_encoding"); enc = cur.fetchone()[0]
    conn.rollback()
    check(True, f"connected, PostgreSQL {ver} (write this version into Sect. 3.5)", "")
    check(enc == "UTF8", "database encoding UTF8", f"database encoding is {enc}: recreate it with createdb -E UTF8 -T template0 worldcist")
    expected = {"star": ("fact_sales", 24575), "snowflake": ("fact_sales", 24575), "datavault": ("sat_receipt_line", 24575)}
    for v, (t, n) in expected.items():
        try:
            got = run_query(conn, v, f"SELECT COUNT(*) FROM {t}")[0][0]
            check(got == n, f"{v}.{t}: {got} rows", f"{v}.{t} has {got} rows, expected {n}: run build_warehouses.sql again")
        except Exception as e:
            conn.rollback(); check(False, "", f"schema {v} not built ({str(e).splitlines()[0]}): run build_warehouses.sql")
    if READER_ROLE:
        try:
            run_query(conn, "star", "SELECT COUNT(*) FROM pos.receipt"); check(False, "", "the reader role can still read schema pos")
        except Exception:
            conn.rollback(); check(True, f"queries run as {READER_ROLE}, which cannot read the source data", "")
except Exception as e:
    check(False, "", f"cannot connect: {str(e).strip().splitlines()[0]}. Load postavke.ps1 / postavke.sh in this window")

print("Questions")
if os.path.exists("questions.json"):
    q = json.load(open("questions.json", encoding="utf-8"))
    check(len(q) == 60, "questions.json has 60 questions", f"questions.json has {len(q)} questions: run validate_gold.py")
else:
    check(False, "", "questions.json missing: run python validate_gold.py")

print("Models and keys")
if os.path.exists("models.json"):
    for m in json.load(open("models.json", encoding="utf-8"))["models"]:
        env = m.get("api_key_env", "OPENAI_API_KEY")
        check("<" not in m["model"], f"{m['name']}: model {m['model']}", f"{m['name']}: replace the placeholder model name")
        check(env == "NONE" or bool(os.environ.get(env)), f"{m['name']}: key {env} is set", f"{m['name']}: {env} is not set in this window")
else:
    print("  note  no models.json (only needed for run_all.py; copy models.example.json)")

leftovers = [f for f in os.listdir("results")] if os.path.isdir("results") else []
if "test.jsonl" in leftovers:
    check(False, "", "results/test.jsonl from the pipeline test is still there: delete it")

print("\nAll checks passed." if not problems else f"\n{len(problems)} thing(s) to fix before running the models.")
sys.exit(1 if problems else 0)
