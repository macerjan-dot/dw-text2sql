"""Recomputes every result number quoted in the paper from results/ and errors_precoded.csv."""
import json, glob, csv, collections, re, sys
sys.argv=[sys.argv[0]]
from stats import load_runs, majority, mcnemar_counts, exact_mcnemar, ok
runs = load_runs(); V=["star","snowflake","datavault"]
acc=lambda sub: round(100*sum(ok(r) for r in sub)/len(sub),1)
print("all", [acc([r for r in runs if r["variant"]==v]) for v in V], len(runs))
for m in sorted({r["model"] for r in runs}): print(m,[acc([r for r in runs if r["variant"]==v and r["model"]==m]) for v in V], [sum(not ok(r) for r in runs if r["variant"]==v and r["model"]==m) for v in V])
maj=majority(runs); print("pairs", len({(m,q) for m,q,v in maj}))
for a,b in [("star","snowflake"),("star","datavault"),("snowflake","datavault")]:
    x=mcnemar_counts(maj,a,b); print(a,b,x,round(exact_mcnemar(*x),4))
for q in ["Q04","Q36"]: print(q, acc([r for r in runs if r["qid"]==q and r["variant"]=="datavault"]), {r["gold_joins"] for r in runs if r["qid"]==q and r["variant"]=="datavault"})
dv01=[r for r in runs if r["variant"]=="datavault" and r["gold_joins"]<=1]
print("dv01 fails", sum(not ok(r) for r in dv01), "of which Q04/Q36", sum(not ok(r) for r in dv01 if r["qid"] in("Q04","Q36")), "questions", len({r['qid'] for r in dv01}))
print("trunc", sum(r.get("finish_reason")=="length" for r in runs), "failed", sum(not ok(r) for r in runs))
rows=list(csv.DictReader(open("errors_precoded.csv",encoding="utf-8-sig"))); col=[h for h in rows[0] if h.startswith("error_category")][0]
c=collections.Counter(r[col] for r in rows); print(c, len(rows))
print("sol alt", sum(1 for r in rows if "6.2-sol" in r["model"] and r[col] in("zero_fill","returns_excluded")), "sol fails", sum(1 for r in rows if "6.2-sol" in r["model"]))
print("deepseek sf year", sum(1 for r in rows if "deepseek" in r["model"] and r["variant"]=="snowflake" and "year_no" in r["error"]))
print("sonnet invalid", sum(1 for r in rows if "sonnet" in r["model"] and r[col]=="invalid_sql"), sum(1 for r in rows if r[col]=="invalid_sql"))
