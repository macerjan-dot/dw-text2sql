"""Follow-up run (post hoc): the four questions that count products sold (Q04, Q30, Q39, Q42), asked again with one
sentence that defines whether return lines count as sold. Everything else is identical to the main run
(same system prompt, DDL, models, settings, scoring). The main run and its results/ are not touched.

    cd repozitorij_anonimno
    python clarified/run_clarified.py --check            # balance and cost estimate only, no model calls
    python clarified/run_clarified.py --mock gold        # pipeline test without the API
    python clarified/run_clarified.py                    # real run (252 calls), resumable

Spending safeguards (OpenRouter):
  * before the first call the script reads the key's remaining limit from https://openrouter.ai/api/v1/key
    and refuses to start if it is below --min-remaining (default 3.00 USD);
  * it keeps a running cost (usage.cost reported by OpenRouter, or tokens x prices from
    openrouter_models_snapshot.json if no cost is reported) and stops before the next call once it reaches
    --budget-usd (default 2.50 USD);
  * every 20 calls and at the end it re-reads the real spend of the key and stops if the real spend since the
    start has reached the budget.
Output: clarified/results_clarified/<model>.jsonl and clarified/spend_log.json."""
import argparse, json, os, re, sys, time, datetime, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import psycopg2
from common import VARIANTS, connect, run_query, same_result
from run_experiment import SYSTEM, USER, extract_sql, create_with_fallback, parse_extra

QIDS = ["Q04", "Q30", "Q39", "Q42"]
DEFINITION = " Count every receipt line as sold, including return lines with a negative quantity."
OUT_DIR = os.path.join(HERE, "results_clarified")
LOG = os.path.join(HERE, "spend_log.json")

def clarified_questions():
    qs = [q for q in json.load(open("questions.json", encoding="utf-8")) if q["id"] in QIDS]
    for q in qs:
        q["question_original"] = q["question"]
        q["question"] = q["question"] + DEFINITION
    return qs

def key_status(api_key):
    req = urllib.request.Request("https://openrouter.ai/api/v1/key", headers={"Authorization": f"Bearer {api_key}"})
    d = json.load(urllib.request.urlopen(req, timeout=30))["data"]
    return float(d.get("usage") or 0.0), (None if d.get("limit_remaining") is None else float(d["limit_remaining"]))

def prices():
    snap = json.load(open("openrouter_models_snapshot.json", encoding="utf-8"))["data"]
    return {m["id"]: (float(m["pricing"]["prompt"]), float(m["pricing"]["completion"])) for m in snap}

