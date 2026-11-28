# Additional statistics (3780 runs, 7 models)

Bonferroni-corrected significance level: 0.05/3 = 0.0167.

### Execution accuracy (%) with 95% cluster-bootstrap CI (resampling questions, 2,000 samples)

| Model | Star | Snowflake | Data Vault |
|:---|---:|---:|---:|
| anthropic/claude-haiku-5.5 | 98.9 [97.2, 100.0] (n=180) | 98.3 [95.6, 100.0] (n=180) | 97.8 [94.4, 100.0] (n=180) |
| anthropic/claude-sonnet-5.5 | 99.4 [98.3, 100.0] (n=180) | 97.2 [93.3, 100.0] (n=180) | 93.3 [87.8, 97.8] (n=180) |
| deepseek/deepseek-v4.1-flash | 97.8 [95.0, 99.4] (n=180) | 87.8 [80.6, 93.9] (n=180) | 93.9 [88.3, 98.9] (n=180) |
| google/gemini-3.8-flash | 98.3 [95.0, 100.0] (n=180) | 98.9 [96.7, 100.0] (n=180) | 97.8 [93.9, 100.0] (n=180) |
| google/gemini-4-hydrogen | 97.8 [93.9, 100.0] (n=180) | 97.8 [93.9, 100.0] (n=180) | 93.9 [87.8, 98.9] (n=180) |
| openai/gpt-6-luna | 95.6 [90.6, 99.4] (n=180) | 91.1 [84.4, 96.7] (n=180) | 88.3 [80.6, 95.6] (n=180) |
| openai/gpt-6.2-sol | 86.7 [78.3, 95.0] (n=180) | 86.7 [78.3, 95.0] (n=180) | 87.2 [78.9, 95.0] (n=180) |
| All models | 96.3 [93.7, 98.6] (n=1260) | 94.0 [90.8, 96.7] (n=1260) | 93.2 [88.4, 97.1] (n=1260) |

### Exact McNemar test on the majority outcome per question (b: only first correct, c: only second correct)

| Model | Pair | b | c | p-value | p < 0.0167 |
|:---|---:|---:|---:|---:|---:|
| anthropic/claude-haiku-5.5 | Star vs. Snowflake | 1 | 0 | 1.0000 | no |
| anthropic/claude-haiku-5.5 | Star vs. Data Vault | 1 | 0 | 1.0000 | no |
| anthropic/claude-haiku-5.5 | Snowflake vs. Data Vault | 0 | 0 | 1.0000 | no |
| anthropic/claude-sonnet-5.5 | Star vs. Snowflake | 1 | 0 | 1.0000 | no |
| anthropic/claude-sonnet-5.5 | Star vs. Data Vault | 3 | 0 | 0.2500 | no |
| anthropic/claude-sonnet-5.5 | Snowflake vs. Data Vault | 3 | 1 | 0.6250 | no |
| deepseek/deepseek-v4.1-flash | Star vs. Snowflake | 6 | 0 | 0.0312 | no |
| deepseek/deepseek-v4.1-flash | Star vs. Data Vault | 4 | 0 | 0.1250 | no |
| deepseek/deepseek-v4.1-flash | Snowflake vs. Data Vault | 4 | 6 | 0.7539 | no |
| google/gemini-3.8-flash | Star vs. Snowflake | 0 | 0 | 1.0000 | no |
| google/gemini-3.8-flash | Star vs. Data Vault | 0 | 0 | 1.0000 | no |
| google/gemini-3.8-flash | Snowflake vs. Data Vault | 0 | 0 | 1.0000 | no |
| google/gemini-4-hydrogen | Star vs. Snowflake | 0 | 0 | 1.0000 | no |
| google/gemini-4-hydrogen | Star vs. Data Vault | 3 | 0 | 0.2500 | no |
| google/gemini-4-hydrogen | Snowflake vs. Data Vault | 3 | 0 | 0.2500 | no |
| openai/gpt-6-luna | Star vs. Snowflake | 2 | 0 | 0.5000 | no |
| openai/gpt-6-luna | Star vs. Data Vault | 4 | 0 | 0.1250 | no |
| openai/gpt-6-luna | Snowflake vs. Data Vault | 2 | 0 | 0.5000 | no |
| openai/gpt-6.2-sol | Star vs. Snowflake | 0 | 0 | 1.0000 | no |
| openai/gpt-6.2-sol | Star vs. Data Vault | 0 | 0 | 1.0000 | no |
| openai/gpt-6.2-sol | Snowflake vs. Data Vault | 0 | 0 | 1.0000 | no |
| All models (pooled) | Star vs. Snowflake | 10 | 0 | 0.0020 | yes |
| All models (pooled) | Star vs. Data Vault | 15 | 0 | < 0.0001 | yes |
| All models (pooled) | Snowflake vs. Data Vault | 12 | 7 | 0.3593 | no |

