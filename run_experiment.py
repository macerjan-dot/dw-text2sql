"""Runs the text-to-SQL experiment for one model over all schema variants and questions.

Works with any OpenAI-compatible chat endpoint (OpenAI, Anthropic, Google Gemini, OpenRouter, Ollama, vLLM, ...).
Examples (see UPUTE.md for step-by-step instructions):
    python run_experiment.py --model gpt-6.2-sol
    python run_experiment.py --model claude-sonnet-5-5 --base-url https://api.anthropic.com/v1/ --api-key-env ANTHROPIC_API_KEY --temperature none
    python run_experiment.py --model deepseek/deepseek-v4-flash --base-url https://openrouter.ai/api/v1 --api-key-env OPENROUTER_API_KEY
    python run_experiment.py --model qwen3:32b --base-url http://localhost:11434/v1/ --api-key-env NONE

Database connection: standard PG* environment variables. Output: results/<model>.jsonl (one line per run).
Re-running the same command resumes where it stopped; calls that failed at the API are retried.
"""
import argparse, json, os, re, time, datetime
import psycopg2
from common import VARIANTS, connect, run_query, same_result

SYSTEM = ("You are an expert data analyst who writes PostgreSQL queries. You are given the schema of a "
          "data warehouse and a question. Write one PostgreSQL SELECT statement that answers the question. "
          "Return exactly the columns the question asks for. Return only the SQL, with no explanation.")
USER = "Database schema (PostgreSQL DDL):\n\n{ddl}\n\nQuestion: {question}\n\nSQL:"

def extract_sql(text):
    if not text:
        return ""
    m = re.search(r"```(?:sql|postgresql)?\s*(.*?)```", text, flags=re.S | re.I)
    sql = (m.group(1) if m else text).strip()
    return sql.rstrip(";").strip()

LEARNED = {"drop": set(), "rename": {}}

def create_with_fallback(client, kw):
    """Some models reject `temperature` or want `max_completion_tokens` instead of `max_tokens`:
    retry with the parameter adjusted (kw is changed in place, so the caller can log what was sent).
    Rate limits, timeouts, connection and server errors are retried with a growing pause.
    Any other error is raised."""
    import openai
    transient = (openai.RateLimitError, openai.APIConnectionError, openai.InternalServerError)
    for k in LEARNED["drop"]:                      # adjustments learned on earlier calls of this run
        kw.pop(k, None)
    for old, new in LEARNED["rename"].items():
        if old in kw:
            kw[new] = kw.pop(old)
    pause = 5
    for attempt in range(5):
        try:
            return client.chat.completions.create(**kw)
        except openai.BadRequestError as e:
            msg = str(e)
            if "max_tokens" in msg and "max_tokens" in kw:
                kw["max_completion_tokens"] = kw.pop("max_tokens"); LEARNED["rename"]["max_tokens"] = "max_completion_tokens"
                print("   the model wants max_completion_tokens instead of max_tokens; using it from now on"); continue
            if "temperature" in msg and "temperature" in kw:
                kw.pop("temperature"); LEARNED["drop"].add("temperature")
                print("   the model does not accept temperature; continuing without it"); continue
            raise
        except transient as e:
            if attempt == 4:
                raise
            print(f"   {type(e).__name__}, waiting {pause} s and retrying")
            time.sleep(pause); pause *= 2
    return client.chat.completions.create(**kw)

