# Verification logs

These logs prove the eval pipeline runs end-to-end and the metric behaves
as documented. They were produced with Inspect AI's built-in **`mockllm`
test double with scripted outputs — they are NOT model results** and must
never be cited as such.

| Log | Scripted behaviour | Observed readout (2026-11-01, inspect_ai 0.3.287) |
|---|---|---|
| `verify_all_correct.eval` | Scripted correct answer to all 5 tasks | status success; accuracy 1.0, `n_correct` = 5; `mockllm` is not in the price snapshot ⇒ cost per correct NaN, `n_unpriced` = 5 (the priced-or-unpriced honesty rule, exercised live) |
| `verify_mixed.eval` | 3 scripted correct, 2 scripted wrong | status success; accuracy 0.6, `n_correct` = 3; cost per correct NaN (unpriced model, as above) |

The priced path (a model present in `prices.json`) is covered by the unit
tests in `tests/` — including the rule that spend on wrong answers counts
in the numerator — and will be exercised live by the two real-model logs
produced at register submission time.

The two-model logs the Inspect Evals Register requires at submission time
must come from **real models**; they are produced in the submission step
(small/cheap models are explicitly acceptable to the register) and will be
uploaded to the register's log store then — not fabricated from test
doubles here.

Metric math is additionally covered by unit tests in `tests/`
(total-spend numerator including wrong answers; zero-correct ⇒ NaN;
any unpriced sample ⇒ run unpriced; snapshot-rate arithmetic).
