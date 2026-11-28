# Results (3780 runs, models: anthropic/claude-haiku-5.5, anthropic/claude-sonnet-5.5, deepseek/deepseek-v4.1-flash, google/gemini-3.8-flash, google/gemini-4-hydrogen, openai/gpt-6-luna, openai/gpt-6.2-sol)

### Execution accuracy (%) by model and schema variant

| Model | n per variant | star | snowflake | datavault |
|---|---|---|---|---|
| anthropic/claude-haiku-5.5 | 180 | 98.9 | 98.3 | 97.8 |
| anthropic/claude-sonnet-5.5 | 180 | 99.4 | 97.2 | 93.3 |
| deepseek/deepseek-v4.1-flash | 180 | 97.8 | 87.8 | 93.9 |
| google/gemini-3.8-flash | 180 | 98.3 | 98.9 | 97.8 |
| google/gemini-4-hydrogen | 180 | 97.8 | 97.8 | 93.9 |
| openai/gpt-6-luna | 180 | 95.6 | 91.1 | 88.3 |
| openai/gpt-6.2-sol | 180 | 86.7 | 86.7 | 87.2 |
| All models | 1260 | 96.3 | 94.0 | 93.2 |

### Execution accuracy (%) by difficulty tier and schema variant (all models)

| Tier | star | snowflake | datavault |
|---|---|---|---|
| simple | 97.1 | 95.5 | 94.0 |
| medium | 94.8 | 91.4 | 91.4 |
| hard | 97.1 | 95.0 | 94.0 |

### Execution accuracy (%) by number of joins in the reference query

| Joins | runs | star | snowflake | datavault |
|---|---|---|---|---|
| 0-1 | 1239 | 96.8 | 92.6 | 85.7 |
| 2-3 | 1680 | 95.9 | 98.2 | 96.2 |
| 4+ | 861 | – | 87.9 | 93.2 |

### Outcome of runs by schema variant (number of runs)

| Outcome | star | snowflake | datavault |
|---|---|---|---|
| correct | 1214 | 1184 | 1174 |
| execution error: grouping error | 0 | 1 | 0 |
| execution error: syntax error | 0 | 5 | 5 |
| execution error: unknown column | 0 | 18 | 1 |
| execution error: unknown table | 0 | 1 | 2 |
| no SQL returned | 2 | 0 | 0 |
| wrong result | 44 | 51 | 78 |

### Paired comparison of schema variants (exact McNemar test on majority outcome per model and question)

| Pair | only first correct | only second correct | p-value |
|---|---|---|---|
| star vs snowflake | 10 | 0 | 0.0020 |
| star vs datavault | 15 | 0 | 0.0001 |
| snowflake vs datavault | 12 | 7 | 0.3593 |

### Share of (model, question) pairs with identical outcome in all repetitions (%)

| Variant | stable |
|---|---|
| star | 97.1 |
| snowflake | 94.8 |
| datavault | 96.0 |

### Execution accuracy (%) per question (all models)

