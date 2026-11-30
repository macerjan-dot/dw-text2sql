# Follow-up run: four 'products sold' questions with the definition of returns (post hoc)

Models: 7; runs in the follow-up: 252; matching runs in the main run: 252.

| Variant | Main run: correct | Main run: returns excluded | With definition: correct | With definition: returns excluded |
|:---|---:|---:|---:|---:|
| Star | 59 of 84 (70.2%) | 25 | 84 of 84 (100.0%) | 0 |
| Snowflake | 61 of 84 (72.6%) | 23 | 84 of 84 (100.0%) | 0 |
| Data Vault | 30 of 84 (35.7%) | 54 | 84 of 84 (100.0%) | 0 |
| All | 150 of 252 (59.5%) | 102 | 252 of 252 (100.0%) | 0 |

| Model | Variant | Main run correct | With definition correct |
|:---|:---|---:|---:|
| anthropic/claude-haiku-5.5 | Star | 11/12 | 12/12 |
| anthropic/claude-haiku-5.5 | Snowflake | 9/12 | 12/12 |
| anthropic/claude-haiku-5.5 | Data Vault | 9/12 | 12/12 |
| anthropic/claude-sonnet-5.5 | Star | 11/12 | 12/12 |
| anthropic/claude-sonnet-5.5 | Snowflake | 12/12 | 12/12 |
| anthropic/claude-sonnet-5.5 | Data Vault | 5/12 | 12/12 |
| deepseek/deepseek-v4.1-flash | Star | 10/12 | 12/12 |
| deepseek/deepseek-v4.1-flash | Snowflake | 10/12 | 12/12 |
| deepseek/deepseek-v4.1-flash | Data Vault | 2/12 | 12/12 |
| google/gemini-3.8-flash | Star | 9/12 | 12/12 |
| google/gemini-3.8-flash | Snowflake | 10/12 | 12/12 |
| google/gemini-3.8-flash | Data Vault | 8/12 | 12/12 |
| google/gemini-4-hydrogen | Star | 8/12 | 12/12 |
| google/gemini-4-hydrogen | Snowflake | 9/12 | 12/12 |
| google/gemini-4-hydrogen | Data Vault | 1/12 | 12/12 |
| openai/gpt-6-luna | Star | 10/12 | 12/12 |
| openai/gpt-6-luna | Snowflake | 11/12 | 12/12 |
| openai/gpt-6-luna | Data Vault | 5/12 | 12/12 |
| openai/gpt-6.2-sol | Star | 0/12 | 12/12 |
| openai/gpt-6.2-sol | Snowflake | 0/12 | 12/12 |
| openai/gpt-6.2-sol | Data Vault | 0/12 | 12/12 |

### Exact McNemar test between variants on these four questions (majority of three runs; pairs = models x questions)

| Run | Pair | b | c | p |
|:---|:---|---:|---:|---:|
| Main run | Star vs. Snowflake | 1 | 0 | 1.0000 |
| Main run | Star vs. Data Vault | 12 | 0 | 0.0005 |
| Main run | Snowflake vs. Data Vault | 11 | 0 | 0.0010 |
| With definition | Star vs. Snowflake | 0 | 0 | 1.0000 |
| With definition | Star vs. Data Vault | 0 | 0 | 1.0000 |
| With definition | Snowflake vs. Data Vault | 0 | 0 | 1.0000 |

Failures with the definition that are not 'returns excluded': 0

Real OpenRouter spend of the follow-up: 0.9164 USD
