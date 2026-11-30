# Blind recoding of failed runs (agreement check)

`coding_sample.csv` holds 59 failed runs (all 39 failures that are not alternative readings and 20 of the 169
alternative readings, drawn with seed 2027), shuffled, with the category column empty.

Recoding actually done for the paper (30 Nov 2026): the same LLM that drafted the first coding (Claude) coded
the sample again in a fresh context that saw only this file and the category definitions in
`UPUTE_DRUGI_KODER.md`, not `errors_precoded.csv`. Result: `coding_sample_filled.csv`; agreement
(`python agreement.py errors_precoded.csv second_coder/coding_sample_filled.csv`) in `agreement_out.txt`:
57 of 59 rows (96.6%), Cohen's kappa 0.957. Both disagreements are the two Q36 queries that counted an all-NULL
row as a receipt (first coding: misc; recoding: zero_fill). This is an LLM-LLM check, not a human second coder;
a human coder can fill a fresh copy of `coding_sample.csv` and run the same command.
