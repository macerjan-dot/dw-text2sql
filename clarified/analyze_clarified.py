"""Compares the four 'products sold' questions (Q04, Q30, Q39, Q42) in the main run (results/) with the
follow-up run that adds the definition of returns (clarified/results_clarified/). Writes clarified/results_clarified.md.

    python clarified/analyze_clarified.py            # real results
    python clarified/analyze_clarified.py --mock     # uses the *.mock.jsonl files of the pipeline test"""
import argparse, glob, json, os, re, sys
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT); os.chdir(ROOT)
from common import VARIANTS, connect, run_query, same_result
from stats import exact_mcnemar, fmt_p, NAMES, PAIRS
QIDS = ["Q04", "Q30", "Q39", "Q42"]

def load(pattern):
    return [json.loads(l) for f in sorted(glob.glob(pattern)) for l in open(f, encoding="utf-8")]

def majority(runs):
    m = defaultdict(list)
    for r in runs: m[(r["model"], r["qid"], r["variant"])].append(r["status"] == "correct")
    return {k: sum(v) * 2 > len(v) for k, v in m.items()}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--mock", action="store_true"); a = ap.parse_args()
    new = load(os.path.join(HERE, "results_clarified", "*.mock.jsonl" if a.mock else "*[!k].jsonl"))
    new = [r for r in new if r.get("status") != "api_error"]
    if not new: sys.exit("no follow-up results found")
    models = sorted({r["model"] for r in new})
    old = [r for r in load("results/*.jsonl") if r["qid"] in QIDS and r["model"] in models]
    qs = {q["id"]: q for q in json.load(open("questions.json", encoding="utf-8"))}
    conn = connect()
    def returns_excluded(r):
        if r["status"] != "wrong_result": return False
        sql2 = re.sub(r"(\w+\.)?quantity\s*>=?\s*0\b", "TRUE", r["sql"], flags=re.I)
        if sql2 == r["sql"]: return False
        try: return same_result(run_query(conn, r["variant"], sql2), run_query(conn, r["variant"], qs[r["qid"]]["gold"][r["variant"]]))
        except Exception: conn.rollback(); return False
    L = ["# Follow-up run: four 'products sold' questions with the definition of returns (post hoc)\n",
         f"Models: {len(models)}; runs in the follow-up: {len(new)}; matching runs in the main run: {len(old)}.\n"]
    L.append("| Variant | Main run: correct | Main run: returns excluded | With definition: correct | With definition: returns excluded |")
    L.append("|:---|---:|---:|---:|---:|")
    for v in VARIANTS + [None]:
        o = [r for r in old if v is None or r["variant"] == v]; n = [r for r in new if v is None or r["variant"] == v]
        f = lambda rs: f"{sum(r['status']=='correct' for r in rs)} of {len(rs)} ({100*sum(r['status']=='correct' for r in rs)/len(rs):.1f}%)"
        L.append(f"| {NAMES[v] if v else 'All'} | {f(o)} | {sum(map(returns_excluded, o))} | {f(n)} | {sum(map(returns_excluded, n))} |")
    L.append("\n| Model | Variant | Main run correct | With definition correct |\n|:---|:---|---:|---:|")
    for m in models:
        for v in VARIANTS:
            o = [r for r in old if r["model"] == m and r["variant"] == v]; n = [r for r in new if r["model"] == m and r["variant"] == v]
            L.append(f"| {m} | {NAMES[v]} | {sum(r['status']=='correct' for r in o)}/{len(o)} | {sum(r['status']=='correct' for r in n)}/{len(n)} |")
    L.append("\n### Exact McNemar test between variants on these four questions (majority of three runs; pairs = models x questions)\n")
    L.append("| Run | Pair | b | c | p |\n|:---|:---|---:|---:|---:|")
    for label, rs in (("Main run", old), ("With definition", new)):
        mj = majority(rs)
        for v1, v2 in PAIRS:
            b = sum(1 for (m, q, v), x in mj.items() if v == v1 and (m, q, v2) in mj and x and not mj[(m, q, v2)])
            c = sum(1 for (m, q, v), x in mj.items() if v == v1 and (m, q, v2) in mj and not x and mj[(m, q, v2)])
            L.append(f"| {label} | {NAMES[v1]} vs. {NAMES[v2]} | {b} | {c} | {fmt_p(exact_mcnemar(b, c))} |")
    other = [r for r in new if r["status"] != "correct" and not returns_excluded(r)]
    L.append(f"\nFailures with the definition that are not 'returns excluded': {len(other)}")
    for r in other: L.append(f"- {r['model']} {r['variant']} {r['qid']} rep {r['rep']}: {r['status']} {r.get('sqlstate','')} `{r['sql'][:160]}`")
    if os.path.exists(os.path.join(HERE, "spend_log.json")) and not a.mock:
        log = json.load(open(os.path.join(HERE, "spend_log.json")))
        real = sum(s.get("real_cost", 0) for s in log["runs"] if not s.get("mock"))
        L.append(f"\nReal OpenRouter spend of the follow-up: {real:.4f} USD")
    out = os.path.join(HERE, "results_clarified" + ("_mock" if a.mock else "") + ".md")
    open(out, "w", encoding="utf-8").write("\n".join(L) + "\n"); print("\n".join(L)); print("\nwritten", out)

if __name__ == "__main__":
    main()
