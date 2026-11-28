"""Summarizes results/*.jsonl into the tables used in the paper (results_tables.md)
and exports failed runs for manual error coding (errors_for_coding.csv)."""
import csv, glob, json, math, sys
from collections import defaultdict, Counter
from common import VARIANTS

SQLSTATE = {"42P01": "unknown table", "42703": "unknown column", "42702": "ambiguous column", "42601": "syntax error",
            "42803": "grouping error", "42883": "unknown function/operator", "42804": "datatype mismatch", "22012": "division by zero"}

runs = [json.loads(l) for f in sorted(glob.glob("results/*.jsonl")) for l in open(f, encoding="utf-8")]
runs = [r for r in runs if r.get("status") != "api_error"]
if not runs:
    sys.exit("no results found in results/")
models = sorted({r["model"] for r in runs})
pct = lambda xs: f"{100 * sum(xs) / len(xs):.1f}" if xs else "–"
ok = lambda r: r["status"] == "correct"
lines = []
def table(title, header, rows):
    lines.append(f"\n### {title}\n")
    lines.append("| " + " | ".join(header) + " |"); lines.append("|" + "---|" * len(header))
    for row in rows: lines.append("| " + " | ".join(str(c) for c in row) + " |")

# Table A: execution accuracy by model and variant
table("Execution accuracy (%) by model and schema variant", ["Model", "n per variant"] + VARIANTS,
      [[m, len([r for r in runs if r["model"] == m and r["variant"] == VARIANTS[0]])] +
       [pct([ok(r) for r in runs if r["model"] == m and r["variant"] == v]) for v in VARIANTS] for m in models] +
      [["All models", len([r for r in runs if r["variant"] == VARIANTS[0]])] + [pct([ok(r) for r in runs if r["variant"] == v]) for v in VARIANTS]])

# Table B: by difficulty tier
table("Execution accuracy (%) by difficulty tier and schema variant (all models)", ["Tier"] + VARIANTS,
      [[t] + [pct([ok(r) for r in runs if r["tier"] == t and r["variant"] == v]) for v in VARIANTS] for t in ["simple", "medium", "hard"]])

# Table C: by number of joins in the reference query
bucket = lambda j: "0-1" if j <= 1 else "2-3" if j <= 3 else "4+"
table("Execution accuracy (%) by number of joins in the reference query", ["Joins", "runs"] + VARIANTS,
      [[b, len([r for r in runs if bucket(r["gold_joins"]) == b])] +
       [pct([ok(r) for r in runs if bucket(r["gold_joins"]) == b and r["variant"] == v]) for v in VARIANTS] for b in ["0-1", "2-3", "4+"]])

# Table D: outcome distribution
def outcome(r):
    if r["status"] == "exec_error":
        return "execution error: " + SQLSTATE.get(r.get("sqlstate"), "other")
    return {"correct": "correct", "wrong_result": "wrong result", "timeout": "timeout", "no_sql": "no SQL returned"}[r["status"]]
outs = sorted({outcome(r) for r in runs}, key=lambda o: (o != "correct", o))
table("Outcome of runs by schema variant (number of runs)", ["Outcome"] + VARIANTS,
      [[o] + [sum(outcome(r) == o for r in runs if r["variant"] == v) for v in VARIANTS] for o in outs])

# Table E: paired comparison (exact McNemar test) on majority-vote outcomes per (model, question)
maj = defaultdict(list)
for r in runs: maj[(r["model"], r["qid"], r["variant"])].append(ok(r))
maj = {k: sum(v) * 2 > len(v) for k, v in maj.items()}
def mcnemar(v1, v2):
    b = sum(maj[(m, q, v1)] and not maj[(m, q, v2)] for (m, q, v) in maj if v == v1 and (m, q, v2) in maj)
    c = sum(maj[(m, q, v2)] and not maj[(m, q, v1)] for (m, q, v) in maj if v == v1 and (m, q, v2) in maj)
    n = b + c
    p = 1.0 if n == 0 else min(1.0, 2 * sum(math.comb(n, k) for k in range(0, min(b, c) + 1)) / 2 ** n)
    return b, c, p
pairs = [("star", "snowflake"), ("star", "datavault"), ("snowflake", "datavault")]
table("Paired comparison of schema variants (exact McNemar test on majority outcome per model and question)",
      ["Pair", "only first correct", "only second correct", "p-value"],
      [[f"{a} vs {b}"] + [mcnemar(a, b)[0], mcnemar(a, b)[1], f"{mcnemar(a, b)[2]:.4f}"] for a, b in pairs])

# Table F: stability across repetitions
grp = defaultdict(list)
for r in runs: grp[(r["model"], r["variant"], r["qid"])].append(ok(r))
table("Share of (model, question) pairs with identical outcome in all repetitions (%)", ["Variant", "stable"],
      [[v, pct([len(set(x)) == 1 for k, x in grp.items() if k[1] == v])] for v in VARIANTS])

# per-question accuracy
table("Execution accuracy (%) per question (all models)", ["Question", "Tier"] + VARIANTS,
      [[q, next(r["tier"] for r in runs if r["qid"] == q)] + [pct([ok(r) for r in runs if r["qid"] == q and r["variant"] == v]) for v in VARIANTS]
       for q in sorted({r["qid"] for r in runs})])

# run details for the method section: model as reported by the API, request settings, dates, tokens
details = []
for m in models:
    rs = [r for r in runs if r["model"] == m]
    reported = sorted({str(r.get("model_reported")) for r in rs if r.get("model_reported")}) or ["–"]
    params = sorted({json.dumps(r.get("params"), sort_keys=True) for r in rs if r.get("params")}) or ["–"]
    dates = sorted(r["ts"][:10] for r in rs)
    tok_in = sum(r.get("prompt_tokens") or 0 for r in rs); tok_out = sum(r.get("completion_tokens") or 0 for r in rs)
    details.append([m, ", ".join(reported), "; ".join(params), f"{dates[0]} – {dates[-1]}", len(rs), f"{tok_in:,}", f"{tok_out:,}"])
table("Run details per model (for Sect. 3.4)", ["Model", "reported by API", "request settings", "run dates", "runs",
      "input tokens", "output tokens"], details)

open("results_tables.md", "w", encoding="utf-8").write(f"# Results ({len(runs)} runs, models: {', '.join(models)})\n" + "\n".join(lines) + "\n")
QUESTIONS = {q["id"]: q for q in json.load(open("questions.json", encoding="utf-8"))}
with open("errors_for_coding.csv", "w", newline="", encoding="utf-8-sig") as f:   # BOM so that Excel reads UTF-8
    w = csv.writer(f)
    w.writerow(["model", "variant", "qid", "tier", "rep", "status", "sqlstate", "error", "question", "sql", "gold_sql",
                "error_category (fill in)"])
    for r in runs:
        if not ok(r):
            q = QUESTIONS.get(r["qid"], {})
            w.writerow([r["model"], r["variant"], r["qid"], r["tier"], r["rep"], r["status"], r.get("sqlstate", ""), r.get("error", ""),
                        q.get("question", ""), r.get("sql", ""), q.get("gold", {}).get(r["variant"], ""), ""])
print(f"{len(runs)} runs -> results_tables.md, errors_for_coding.csv")
