"""Checks that the reference queries of the three variants return identical results,
prints join statistics, and writes questions.json."""
import json, statistics
from common import VARIANTS, connect, run_query, same_result, count_joins, tables_used
from questions import Q

conn = connect()
bad = 0
for q in Q:
    res = {v: run_query(conn, v, q["gold"][v]) for v in VARIANTS}
    ok = same_result(res["star"], res["snowflake"]) and same_result(res["star"], res["datavault"])
    q["joins"] = {v: count_joins(q["gold"][v]) for v in VARIANTS}
    q["tables"] = {v: len(tables_used(q["gold"][v])) for v in VARIANTS}
    q["result_rows"] = len(res["star"])
    flag = "ok " if ok and res["star"] else "FAIL"
    bad += flag == "FAIL"
    print(f'{q["id"]} {q["tier"]:6} {flag} rows={len(res["star"]):3} joins={q["joins"]}')
    if flag == "FAIL":
        for v in VARIANTS:
            print("   ", v, res[v][:3])
print()
for tier in ["simple", "medium", "hard", "all"]:
    qs = [q for q in Q if tier == "all" or q["tier"] == tier]
    print(f"{tier:6} n={len(qs):2} mean joins:", {v: round(statistics.mean(q["joins"][v] for q in qs), 2) for v in VARIANTS},
          "| mean tables:", {v: round(statistics.mean(q["tables"][v] for q in qs), 2) for v in VARIANTS})
json.dump(Q, open("questions.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\nquestions.json written;", "ALL CONSISTENT" if not bad else f"{bad} INCONSISTENT")
