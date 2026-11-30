"""Post-hoc robustness checks and token counts by variant (Sects. 3.5, 4.1 and 4.3 of the paper).
Leave-one-model-out and leave-one-question-out McNemar tests, discordant pairs by question, tokens and latency.
Reads results/*.jsonl and errors_precoded.csv.  Usage: python extra_analyses.py > extra_analyses_out.txt"""
import statistics as st
from collections import Counter, defaultdict
from stats import load_runs, majority, mcnemar_counts, exact_mcnemar, fmt_p, PAIRS, NAMES, read_coded, ALT_READINGS, ok
from common import VARIANTS

runs = load_runs()
models = sorted({r["model"] for r in runs})
coded = read_coded("errors_precoded.csv")
alt = {x["key"] for x in coded if x["cat"] in ALT_READINGS}
lenient = [dict(r, status="correct") if (r["model"], r["variant"], r["qid"], str(r["rep"])) in alt else r for r in runs]

for label, R in (("STRICT", runs), ("LENIENT", lenient)):
    maj = majority(R)
    print(f"\n== {label}: discordant pairs by question ==")
    for v1, v2 in PAIRS:
        bq, cq = Counter(), Counter()
        for (m, q, v), val in maj.items():
            if v != v1: continue
            o = maj[(m, q, v2)]
            if val and not o: bq[q] += 1
            if o and not val: cq[q] += 1
        print(f"{NAMES[v1]} vs {NAMES[v2]}: b={sum(bq.values())} from {len(bq)} questions {dict(sorted(bq.items()))}; c={sum(cq.values())} from {len(cq)} q {dict(sorted(cq.items()))}")
    print(f"== {label}: leave-one-model-out pooled McNemar ==")
    for v1, v2 in PAIRS:
        out = []
        for drop in models:
            sub = {k: x for k, x in maj.items() if k[0] != drop}
            b, c = mcnemar_counts(sub, v1, v2)
            out.append((drop.split('/')[1], b, c, exact_mcnemar(b, c)))
        worst = max(out, key=lambda t: t[3])
        sig = sum(t[3] < 0.05/3 for t in out)
        print(f"{NAMES[v1]} vs {NAMES[v2]}: significant in {sig}/7 drops; worst drop {worst[0]} b={worst[1]} c={worst[2]} p={fmt_p(worst[3])}")
        for t in out: print("   ", t[0], t[1], t[2], fmt_p(t[3]))
    print(f"== {label}: leave-one-question-out pooled McNemar ==")
    qs = sorted({k[1] for k in maj})
    for v1, v2 in PAIRS:
        res = []
        for dq in qs:
            sub = {k: x for k, x in maj.items() if k[1] != dq}
            b, c = mcnemar_counts(sub, v1, v2); res.append((dq, b, c, exact_mcnemar(b, c)))
        worst = max(res, key=lambda t: t[3])
        print(f"{NAMES[v1]} vs {NAMES[v2]}: significant in {sum(t[3]<0.05/3 for t in res)}/60; worst drop {worst}")

print("\n== tokens and latency by variant ==")
for v in VARIANTS:
    sub = [r for r in runs if r["variant"] == v]
    pt = [r["prompt_tokens"] for r in sub if r.get("prompt_tokens")]
    ct = [r["completion_tokens"] for r in sub if r.get("completion_tokens") is not None]
    lt = [r["latency_s"] for r in sub if r.get("latency_s") is not None]
    print(f"{v}: n={len(sub)} prompt mean {st.mean(pt):.0f} median {st.median(pt):.0f}; completion mean {st.mean(ct):.0f} median {st.median(ct):.0f}; latency median {st.median(lt):.2f} mean {st.mean(lt):.2f}")
print("per model mean completion tokens star/snow/dv and prompt tokens")
for m in models:
    row = []
    for v in VARIANTS:
        sub = [r for r in runs if r["variant"] == v and r["model"] == m]
        row.append((round(st.mean(r["prompt_tokens"] for r in sub)), round(st.mean(r["completion_tokens"] for r in sub)), round(st.median(r["latency_s"] for r in sub),2)))
    print(m, row)
# ratio completion dv/star per model
print("completion ratio DV/star, SF/star per model:")
for m in models:
    mean = lambda v: st.mean(r["completion_tokens"] for r in runs if r["variant"] == v and r["model"] == m)
    print(m, f"{mean('datavault')/mean('star'):.2f}", f"{mean('snowflake')/mean('star'):.2f}")

print("\n== summary for the paper ==")
missing = sum(1 for r in runs if r.get("prompt_tokens") is None or r.get("completion_tokens") is None)
print("runs without token counts:", missing, "of", len(runs))
mean = lambda m, v, k: st.mean(r[k] for r in runs if r["variant"] == v and r["model"] == m)
med = lambda m, v: st.median(r["latency_s"] for r in runs if r["variant"] == v and r["model"] == m)
for k in ("prompt_tokens", "completion_tokens"):
    for v in ("snowflake", "datavault"):
        rs = [mean(m, v, k) / mean(m, "star", k) for m in models]
        print(f"{k} {v}/star per-model ratio: min {min(rs):.2f} max {max(rs):.2f}; pooled ratio {st.mean(r[k] for r in runs if r['variant']==v)/st.mean(r[k] for r in runs if r['variant']=='star'):.2f}")
print("models with median latency DV > star:", sum(med(m, "datavault") > med(m, "star") for m in models), "of", len(models))
print("models with mean output tokens DV > SF > star:", sum(mean(m,'datavault','completion_tokens') > mean(m,'snowflake','completion_tokens') > mean(m,'star','completion_tokens') for m in models))
tot = {v: (sum(r["prompt_tokens"] for r in runs if r["variant"]==v), sum(r["completion_tokens"] for r in runs if r["variant"]==v)) for v in VARIANTS}
print("total tokens per variant (in, out):", tot)
# star-dv strict discordant pairs from the four 'sold' questions
maj = majority(runs)
sold = {"Q04", "Q30", "Q39", "Q42"}
b_sold = sum(1 for (m, q, v), x in maj.items() if v == "star" and x and not maj[(m, q, "datavault")] and q in sold)
print("strict star-DV discordant pairs from Q04/Q30/Q39/Q42:", b_sold)
b_ds = sum(1 for (m, q, v), x in maj.items() if v == "star" and x and not maj[(m, q, "snowflake")] and "deepseek" in m)
print("strict star-SF discordant pairs from DeepSeek:", b_ds)
