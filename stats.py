"""Additional statistics for the paper, computed from results/*.jsonl (run after analyze.py).

    python stats.py                       # writes results_stats.md and paper_tables.md
    python stats.py --coded errors_coded.csv   # also fills the manual error categories into Table 6

results_stats.md
  - execution accuracy per model and variant with 95% cluster-bootstrap confidence intervals
    (questions are resampled, so the three runs of a question stay together)
  - exact McNemar test per model and pooled over models (majority outcome of the three runs),
    with b, c, exact two-sided p and the Bonferroni level 0.05/3
  - logistic regression estimated with GEE (correct ~ variant + model, clustered by question),
    a check that does not assume independence between models on the same question (needs statsmodels)
  - accuracy by model and tier, runs cut off by the output limit, agreement of the three runs
paper_tables.md
  - Tables 3-6 in the layout used in the paper, ready to copy
"""
import argparse, csv, glob, json, math, random, sys, warnings
warnings.filterwarnings("ignore")   # statsmodels warns on perfect separation; handled below
from collections import Counter, defaultdict
from common import VARIANTS

NAMES = {"star": "Star", "snowflake": "Snowflake", "datavault": "Data Vault"}
PAIRS = [("star", "snowflake"), ("star", "datavault"), ("snowflake", "datavault")]
ALPHA = 0.05 / 3
CATEGORIES = ["schema_linking", "join", "group_by", "nesting", "invalid_sql", "fan_out", "hierarchy_level", "misc",
              "zero_fill", "returns_excluded"]
ALT_READINGS = ("zero_fill", "returns_excluded")   # sub-types of misc: defensible alternative readings of the question
CAT_LABEL = {"schema_linking": "Schema linking", "join": "JOIN", "group_by": "GROUP BY", "nesting": "Nesting and set operations",
             "invalid_sql": "Invalid SQL", "fan_out": "Fan-out", "hierarchy_level": "Wrong hierarchy level", "misc": "Miscellaneous",
             "zero_fill": "Misc.: empty groups added with zero", "returns_excluded": "Misc.: return lines excluded"}  # "misc" = other miscellaneous


def load_runs():
    runs = [json.loads(l) for f in sorted(glob.glob("results/*.jsonl")) for l in open(f, encoding="utf-8")]
    runs = [r for r in runs if r.get("status") != "api_error"]
    if not runs:
        sys.exit("no results found in results/")
    return runs


def ok(r):
    return r["status"] == "correct"


def pct(k, n):
    return f"{100 * k / n:.1f}" if n else "–"


def exact_mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, k) for k in range(0, min(b, c) + 1)) / 2 ** n)


def fmt_p(p):
    return "< 0.0001" if p < 0.0001 else f"{p:.4f}"


def bootstrap_ci(runs, B=2000, seed=2027):
    """95% percentile CI of accuracy; resampling unit = question (all models, variants and runs of it together)."""
    by_q = defaultdict(list)
    for r in runs:
        by_q[r["qid"]].append(ok(r))
    qs = sorted(by_q)
    rng = random.Random(seed)
    stats = []
    for _ in range(B):
        k = n = 0
        for q in (rng.choice(qs) for _ in qs):
            k += sum(by_q[q]); n += len(by_q[q])
        stats.append(k / n)
    stats.sort()
    return 100 * stats[int(0.025 * B)], 100 * stats[int(0.975 * B) - 1]


def majority(runs):
    m = defaultdict(list)
    for r in runs:
        m[(r["model"], r["qid"], r["variant"])].append(ok(r))
    return {k: sum(v) * 2 > len(v) for k, v in m.items()}


def mcnemar_counts(maj, v1, v2, model=None):
    b = c = 0
    for (m, q, v), val in maj.items():
        if v != v1 or (model and m != model) or (m, q, v2) not in maj:
            continue
        other = maj[(m, q, v2)]
        b += val and not other
        c += other and not val
    return b, c


def md_table(lines, title, header, rows):
    lines.append(f"\n### {title}\n")
    lines.append("| " + " | ".join(header) + " |")
    lines.append("|" + "|".join(":---" if i == 0 else "---:" for i in range(len(header))) + "|")
    for row in rows:
        lines.append("| " + " | ".join(str(c) for c in row) + " |")


