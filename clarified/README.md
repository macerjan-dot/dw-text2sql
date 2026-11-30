# Follow-up run: definition of returns (post hoc)

The four questions that count products sold (Q04, Q30, Q39, Q42) were asked again with one added sentence:
"Count every receipt line as sold, including return lines with a negative quantity."
Same system prompt, DDL, models and settings as the main run (`models_used.json`, reconstructed from the request
parameters recorded in `results/`); 7 models x 3 variants x 4 questions x 3 runs = 252 runs on 28 Nov 2026 via OpenRouter.

- `run_clarified.py`: runner with spending safeguards (refuses to start below 3.00 USD remaining, hard stop at 2.50 USD,
  real-spend checks every 20 calls). Real spend of the run: see `spend_log.json`.
- `rescore_clarified.py`: the local PostgreSQL server stopped during the run (from 08:15), so 142 runs were first
  recorded as `exec_error` "connection already closed". The generated SQL had been saved for every run, so all 252
  queries were executed again against the ground truth without calling any model; the status at run time is kept in
  `status_at_run`.
- `analyze_clarified.py` -> `results_clarified.md`: comparison with the same 252 runs of the main run.
- `run_log.txt`: console output of the run.

Reproduce the analysis: `python clarified/rescore_clarified.py && python clarified/analyze_clarified.py`
