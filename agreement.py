"""Agreement between two coders of the failed runs (Cohen's kappa), for Sect. 3.5.

    python agreement.py errors_coded_A.csv errors_coded_B.csv

Both files are copies of errors_for_coding.csv, each filled in by one coder (CSV or XLSX).
Rows are matched by model, variant, question and run. Prints kappa, raw agreement and the disagreements."""
import sys
from collections import Counter
from stats import read_coded, CATEGORIES
import csv

def rows(path):
    if path.lower().endswith(".xlsx"):
        import openpyxl
        it = openpyxl.load_workbook(path, read_only=True).active.iter_rows(values_only=True)
        header = [str(h) for h in next(it)]
        data = [dict(zip(header, r)) for r in it]
    else:
        data = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    col = next(h for h in data[0] if h.startswith("error_category"))
    read_coded(path)                                   # validates the categories
    return {(r["model"], r["variant"], r["qid"], str(r["rep"])): (r.get(col) or "").strip().lower() for r in data}

def cohen_kappa(pairs):
    n = len(pairs)
    po = sum(a == b for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / n ** 2
    return po, (po - pe) / (1 - pe) if pe < 1 else 1.0

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    A, B = rows(sys.argv[1]), rows(sys.argv[2])
    keys = sorted(k for k in A if k in B and A[k] and B[k])
    if not keys:
        sys.exit("no rows coded by both coders")
    po, kappa = cohen_kappa([(A[k], B[k]) for k in keys])
    print(f"rows coded by both: {len(keys)}  raw agreement: {100 * po:.1f}%  Cohen's kappa: {kappa:.3f}")
    for k in keys:
        if A[k] != B[k]:
            print("  disagreement", *k, A[k], "vs", B[k])