def gee(runs, lines):
    try:
        import pandas as pd
        import statsmodels.api as sm
        import statsmodels.formula.api as smf
    except ImportError:
        lines.append("\n_GEE skipped: install pandas and statsmodels (python -m pip install pandas statsmodels)._\n")
        return
    df = pd.DataFrame([{"y": int(ok(r)), "variant": r["variant"], "model": r["model"], "qid": r["qid"]} for r in runs])
    for ref in ("star", "snowflake"):
        formula = f"y ~ C(variant, Treatment('{ref}'))" + (" + C(model)" if df["model"].nunique() > 1 else "")
        try:
            res = smf.gee(formula, groups="qid", data=df, family=sm.families.Binomial(),
                          cov_struct=sm.cov_struct.Exchangeable()).fit()
        except Exception as e:                            # e.g. a variant with 0% or 100% accuracy
            lines.append(f"\n_GEE with reference {ref} failed: {e}_\n")
            continue
        if not all(math.isfinite(x) for x in res.bse):
            lines.append(f"\n_GEE with reference {NAMES[ref]} not estimable (probably a variant or model with 0% or 100% "
                         "accuracy, i.e. perfect separation). Report the McNemar tests instead._\n")
            continue
        rows = []
        for name in res.params.index:
            if not name.startswith("C(variant"):
                continue
            other = name.split("[T.")[1].rstrip("]")
            lo, hi = res.conf_int().loc[name]
            rows.append([f"{NAMES[other]} vs. {NAMES[ref]}", f"{math.exp(res.params[name]):.2f}",
                         f"[{math.exp(lo):.2f}, {math.exp(hi):.2f}]", fmt_p(res.pvalues[name])])
        md_table(lines, f"GEE logistic regression, odds ratio of a correct run (reference: {NAMES[ref]}; "
                 "model as fixed effect; exchangeable correlation within question; robust SE)",
                 ["Comparison", "Odds ratio", "95% CI", "p-value"], rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--coded", help="coded error file (CSV from analyze.py with error_category filled in)")
    a = ap.parse_args()
    runs = load_runs()
    models = sorted({r["model"] for r in runs})
    maj = majority(runs)
    L = [f"# Additional statistics ({len(runs)} runs, {len(models)} models)\n",
         f"Bonferroni-corrected significance level: 0.05/3 = {ALPHA:.4f}."]

    # accuracy with cluster-bootstrap CI
    rows = []
    for m in models + [None]:
        row = [m or "All models"]
        for v in VARIANTS:
            sub = [r for r in runs if r["variant"] == v and (m is None or r["model"] == m)]
            k = sum(ok(r) for r in sub)
            lo, hi = bootstrap_ci(sub) if sub else (0, 0)
            row.append(f"{pct(k, len(sub))} [{lo:.1f}, {hi:.1f}] (n={len(sub)})")
        rows.append(row)
    md_table(L, "Execution accuracy (%) with 95% cluster-bootstrap CI (resampling questions, 2,000 samples)",
             ["Model"] + [NAMES[v] for v in VARIANTS], rows)

    # McNemar per model and pooled
    rows = []
    for m in models + [None]:
        for v1, v2 in PAIRS:
            b, c = mcnemar_counts(maj, v1, v2, m)
            p = exact_mcnemar(b, c)
            rows.append([m or "All models (pooled)", f"{NAMES[v1]} vs. {NAMES[v2]}", b, c, fmt_p(p),
                         "yes" if p < ALPHA else "no"])
    md_table(L, "Exact McNemar test on the majority outcome per question (b: only first correct, c: only second correct)",
             ["Model", "Pair", "b", "c", "p-value", f"p < {ALPHA:.4f}"], rows)

    gee(runs, L)

    # accuracy by model and tier
    rows = []
    for m in models:
        for t in ("simple", "medium", "hard"):
            row = [m, t]
            for v in VARIANTS:
                sub = [ok(r) for r in runs if r["model"] == m and r["tier"] == t and r["variant"] == v]
                row.append(pct(sum(sub), len(sub)))
            rows.append(row)
    md_table(L, "Execution accuracy (%) by model and tier", ["Model", "Tier"] + [NAMES[v] for v in VARIANTS], rows)

    # truncation and stability
    rows = []
    for m in models:
        row = [m]
        for v in VARIANTS:
            sub = [r for r in runs if r["model"] == m and r["variant"] == v]
            row.append(sum(r.get("finish_reason") == "length" for r in sub))
        rows.append(row)
    md_table(L, "Runs cut off by the output limit (finish_reason = length)", ["Model"] + [NAMES[v] for v in VARIANTS], rows)

    grp = defaultdict(list)
    for r in runs:
        grp[(r["model"], r["variant"], r["qid"])].append(ok(r))
    rows = []
    for m in models + [None]:
        row = [m or "All models"]
        for v in VARIANTS:
            g = [x for k, x in grp.items() if k[1] == v and (m is None or k[0] == m)]
            row.append(pct(sum(len(set(x)) == 1 for x in g), len(g)))
        rows.append(row)
    md_table(L, "Share (%) of (model, question) combinations with the same outcome in all runs",
             ["Model"] + [NAMES[v] for v in VARIANTS], rows)
    if a.coded:
        sensitivity(runs, models, read_coded(a.coded), L)
    open("results_stats.md", "w", encoding="utf-8").write("\n".join(L) + "\n")

    # ---------- tables in the layout of the paper ----------
    P = ["# Tables for the paper (copy into Sect. 4)\n",
         "Percentages have one decimal. Check every number against results_tables.md before copying."]
    rows = []
    for m in models + [None]:
        row = [m or "All models"]
        for v in VARIANTS:
            sub = [ok(r) for r in runs if r["variant"] == v and (m is None or r["model"] == m)]
            row.append(pct(sum(sub), len(sub)))
        rows.append(row)
    md_table(P, "Table 3. Execution accuracy (%) by model and schema variant (60 questions x 3 runs = 180 runs per cell)",
             ["Model"] + [NAMES[v] for v in VARIANTS], rows)
    n_pairs = len({(m, q) for (m, q, v) in maj})
    rows = []
    for v1, v2 in PAIRS:
        b, c = mcnemar_counts(maj, v1, v2)
        rows.append([f"{NAMES[v1]} vs. {NAMES[v2].lower() if v2 == 'snowflake' else NAMES[v2]}", b, c, fmt_p(exact_mcnemar(b, c))])
    md_table(P, f"Table 4. Paired comparison of the variants (exact McNemar test on the majority outcome per model and question; n = {n_pairs} pairs)",
             ["Pair", "b", "c", "p-value"], rows)
    bucket = lambda j: "0–1 joins" if j <= 1 else "2–3 joins" if j <= 3 else "4 or more joins"
    rows = []
    for label, f in [("Simple", lambda r: r["tier"] == "simple"), ("Medium", lambda r: r["tier"] == "medium"),
                     ("Hard", lambda r: r["tier"] == "hard")] + \
                    [(b, (lambda b: lambda r: bucket(r["gold_joins"]) == b)(b)) for b in ("0–1 joins", "2–3 joins", "4 or more joins")]:
        row = [label]
        for v in VARIANTS:
            sub = [ok(r) for r in runs if r["variant"] == v and f(r)]
            row.append(pct(sum(sub), len(sub)) if sub else "n/a")
        rows.append(row)
    md_table(P, "Table 5. Execution accuracy (%) by tier and by number of joins in the ground-truth query (all models)",
             ["Group"] + [NAMES[v] for v in VARIANTS], rows)

    def outcome(r):
        if r["status"] == "wrong_result":
            return "Wrong result"
        if r["status"] == "exec_error":
            return "Execution error: unknown table or column" if r.get("sqlstate") in ("42P01", "42703") else "Execution error: other"
        return "Timeout or no SQL"
    fails = [r for r in runs if not ok(r)]
    rows = [[o] + [sum(outcome(r) == o for r in fails if r["variant"] == v) for v in VARIANTS]
            for o in ("Wrong result", "Execution error: unknown table or column", "Execution error: other", "Timeout or no SQL")]
    rows.append(["All failed runs"] + [sum(r["variant"] == v for r in fails) for v in VARIANTS])
    if a.coded:
        coded = read_coded(a.coded)
        for cat in CATEGORIES:
            rows.append([f"Coded: {CAT_LABEL[cat]}"] + [sum(1 for x in coded if x["variant"] == v and x["cat"] == cat) for v in VARIANTS])
        missing = sum(1 for x in coded if not x["cat"])
        if missing:
            rows.append(["Coded: (not yet coded)"] + [sum(1 for x in coded if x["variant"] == v and not x["cat"]) for v in VARIANTS])
    md_table(P, "Table 6. Outcomes of failed runs by schema variant (number of runs)", ["Outcome"] + [NAMES[v] for v in VARIANTS], rows)
    open("paper_tables.md", "w", encoding="utf-8").write("\n".join(P) + "\n")
    print("results_stats.md and paper_tables.md written")


def sensitivity(runs, models, coded, L):
    """Post-hoc sensitivity analysis: runs coded as an alternative reading (ALT_READINGS) count as correct."""
    alt = {x["key"] for x in coded if x["cat"] in ALT_READINGS}
    lenient = [dict(r, status="correct") if (r["model"], r["variant"], r["qid"], str(r["rep"])) in alt else r for r in runs]
    L.append(f"\n## Sensitivity analysis (post hoc): {len(alt)} runs coded as {' or '.join(ALT_READINGS)} counted as correct")
    rows = []
    for m in models + [None]:
        row = [m or "All models"]
        for v in VARIANTS:
            sub = [r for r in lenient if r["variant"] == v and (m is None or r["model"] == m)]
            row.append(pct(sum(ok(r) for r in sub), len(sub)))
        rows.append(row)
    md_table(L, "Lenient execution accuracy (%)", ["Model"] + [NAMES[v] for v in VARIANTS], rows)
    maj = majority(lenient)
    rows = []
    for m in models + [None]:
        for v1, v2 in PAIRS:
            b, c = mcnemar_counts(maj, v1, v2, m)
            p = exact_mcnemar(b, c)
            rows.append([m or "All models (pooled)", f"{NAMES[v1]} vs. {NAMES[v2]}", b, c, fmt_p(p), "yes" if p < ALPHA else "no"])
    md_table(L, "Exact McNemar test, lenient outcome", ["Model", "Pair", "b", "c", "p-value", f"p < {ALPHA:.4f}"], rows)
    bucket = lambda j: "0–1 joins" if j <= 1 else "2–3 joins" if j <= 3 else "4 or more joins"
    rows = []
    for label, f in [("Simple", lambda r: r["tier"] == "simple"), ("Medium", lambda r: r["tier"] == "medium"),
                     ("Hard", lambda r: r["tier"] == "hard")] + \
                    [(b, (lambda b: lambda r: bucket(r["gold_joins"]) == b)(b)) for b in ("0–1 joins", "2–3 joins", "4 or more joins")]:
        row = [label]
        for v in VARIANTS:
            sub = [ok(r) for r in lenient if r["variant"] == v and f(r)]
            row.append(pct(sum(sub), len(sub)) if sub else "n/a")
        rows.append(row)
    md_table(L, "Lenient accuracy (%) by tier and joins", ["Group"] + [NAMES[v] for v in VARIANTS], rows)
    gee(lenient, L)


def read_coded(path):
    """Reads the coded error file (CSV, or XLSX if openpyxl is installed) and checks the categories."""
    if path.lower().endswith(".xlsx"):
        import openpyxl
        ws = openpyxl.load_workbook(path, read_only=True).active
        it = ws.iter_rows(values_only=True)
        header = [str(h) for h in next(it)]
        data = [dict(zip(header, row)) for row in it]
    else:
        data = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    col = next(h for h in data[0] if h.startswith("error_category"))
    out, bad = [], Counter()
    for row in data:
        cat = (row.get(col) or "").strip().lower()
        if cat and cat not in CATEGORIES:
            bad[cat] += 1
        out.append({"variant": row["variant"], "cat": cat,
                    "key": (row["model"], row["variant"], row["qid"], str(row["rep"]))})
    if bad:
        sys.exit(f"Unknown categories in {path}: {dict(bad)}. Allowed: {', '.join(CATEGORIES)}")
    return out


if __name__ == "__main__":
    main()