def estimate(models, P):
    """Cost of the same four questions in the main run, at snapshot prices (a conservative estimate)."""
    total = 0.0
    for m in models:
        path = os.path.join("results", re.sub(r"[^\w.-]+", "_", m["model"]) + ".jsonl")
        if not os.path.exists(path) or m["model"] not in P:
            return None
        pp, pc = P[m["model"]]
        for line in open(path, encoding="utf-8"):
            r = json.loads(line)
            if r["qid"] in QIDS:
                total += r.get("prompt_tokens", 0) * pp + r.get("completion_tokens", 0) * pc
    return total

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="models.json")
    ap.add_argument("--budget-usd", type=float, default=2.50)
    ap.add_argument("--min-remaining", type=float, default=3.00)
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--timeout-ms", type=int, default=30000)
    ap.add_argument("--mock", choices=["gold"], help="no API call: answer with the ground-truth query")
    ap.add_argument("--check", action="store_true", help="only print balance and cost estimate")
    a = ap.parse_args()

    models = json.load(open(a.config, encoding="utf-8"))["models"]
    qs = clarified_questions()
    P = prices()
    n_calls = len(models) * len(VARIANTS) * len(qs) * a.reps
    est = estimate(models, P)
    print(f"{len(models)} models x {len(VARIANTS)} schemas x {len(qs)} questions x {a.reps} runs = {n_calls} calls")
    print("estimated cost:", f"{est:.2f} USD" if est is not None else "unknown", f"| hard stop at {a.budget_usd:.2f} USD")

    keys = {}
    if not a.mock:
        for m in models:
            env = m.get("api_key_env", "OPENROUTER_API_KEY")
            if env not in os.environ:
                sys.exit(f"Environment variable {env} is not set (source postavke.sh first).")
            keys[env] = os.environ[env]
        or_key = next((k for m, k in ((m, keys[m.get('api_key_env', 'OPENROUTER_API_KEY')]) for m in models)
                       if "openrouter" in (m.get("base_url") or "")), None)
        if or_key is None:
            sys.exit("This script is meant for the OpenRouter models of the main run.")
        usage0, remaining = key_status(or_key)
        print(f"OpenRouter key: used {usage0:.4f} USD, remaining {remaining if remaining is not None else 'no limit'}")
        if remaining is not None and remaining < a.min_remaining:
            sys.exit(f"Remaining limit {remaining:.2f} USD is below --min-remaining {a.min_remaining:.2f}. Not starting.")
        if est is not None and est > a.budget_usd:
            sys.exit("The estimate is above the budget. Not starting.")
    if a.check:
        return

    log = json.load(open(LOG)) if os.path.exists(LOG) else {"runs": []}
    session = {"started": datetime.datetime.now().isoformat(timespec="seconds"), "mock": bool(a.mock),
               "usage_before": None if a.mock else usage0, "est_cost": 0.0}
    log["runs"].append(session)
    spent_before = sum(s.get("est_cost", 0.0) for s in log["runs"][:-1] if not s.get("mock"))
    os.makedirs(OUT_DIR, exist_ok=True)
    conn = connect()
    gold = {(v, q["id"]): run_query(conn, v, q["gold"][v]) for v in VARIANTS for q in qs}
    ddl = {v: open(f"schemas/{v}_ddl.sql", encoding="utf-8").read() for v in VARIANTS}
    calls = 0; stop = None

    def save_log():
        json.dump(log, open(LOG, "w"), indent=1)

    for m in models:
        if stop: break
        out_path = os.path.join(OUT_DIR, re.sub(r"[^\w.-]+", "_", m["model"]) + (".mock" if a.mock else "") + ".jsonl")
        done = set()
        if os.path.exists(out_path):
            for line in open(out_path, encoding="utf-8"):
                r = json.loads(line); done.add((r["variant"], r["qid"], r["rep"]))
        client = None
        if not a.mock:
            from openai import OpenAI
            client = OpenAI(base_url=m.get("base_url"), api_key=keys[m.get("api_key_env", "OPENROUTER_API_KEY")])
        temp = str(m.get("temperature", "0"))
        extra = parse_extra([f"{k}={json.dumps(v) if not isinstance(v, str) else v}" for k, v in (m.get("extra") or {}).items()])
        print(f"\n=== {m['model']}")
        with open(out_path, "a", encoding="utf-8") as out:
            for variant in VARIANTS:
                for q in qs:
                    for rep in range(1, a.reps + 1):
                        if stop or (variant, q["id"], rep) in done:
                            continue
                        if not a.mock and spent_before + session["est_cost"] >= a.budget_usd:
                            stop = f"budget of {a.budget_usd:.2f} USD reached (running cost)"; break
                        rec = dict(model=m["model"], variant=variant, qid=q["id"], tier=q["tier"], rep=rep,
                                   gold_joins=q["joins"][variant], clarified=True,
                                   ts=datetime.datetime.now().isoformat(timespec="seconds"))
                        t0 = time.time()
                        if a.mock:
                            raw = q["gold"][variant]
                        else:
                            kw = dict(model=m["model"], max_tokens=int(m.get("max_tokens", 16000)), messages=[
                                {"role": "system", "content": SYSTEM},
                                {"role": "user", "content": USER.format(ddl=ddl[variant], question=q["question"])}])
                            if temp != "none":
                                kw["temperature"] = float(temp)
                            body = dict(extra); body["usage"] = {"include": True}
                            kw["extra_body"] = body
                            try:
                                resp = create_with_fallback(client, kw)
                            except Exception as e:
                                print(variant, q["id"], rep, "api_error", str(e)[:200]); continue
                            rec["params"] = {k: v for k, v in kw.items() if k not in ("messages", "model", "extra_body")}
                            rec["model_reported"] = getattr(resp, "model", None)
                            raw = resp.choices[0].message.content
                            rec["finish_reason"] = resp.choices[0].finish_reason
                            u = resp.usage
                            if u:
                                rec["prompt_tokens"], rec["completion_tokens"] = u.prompt_tokens, u.completion_tokens
                                cost = getattr(u, "cost", None)
                                if cost is None:
                                    pp, pc = P.get(m["model"], (2e-6, 1e-5))
                                    cost = u.prompt_tokens * pp + u.completion_tokens * pc
                                rec["cost_usd"] = float(cost)
                                session["est_cost"] += float(cost)
                            calls += 1
                        rec["latency_s"] = round(time.time() - t0, 2)
                        sql = extract_sql(raw); rec["sql"] = sql
                        if not sql or not re.match(r"^\s*(SELECT|WITH)\b", sql, flags=re.I):
                            rec.update(status="no_sql", error=(raw or "")[:300])
                        else:
                            try:
                                rows = run_query(conn, variant, sql, a.timeout_ms)
                                rec["status"] = "correct" if same_result(rows, gold[(variant, q["id"])]) else "wrong_result"
                                rec["rows"] = len(rows)
                            except psycopg2.errors.QueryCanceled:
                                rec.update(status="timeout")
                            except psycopg2.Error as e:
                                rec.update(status="exec_error", sqlstate=e.pgcode, error=(e.pgerror or str(e)).strip()[:300])
                        out.write(json.dumps(rec, ensure_ascii=False) + "\n"); out.flush()
                        save_log()
                        print(variant, q["id"], rep, rec["status"], f"(running cost {spent_before + session['est_cost']:.3f} USD)" if not a.mock else "")
                        if not a.mock and calls % 20 == 0:
                            used, _ = key_status(or_key)
                            if used - usage0 + spent_before >= a.budget_usd:
                                stop = f"budget of {a.budget_usd:.2f} USD reached (real spend)"
    if not a.mock:
        used, remaining = key_status(or_key)
        session["usage_after"] = used; session["real_cost"] = used - usage0; session["remaining_after"] = remaining
        print(f"\nReal spend of this session: {used - usage0:.4f} USD (running estimate {session['est_cost']:.4f}); remaining {remaining}")
    session["finished"] = datetime.datetime.now().isoformat(timespec="seconds"); session["calls"] = calls
    save_log()
    if stop:
        print("STOPPED:", stop)

if __name__ == "__main__":
    main()
