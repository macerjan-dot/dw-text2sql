# Star, snowflake or Data Vault: replication package

Replication package for the paper "Star, Snowflake, or Data Vault? The Impact of Data Warehouse Modeling Approach on LLM Text-to-SQL Accuracy" (anonymized for review). Detailed step-by-step instructions are in Croatian in `UPUTE.md` / `UPUTE.html` and `README_HR.md`.

## Contents

| Path | What it is |
|---|---|
| `data/`, `DATA_README.md`, `load_postgres.sql` | Cleaned and anonymized point-of-sale data of two stores (CSV) and the script that loads them into PostgreSQL |
| `schemas/`, `build_warehouses.sql` | Staging layer and DDL/load scripts of the star schema, snowflake schema and Data Vault 2.0 |
| `questions.py`, `questions.json` | The 60 questions with ground-truth queries for each variant |
| `validate_gold.py` | Checks that the ground-truth queries return identical results on all three variants |
| `run_experiment.py`, `run_all.py`, `models.example.json`, `check_setup.py` | Runs the models (any OpenAI-compatible API) |
| `results/`, `logs/` | Raw outputs of the 3,780 runs reported in the paper (27 Nov 2026) |
| `analyze.py` -> `results_tables.md` | Accuracy tables and run details (model identifiers, settings, tokens) |
| `stats.py` -> `results_stats.md`, `paper_tables.md` | McNemar tests, GEE, cluster-bootstrap CIs, sensitivity analysis |
| `precode_errors.py` -> `errors_precoded.csv` | Rule-based pre-classification of failed runs plus manual review (column `rule`) |
| `extra_analyses.py` -> `extra_analyses_out.txt` | Post-hoc robustness checks (leave one model or question out, discordant pairs by question) and token counts by variant |
| `clarified/` | Post-hoc follow-up: the four 'products sold' questions with an explicit definition of returns (runs, re-scoring, analysis and real spend; see `clarified/README.md`) |
| `second_coder/` | Blind sample of 59 failed runs for a second coder; agreement with `agreement.py` |
| `verify_alt.py`, `verify_paper_numbers.py` | Re-execution checks of the alternative readings and of the numbers in the paper |
| `figures/` | Diagrams of all three variants |
| `openrouter_models_snapshot.json` | Model metadata on the run date |
| `tests/` | Unit tests (`python -m pytest tests`) |

## Quick start

Database settings are read from PGHOST, PGPORT, PGDATABASE, PGUSER and PGPASSWORD.

```
python -m pip install -r requirements.txt
createdb -E UTF8 -T template0 worldcist
psql -d worldcist -f load_postgres.sql
psql -d worldcist -f build_warehouses.sql
python validate_gold.py
python analyze.py && python stats.py --coded errors_precoded.csv
```

Running the models again needs an API key in an environment variable (see `models.example.json`); never commit keys.

## Data

The data were provided for research use by their owner, who approved their use in this study. They may be used to reproduce and check the results of the paper; please ask before redistributing them. Names of cashiers and suppliers are pseudonyms and all dates are shifted by a constant offset that preserves the day of the week.
