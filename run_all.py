"""Runs run_experiment.py for every model listed in models.json, one after another, with the same settings
for the short test run and the full run.

    python run_all.py --test      # 3 questions x 3 schemas x 1 run = 9 calls per model (counts towards the full run)
    python run_all.py             # full run: 60 questions x 3 schemas x 3 runs = 540 calls per model
    python run_all.py --only anthropic,open

A run that stopped can be resumed with the same command. models.json is never sent anywhere."""
import argparse, json, subprocess, sys

def command(m, test):
    cmd = [sys.executable, "run_experiment.py", "--model", m["model"]]
    if m.get("base_url"):
        cmd += ["--base-url", m["base_url"]]
    if m.get("api_key_env"):
        cmd += ["--api-key-env", m["api_key_env"]]
    for key, flag in (("temperature", "--temperature"), ("max_tokens", "--max-tokens")):
        if key in m:
            cmd += [flag, str(m[key])]
    for k, v in (m.get("extra") or {}).items():
        cmd += ["--extra", f"{k}={json.dumps(v) if not isinstance(v, str) else v}"]
    if test:
        cmd += ["--questions", "Q01,Q25,Q50", "--reps", "1"]
    return cmd

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="models.json")
    ap.add_argument("--test", action="store_true", help="short test run (9 calls per model)")
    ap.add_argument("--only", help="comma-separated model names from the config")
    ap.add_argument("--dry-run", action="store_true", help="print the commands without running them")
    a = ap.parse_args()
    models = json.load(open(a.config, encoding="utf-8"))["models"]
    if a.only:
        keep = {x.strip() for x in a.only.split(",")}
        models = [m for m in models if m["name"] in keep]
    for m in models:
        if "<" in m["model"]:
            sys.exit(f"models.json: replace the placeholder model name for '{m['name']}' with a real one.")
    failed = []
    for m in models:
        cmd = command(m, a.test)
        print("\n=== " + m["name"] + ": " + " ".join(cmd[1:]))
        if a.dry_run:
            continue
        if subprocess.call(cmd) != 0:
            failed.append(m["name"])
    if failed:
        sys.exit("Stopped with an error for: " + ", ".join(failed) + ". Fix it and run the same command again.")

if __name__ == "__main__":
    main()
