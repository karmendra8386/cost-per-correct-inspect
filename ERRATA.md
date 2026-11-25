# Errata — Cost Per Correct

Everything known to be wrong, weak, or misleading anywhere in this
benchmark's history, in one place, maintained by the author. If it is not
disclosed here, it is not being concealed — it has not been found yet.
Corrections are appended, never silently edited.

## E1 — Platform errors in the first hosted run (2026-10-11) — DISCLOSED AT ENTRY

In the original Kaggle Benchmarks run, the e2 rows for the non-Gemini
models returned ERROR. Those errors were **Kaggle platform errors, not
model failures**. They were disclosed in the original entry write-up on
the day of the run, are labeled as platform errors in the deposited
results file (`hosted-results-2026-10-11.csv`), and remain labeled in
every downstream artifact, including the replication results page.

## E2 — Audit of the wider development suite (2026-10-31) — THE DONATED SET IS CLEAN; THE UNPUBLISHED SUITE WAS NOT

The published v1.0.0 dataset contains 5 of the 24 tasks in the author's
local development suite. On 2026-10-31 the full 24-task suite was
independently audited (every gold recomputed; adversarial probes run
against every verifier). Findings:

- **The five deposited tasks (e1–e5) — the entire contents of this
  package — all audited SOUND.** Golds recompute exactly (1898; 2019;
  negative; 43200; 330); verifiers accept the golds and reject plausible
  wrong answers. One further easy task (e8) was also sound but is not
  part of the deposited set.
- **Six tasks in the wider suite had golds that were wrong or not
  determinately checkable: m7, m8, h2, h4, h5, h7.** Worst cases:
  - **h4** — the stated gold ("claim disproved") is contradicted by the
    task's own numbers: on the natural reading the claim is *true*
    ($2.86 vs $31.58 cost per correct, ≈11× in the cheap tier's favor).
    The verifier rewarded the wrong conclusion and failed the right one.
  - **h7** — ill-posed: no break-even volume exists as posed (tiered
    average $0.0067/request is below the $0.008 flat price at *every*
    volume, since both are pure per-request prices).
  - **m7, m8, h2, h5** — open-ended prompts with no determinate gold;
    any "correct" answer was a matter of taste, not verification.
- **15 of the 24 verifiers were weak or fragile** (single-keyword
  substring checks that passed plausible wrong answers and/or failed
  plausible right ones — e.g., a "spam" check that also matched
  "not spam"). All six wrong-gold tasks sat in the medium/hard tiers.

**Disposition:** none of m7, m8, h2, h4, h5, h7 — and none of the other 19
undeposited tasks — is included in this package or in the replication
challenge basket, both of which are exactly the audited-sound deposited
set e1–e5. The six unsound tasks were rewritten in place (same IDs, new
deterministic prompts and re-derived golds) and the weak verifiers
hardened in a staged successor suite (54 tasks); that suite is
unpublished as of this writing, and its publication is a separate,
versioned event — this package will move to it only as a new pinned
version, with this errata carried forward.

## E3 — Price dependence (standing caveat, not a defect)

Cost-per-correct figures are comparable only across runs priced with the
same dated price snapshot. The scorer records the snapshot date in every
log and refuses to price models absent from the snapshot rather than
substituting placeholder rates. Kaggle's hosted pages report pass/fail
only; no dollar figures exist for the 2026-10-11 hosted run, and any
third-party dollar figure attributed to it is fabricated.

## E4 — Kaggle page description vs deposited set (noted 2026-11-01)

The Kaggle benchmark's description text has at times described the wider
24-task suite while the hosted/deposited set is the 5 tasks above. The
deposited dataset (this package's source of truth) is unambiguous:
`task_count: 5`, tasks e1–e5. Where any platform page disagrees with the
deposit, the deposit governs.
