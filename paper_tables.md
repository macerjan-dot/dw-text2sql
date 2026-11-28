# Tables for the paper (copy into Sect. 4)

Percentages have one decimal. Check every number against results_tables.md before copying.

### Table 3. Execution accuracy (%) by model and schema variant (60 questions x 3 runs = 180 runs per cell)

| Model | Star | Snowflake | Data Vault |
|:---|---:|---:|---:|
| anthropic/claude-haiku-5.5 | 98.9 | 98.3 | 97.8 |
| anthropic/claude-sonnet-5.5 | 99.4 | 97.2 | 93.3 |
| deepseek/deepseek-v4.1-flash | 97.8 | 87.8 | 93.9 |
| google/gemini-3.8-flash | 98.3 | 98.9 | 97.8 |
| google/gemini-4-hydrogen | 97.8 | 97.8 | 93.9 |
| openai/gpt-6-luna | 95.6 | 91.1 | 88.3 |
| openai/gpt-6.2-sol | 86.7 | 86.7 | 87.2 |
| All models | 96.3 | 94.0 | 93.2 |

### Table 4. Paired comparison of the variants (exact McNemar test on the majority outcome per model and question; n = 420 pairs)

| Pair | b | c | p-value |
|:---|---:|---:|---:|
| Star vs. snowflake | 10 | 0 | 0.0020 |
| Star vs. Data Vault | 15 | 0 | < 0.0001 |
| Snowflake vs. Data Vault | 12 | 7 | 0.3593 |

### Table 5. Execution accuracy (%) by tier and by number of joins in the ground-truth query (all models)

| Group | Star | Snowflake | Data Vault |
|:---|---:|---:|---:|
| Simple | 97.1 | 95.5 | 94.0 |
| Medium | 94.8 | 91.4 | 91.4 |
| Hard | 97.1 | 95.0 | 94.0 |
| 0–1 joins | 96.8 | 92.6 | 85.7 |
| 2–3 joins | 95.9 | 98.2 | 96.2 |
| 4 or more joins | n/a | 87.9 | 93.2 |

### Table 6. Outcomes of failed runs by schema variant (number of runs)

| Outcome | Star | Snowflake | Data Vault |
|:---|---:|---:|---:|
| Wrong result | 44 | 51 | 78 |
| Execution error: unknown table or column | 0 | 19 | 3 |
| Execution error: other | 0 | 6 | 5 |
| Timeout or no SQL | 2 | 0 | 0 |
| All failed runs | 46 | 76 | 86 |
| Coded: Schema linking | 0 | 19 | 3 |
| Coded: JOIN | 0 | 2 | 0 |
| Coded: GROUP BY | 0 | 1 | 0 |
| Coded: Nesting and set operations | 0 | 0 | 0 |
| Coded: Invalid SQL | 0 | 5 | 5 |
| Coded: Fan-out | 0 | 0 | 0 |
| Coded: Wrong hierarchy level | 0 | 0 | 0 |
| Coded: Miscellaneous | 2 | 2 | 0 |
| Coded: Misc.: empty groups added with zero | 19 | 23 | 24 |
| Coded: Misc.: return lines excluded | 25 | 24 | 54 |