| Question | Tier | star | snowflake | datavault |
|---|---|---|---|---|
| Q01 | simple | 100.0 | 100.0 | 100.0 |
| Q02 | simple | 100.0 | 100.0 | 100.0 |
| Q03 | simple | 100.0 | 85.7 | 90.5 |
| Q04 | simple | 47.6 | 42.9 | 4.8 |
| Q05 | simple | 100.0 | 100.0 | 100.0 |
| Q06 | simple | 100.0 | 100.0 | 100.0 |
| Q07 | simple | 100.0 | 100.0 | 95.2 |
| Q08 | simple | 95.2 | 100.0 | 100.0 |
| Q09 | simple | 100.0 | 100.0 | 100.0 |
| Q10 | simple | 100.0 | 100.0 | 100.0 |
| Q11 | simple | 100.0 | 100.0 | 100.0 |
| Q12 | simple | 100.0 | 100.0 | 100.0 |
| Q13 | simple | 100.0 | 100.0 | 100.0 |
| Q14 | simple | 100.0 | 100.0 | 100.0 |
| Q15 | simple | 100.0 | 100.0 | 100.0 |
| Q16 | simple | 100.0 | 95.2 | 100.0 |
| Q17 | simple | 100.0 | 100.0 | 100.0 |
| Q18 | simple | 100.0 | 100.0 | 95.2 |
| Q19 | simple | 100.0 | 85.7 | 95.2 |
| Q20 | simple | 100.0 | 100.0 | 100.0 |
| Q21 | medium | 85.7 | 76.2 | 71.4 |
| Q22 | medium | 100.0 | 95.2 | 100.0 |
| Q23 | medium | 100.0 | 100.0 | 100.0 |
| Q24 | medium | 100.0 | 100.0 | 100.0 |
| Q25 | medium | 100.0 | 100.0 | 100.0 |
| Q26 | medium | 100.0 | 100.0 | 100.0 |
| Q27 | medium | 100.0 | 100.0 | 100.0 |
| Q28 | medium | 100.0 | 85.7 | 100.0 |
| Q29 | medium | 100.0 | 95.2 | 100.0 |
| Q30 | medium | 76.2 | 85.7 | 52.4 |
| Q31 | medium | 100.0 | 90.5 | 100.0 |
| Q32 | medium | 100.0 | 100.0 | 100.0 |
| Q33 | medium | 100.0 | 100.0 | 100.0 |
| Q34 | medium | 100.0 | 95.2 | 100.0 |
| Q35 | medium | 100.0 | 100.0 | 100.0 |
| Q36 | medium | 81.0 | 61.9 | 66.7 |
| Q37 | medium | 100.0 | 100.0 | 100.0 |
| Q38 | medium | 71.4 | 57.1 | 76.2 |
| Q39 | medium | 81.0 | 85.7 | 61.9 |
| Q40 | medium | 100.0 | 100.0 | 100.0 |
| Q41 | hard | 100.0 | 95.2 | 100.0 |
| Q42 | hard | 76.2 | 76.2 | 23.8 |
| Q43 | hard | 100.0 | 100.0 | 95.2 |
| Q44 | hard | 100.0 | 90.5 | 100.0 |
| Q45 | hard | 100.0 | 100.0 | 100.0 |
| Q46 | hard | 100.0 | 100.0 | 95.2 |
| Q47 | hard | 100.0 | 100.0 | 100.0 |
| Q48 | hard | 100.0 | 100.0 | 100.0 |
| Q49 | hard | 71.4 | 66.7 | 71.4 |
| Q50 | hard | 100.0 | 100.0 | 100.0 |
| Q51 | hard | 100.0 | 100.0 | 100.0 |
| Q52 | hard | 100.0 | 100.0 | 100.0 |
| Q53 | hard | 100.0 | 100.0 | 100.0 |
| Q54 | hard | 100.0 | 90.5 | 100.0 |
| Q55 | hard | 100.0 | 100.0 | 100.0 |
| Q56 | hard | 100.0 | 95.2 | 100.0 |
| Q57 | hard | 100.0 | 100.0 | 95.2 |
| Q58 | hard | 95.2 | 100.0 | 100.0 |
| Q59 | hard | 100.0 | 95.2 | 100.0 |
| Q60 | hard | 100.0 | 90.5 | 100.0 |

### Run details per model (for Sect. 3.4)

| Model | reported by API | request settings | run dates | runs | input tokens | output tokens |
|---|---|---|---|---|---|---|
| anthropic/claude-haiku-5.5 | anthropic/claude-haiku-5.5 | {"max_tokens": 16000} | 2026-11-27 – 2026-11-27 | 540 | 1,328,220 | 352,994 |
| anthropic/claude-sonnet-5.5 | anthropic/claude-sonnet-5.5 | {"max_tokens": 16000} | 2026-11-27 – 2026-11-27 | 540 | 1,328,220 | 180,566 |
| deepseek/deepseek-v4.1-flash | deepseek/deepseek-v4.1-flash | {"max_tokens": 16000, "temperature": 0.0} | 2026-11-27 – 2026-11-27 | 540 | 761,599 | 517,150 |
| google/gemini-3.8-flash | google/gemini-3.8-flash | {"max_tokens": 16000, "temperature": 0.0} | 2026-11-27 – 2026-11-27 | 540 | 844,671 | 645,401 |
| google/gemini-4-hydrogen | google/gemini-4-hydrogen | {"max_tokens": 16000, "temperature": 0.0} | 2026-11-27 – 2026-11-27 | 540 | 854,325 | 542,640 |
| openai/gpt-6-luna | openai/gpt-6-luna | {"max_tokens": 16000} | 2026-11-27 – 2026-11-27 | 540 | 731,934 | 178,207 |
| openai/gpt-6.2-sol | openai/gpt-6.2-sol | {"max_tokens": 16000} | 2026-11-27 – 2026-11-27 | 540 | 731,934 | 72,645 |
