"""Shared helpers: database access and result normalization for execution accuracy."""
import os, re
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
import psycopg2

VARIANTS = ["star", "snowflake", "datavault"]
# Optional (see reader_role.sql): run every query as a role that can read only the star, snowflake and
# datavault schemas, so a generated query cannot read the source (pos) or staging (stg) data.
READER_ROLE = re.sub(r"[^\w]", "", os.environ.get("WORLDCIST_READER_ROLE", ""))

def connect():
    """Connection settings come from the standard PG* environment variables (PGHOST, PGPORT, PGDATABASE, PGUSER, PGPASSWORD)."""
    return psycopg2.connect("")

def run_query(conn, variant, sql, timeout_ms=30000):
    """Execute one query read-only inside the given variant schema. Returns list of row tuples."""
    with conn.cursor() as cur:
        try:
            cur.execute("SET TRANSACTION READ ONLY")
            if READER_ROLE:                      # optional: role that can only read the three warehouse schemas
                cur.execute(f"SET LOCAL ROLE {READER_ROLE}")
            cur.execute(f"SET LOCAL search_path TO {variant}")
            cur.execute(f"SET LOCAL statement_timeout = {int(timeout_ms)}")
            cur.execute(sql)
            rows = cur.fetchall() if cur.description else []
        finally:
            conn.rollback()
    return rows

def _norm(v):
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return str(v)
    if isinstance(v, (int, float, Decimal)):
        d = v if isinstance(v, Decimal) else Decimal(repr(v))
        return str(d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
    return str(v).strip()

def normalize(rows):
    """Multiset of rows; numbers rounded to 2 decimals; row order and column order are ignored."""
    return Counter(tuple(sorted(_norm(v) for v in row)) for row in rows)

def same_result(rows_a, rows_b):
    return normalize(rows_a) == normalize(rows_b)

def count_joins(sql):
    return len(re.findall(r"\bJOIN\b", sql, flags=re.I))

def tables_used(sql):
    return sorted(set(re.findall(r"\b(?:FROM|JOIN)\s+((?:dim|fact|hub|link|sat|ref)_\w+)", sql, flags=re.I)))