### GEE logistic regression, odds ratio of a correct run (reference: Star; model as fixed effect; exchangeable correlation within question; robust SE)

| Comparison | Odds ratio | 95% CI | p-value |
|:---|---:|---:|---:|
| Data Vault vs. Star | 0.53 | [0.41, 0.67] | < 0.0001 |
| Snowflake vs. Star | 0.60 | [0.45, 0.81] | 0.0007 |

### GEE logistic regression, odds ratio of a correct run (reference: Snowflake; model as fixed effect; exchangeable correlation within question; robust SE)

| Comparison | Odds ratio | 95% CI | p-value |
|:---|---:|---:|---:|
| Data Vault vs. Snowflake | 0.88 | [0.59, 1.31] | 0.5261 |
| Star vs. Snowflake | 1.67 | [1.24, 2.24] | 0.0007 |

### Execution accuracy (%) by model and tier

| Model | Tier | Star | Snowflake | Data Vault |
|:---|---:|---:|---:|---:|
| anthropic/claude-haiku-5.5 | simple | 96.7 | 96.7 | 96.7 |
| anthropic/claude-haiku-5.5 | medium | 100.0 | 100.0 | 96.7 |
| anthropic/claude-haiku-5.5 | hard | 100.0 | 98.3 | 100.0 |
| anthropic/claude-sonnet-5.5 | simple | 100.0 | 95.0 | 86.7 |
| anthropic/claude-sonnet-5.5 | medium | 100.0 | 96.7 | 98.3 |
| anthropic/claude-sonnet-5.5 | hard | 98.3 | 100.0 | 95.0 |
| deepseek/deepseek-v4.1-flash | simple | 100.0 | 93.3 | 95.0 |
| deepseek/deepseek-v4.1-flash | medium | 96.7 | 86.7 | 93.3 |
| deepseek/deepseek-v4.1-flash | hard | 96.7 | 83.3 | 93.3 |
| google/gemini-3.8-flash | simple | 95.0 | 96.7 | 95.0 |
| google/gemini-3.8-flash | medium | 100.0 | 100.0 | 100.0 |
| google/gemini-3.8-flash | hard | 100.0 | 100.0 | 98.3 |
| google/gemini-4-hydrogen | simple | 95.0 | 95.0 | 95.0 |
| google/gemini-4-hydrogen | medium | 100.0 | 98.3 | 91.7 |
| google/gemini-4-hydrogen | hard | 98.3 | 100.0 | 95.0 |
| openai/gpt-6-luna | simple | 98.3 | 96.7 | 95.0 |
| openai/gpt-6-luna | medium | 91.7 | 83.3 | 83.3 |
| openai/gpt-6-luna | hard | 96.7 | 93.3 | 86.7 |
| openai/gpt-6.2-sol | simple | 95.0 | 95.0 | 95.0 |
| openai/gpt-6.2-sol | medium | 75.0 | 75.0 | 76.7 |
| openai/gpt-6.2-sol | hard | 90.0 | 90.0 | 90.0 |

### Runs cut off by the output limit (finish_reason = length)

| Model | Star | Snowflake | Data Vault |
|:---|---:|---:|---:|
| anthropic/claude-haiku-5.5 | 0 | 0 | 0 |
| anthropic/claude-sonnet-5.5 | 0 | 0 | 0 |
| deepseek/deepseek-v4.1-flash | 1 | 0 | 0 |
| google/gemini-3.8-flash | 0 | 0 | 0 |
| google/gemini-4-hydrogen | 0 | 0 | 0 |
| openai/gpt-6-luna | 0 | 0 | 0 |
| openai/gpt-6.2-sol | 0 | 0 | 0 |

### Share (%) of (model, question) combinations with the same outcome in all runs

| Model | Star | Snowflake | Data Vault |
|:---|---:|---:|---:|
| anthropic/claude-haiku-5.5 | 96.7 | 96.7 | 95.0 |
| anthropic/claude-sonnet-5.5 | 98.3 | 96.7 | 91.7 |
| deepseek/deepseek-v4.1-flash | 93.3 | 83.3 | 95.0 |
| google/gemini-3.8-flash | 100.0 | 98.3 | 98.3 |
| google/gemini-4-hydrogen | 98.3 | 98.3 | 98.3 |
| openai/gpt-6-luna | 93.3 | 90.0 | 95.0 |
| openai/gpt-6.2-sol | 100.0 | 100.0 | 98.3 |
| All models | 97.1 | 94.8 | 96.0 |

## Sensitivity analysis (post hoc): 169 runs coded as zero_fill or returns_excluded counted as correct

### Lenient execution accuracy (%)

