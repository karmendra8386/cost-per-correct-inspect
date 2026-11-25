# Methods — Cost Per Correct (Inspect implementation)

One page: what the metric is, how the tasks were verified, where they came
from, and what is disclosed about them. Everything a maintainer or a
downstream user needs to judge the suite without taking anything on trust.

## The metric

**Cost per correct = total run spend (USD) ÷ number of correct answers**,
always reported next to accuracy. The denominator counts correct answers;
the numerator counts *all* spend in the run, including spend on wrong
answers — a model that burns tokens failing is not rewarded for it. Zero
correct answers ⇒ cost per correct is undefined (reported NaN), never $0
or ∞. Spend is priced from provider-reported token usage (Inspect's usage
records) at a **dated price snapshot** (`prices.json`, computed with
tokenecon's cost engine): figures are comparable only across runs priced
with the same snapshot, and the snapshot date is recorded in every log.

## Grading

Deterministic regex assertions, exactly as published in the dataset —
one attempt per task, temperature 0, no LLM judge, no sampling. The
assertions are the dataset's own `grading_pattern` fields, carried in each
sample's metadata, so the graded suite is the deposited suite.

## Provenance of the tasks

The hosted Kaggle benchmark's configuration was never exported from
Kaggle. The five task definitions were transcribed from the local source
code used to build the hosted benchmark and cross-checked against three
independent entry-time records: the local suite definitions, the entry-day
record written from the live Kaggle task pages (2026-10-11), and the
deposited dataset files. Only tasks e1–e5 of the 24-task local development
suite are in the published v1.0.0 dataset; the other 19 were never
deposited and are **not** part of this package (see ERRATA.md for their
audit — it is disclosed, not hidden).

## Verification audit (2026-10-31)

All 24 local-suite verifiers and golds were independently audited
(recomputed from first principles, with adversarial probes — planted wrong
answers that must fail). Disposition for the five tasks in this package:

| Task | Type | Gold | Audit verdict |
|---|---|---|---|
| e1 | arithmetic (47×38+112) | 1898 | SOUND — recomputed; verifier accepts gold, rejects plausible wrong answers |
| e2 | extraction (founding year) | 2019 | SOUND |
| e3 | classification (sentiment) | negative | SOUND — rival labels do not contain the target string |
| e4 | arithmetic (240/min × 3 h) | 43200 | SOUND — recomputed |
| e5 | extraction (height) | 330 | SOUND |

The audit's findings on the wider, unpublished suite — including six
tasks whose golds were wrong or not determinately checkable — are in
ERRATA.md. None of those tasks is in this package.

## Known artefacts, disclosed

- **Platform errors in the original hosted run.** In the 2026-10-11
  Kaggle run, the e2 rows for the non-Gemini models returned ERROR. Those
  were Kaggle platform errors, not model failures; they were disclosed in
  the original entry write-up and remain disclosed in the deposited
  results file and in ERRATA.md. The task itself was left as-is rather
  than quietly rebuilt.
- **Price dependence.** Cost-per-correct numbers move with the price
  snapshot. No dollar figures are attributed to the Kaggle hosted runs —
  Kaggle's pages report pass/fail only — and none should be inferred.
- **Scope.** v1.0.0 is five easy tasks: a cost-efficiency smoke suite.
  It does not rank general capability and should not be cited as one.

## Versioning and the upgrade path

Task or verifier changes increment the dataset version on Zenodo (new
version DOI under concept DOI 10.5281/zenodo.23439613), the HF mirror is
re-pinned here, and the change is announced in this repo — never applied
retroactively or silently. A verified, expanded successor suite (54
tasks, all golds re-derived, verifiers hardened per the 2026-10-31 audit)
exists in staged form; when its author publishes it as dataset v2, this
package will be updated to a pinned v2 revision as a new register version,
with v1.0.0 remaining reproducible at its pinned revision.