def parse_extra(items):
    """--extra key=value (repeatable): extra request fields, e.g. reasoning_effort=low. Values are read as JSON when possible."""
    extra = {}
    for item in items or []:
        k, _, v = item.partition("=")
        try:
            extra[k.strip()] = json.loads(v)
        except ValueError:
            extra[k.strip()] = v.strip()
    return extra

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--base-url", default=os.environ.get("OPENAI_BASE_URL"))
    ap.add_argument("--api-key-env", default="OPENAI_API_KEY")
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--variants", default=",".join(VARIANTS))
    ap.add_argument("--temperature", default="0", help="number, or 'none' for models that do not accept it")
    ap.add_argument("--max-tokens", type=int, default=16000,
                    help="output limit; high enough that models which reason before answering are not cut off")
    ap.add_argument("--timeout-ms", type=int, default=30000)
    ap.add_argument("--questions", help="comma-separated question ids, e.g. Q01,Q21,Q41 for a quick test (default: all)")
    ap.add_argument("--extra", action="append", metavar="KEY=VALUE",
                    help="extra request field sent to the API, e.g. --extra reasoning_effort=low (repeatable)")
    ap.add_argument("--mock", choices=["gold", "star"], help="no API call: 'gold' answers with the reference query, "
                    "'star' always answers with the star-schema reference query (pipeline test)")
    a = ap.parse_args()

    questions = json.load(open("questions.json", encoding="utf-8"))
    if a.questions:
        keep = {x.strip() for x in a.questions.split(",")}
        questions = [q for q in questions if q["id"] in keep]
    extra = parse_extra(a.extra)
    api_errors = 0
    failed_in_a_row = 0
    stop = False
    ddl = {v: open(f"schemas/{v}_ddl.sql", encoding="utf-8").read() for v in VARIANTS}
    os.makedirs("results", exist_ok=True)
    out_path = os.path.join("results", re.sub(r"[^\w.-]+", "_", a.model) + ".jsonl")
    done = set()
    if os.path.exists(out_path):
        for line in open(out_path, encoding="utf-8"):
            r = json.loads(line); done.add((r["variant"], r["qid"], r["rep"]))

    client = None
    if not a.mock:
        from openai import OpenAI
        key = "none" if a.api_key_env == "NONE" else os.environ[a.api_key_env]
        client = OpenAI(base_url=a.base_url, api_key=key)

    conn = connect()
    gold = {(v, q["id"]): run_query(conn, v, q["gold"][v]) for v in a.variants.split(",") for q in questions}

    with open(out_path, "a", encoding="utf-8") as out:
        for variant in a.variants.split(","):
            for q in questions:
                for rep in range(1, a.reps + 1):
                    if stop or (variant, q["id"], rep) in done:
                        continue
                    rec = dict(model=a.model, variant=variant, qid=q["id"], tier=q["tier"], rep=rep,
                               gold_joins=q["joins"][variant], ts=datetime.datetime.now().isoformat(timespec="seconds"))
                    t0 = time.time()
                    try:
                        if a.mock:
                            raw = q["gold"][variant if a.mock == "gold" else "star"]
                        else:
                            kw = dict(model=a.model, max_tokens=a.max_tokens, messages=[
                                {"role": "system", "content": SYSTEM},
                                {"role": "user", "content": USER.format(ddl=ddl[variant], question=q["question"])}])
                            if a.temperature != "none":
                                kw["temperature"] = float(a.temperature)
                            if extra:
                                kw["extra_body"] = dict(extra)
                            resp = create_with_fallback(client, kw)
                            rec["params"] = {k: v for k, v in kw.items() if k not in ("messages", "model")}
                            rec["model_reported"] = getattr(resp, "model", None)
                            raw = resp.choices[0].message.content
                            rec["finish_reason"] = resp.choices[0].finish_reason   # "length" = cut off by the output limit
                            if resp.usage:
                                rec["prompt_tokens"] = resp.usage.prompt_tokens
                                rec["completion_tokens"] = resp.usage.completion_tokens
                    except Exception as e:                       # API failure: log and continue, the run can be resumed
                        api_errors += 1; failed_in_a_row += 1
                        print(variant, q["id"], rep, "api_error", str(e)[:200])
                        if failed_in_a_row >= 5:
                            print("\nStopping: 5 calls in a row failed at the API. Check the model name, the key, the base URL "
                                  "and your credit, then run the same command again to continue.")
                            stop = True
                        continue
                    failed_in_a_row = 0
                    rec["latency_s"] = round(time.time() - t0, 2)
                    sql = extract_sql(raw)
                    rec["sql"] = sql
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
                    print(variant, q["id"], rep, rec["status"])

    n = sum(1 for _ in open(out_path, encoding="utf-8"))
    if n == 0:
        os.remove(out_path); print("\nNo runs saved yet.")
    else:
        print(f"\n{out_path}: {n} runs saved.")
    if api_errors:
        print(f"{api_errors} calls failed at the API and were not saved. Run the same command again to retry them.")

if __name__ == "__main__":
    main()