| Model | Star | Snowflake | Data Vault |
|:---|---:|---:|---:|
| anthropic/claude-haiku-5.5 | 99.4 | 100.0 | 100.0 |
| anthropic/claude-sonnet-5.5 | 100.0 | 97.2 | 97.2 |
| deepseek/deepseek-v4.1-flash | 99.4 | 89.4 | 99.4 |
| google/gemini-3.8-flash | 100.0 | 100.0 | 100.0 |
| google/gemini-4-hydrogen | 100.0 | 100.0 | 100.0 |
| openai/gpt-6-luna | 100.0 | 97.2 | 98.9 |
| openai/gpt-6.2-sol | 100.0 | 100.0 | 100.0 |
| All models | 99.8 | 97.7 | 99.4 |

### Exact McNemar test, lenient outcome

| Model | Pair | b | c | p-value | p < 0.0167 |
|:---|---:|---:|---:|---:|---:|
| anthropic/claude-haiku-5.5 | Star vs. Snowflake | 0 | 0 | 1.0000 | no |
| anthropic/claude-haiku-5.5 | Star vs. Data Vault | 0 | 0 | 1.0000 | no |
| anthropic/claude-haiku-5.5 | Snowflake vs. Data Vault | 0 | 0 | 1.0000 | no |
| anthropic/claude-sonnet-5.5 | Star vs. Snowflake | 1 | 0 | 1.0000 | no |
| anthropic/claude-sonnet-5.5 | Star vs. Data Vault | 1 | 0 | 1.0000 | no |
| anthropic/claude-sonnet-5.5 | Snowflake vs. Data Vault | 1 | 1 | 1.0000 | no |
| deepseek/deepseek-v4.1-flash | Star vs. Snowflake | 6 | 0 | 0.0312 | no |
| deepseek/deepseek-v4.1-flash | Star vs. Data Vault | 0 | 0 | 1.0000 | no |
| deepseek/deepseek-v4.1-flash | Snowflake vs. Data Vault | 0 | 6 | 0.0312 | no |
| google/gemini-3.8-flash | Star vs. Snowflake | 0 | 0 | 1.0000 | no |
| google/gemini-3.8-flash | Star vs. Data Vault | 0 | 0 | 1.0000 | no |
| google/gemini-3.8-flash | Snowflake vs. Data Vault | 0 | 0 | 1.0000 | no |
| google/gemini-4-hydrogen | Star vs. Snowflake | 0 | 0 | 1.0000 | no |
| google/gemini-4-hydrogen | Star vs. Data Vault | 0 | 0 | 1.0000 | no |
| google/gemini-4-hydrogen | Snowflake vs. Data Vault | 0 | 0 | 1.0000 | no |
| openai/gpt-6-luna | Star vs. Snowflake | 0 | 0 | 1.0000 | no |
| openai/gpt-6-luna | Star vs. Data Vault | 0 | 0 | 1.0000 | no |
| openai/gpt-6-luna | Snowflake vs. Data Vault | 0 | 0 | 1.0000 | no |
| openai/gpt-6.2-sol | Star vs. Snowflake | 0 | 0 | 1.0000 | no |
| openai/gpt-6.2-sol | Star vs. Data Vault | 0 | 0 | 1.0000 | no |
| openai/gpt-6.2-sol | Snowflake vs. Data Vault | 0 | 0 | 1.0000 | no |
| All models (pooled) | Star vs. Snowflake | 7 | 0 | 0.0156 | yes |
| All models (pooled) | Star vs. Data Vault | 1 | 0 | 1.0000 | no |
| All models (pooled) | Snowflake vs. Data Vault | 1 | 7 | 0.0703 | no |

### Lenient accuracy (%) by tier and joins

| Group | Star | Snowflake | Data Vault |
|:---|---:|---:|---:|
| Simple | 99.8 | 98.3 | 98.8 |
| Medium | 100.0 | 96.9 | 100.0 |
| Hard | 99.8 | 97.9 | 99.3 |
| 0–1 joins | 99.8 | 98.7 | 98.6 |
| 2–3 joins | 99.8 | 98.9 | 99.4 |
| 4 or more joins | n/a | 94.3 | 99.6 |

### GEE logistic regression, odds ratio of a correct run (reference: Star; model as fixed effect; exchangeable correlation within question; robust SE)

| Comparison | Odds ratio | 95% CI | p-value |
|:---|---:|---:|---:|
| Data Vault vs. Star | 0.25 | [0.05, 1.23] | 0.0870 |
| Snowflake vs. Star | 0.06 | [0.01, 0.29] | 0.0004 |

### GEE logistic regression, odds ratio of a correct run (reference: Snowflake; model as fixed effect; exchangeable correlation within question; robust SE)

| Comparison | Odds ratio | 95% CI | p-value |
|:---|---:|---:|---:|
| Data Vault vs. Snowflake | 3.81 | [1.71, 8.47] | 0.0010 |
| Star vs. Snowflake | 15.49 | [3.41, 70.39] | 0.0004 |
