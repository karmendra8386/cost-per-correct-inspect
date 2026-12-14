# Cost Per Correct — for Inspect AI

**The donation is the metric; the tasks are its reference suite.** Cost Per
Correct scores a model run on **cost per correct answer** — total run spend
(USD) ÷ number of correct answers — always reported alongside accuracy,
because cost per correct without an accuracy floor is a misleading number.
This repository implements the metric as an [Inspect AI](https://inspect.aisi.org.uk/)
eval whose scorer prices each run's token usage and emits the paired
readout, with a small published task suite attached as the worked example
and smoke test.

## The suite

Cost Per Correct **v1.0.0** — 5 tasks, easy tier (2 arithmetic, 2
extraction, 1 classification), each graded by a deterministic regex
assertion. No LLM judge. The tasks are loaded from the published dataset,
pinned to an exact revision, so the suite you run is the suite the DOI
names:

- **Dataset:** Zenodo DOI [10.5281/zenodo.23439614](https://doi.org/10.5281/zenodo.23439614)
  (CC BY 4.0), mirrored on Hugging Face as
  [`karmendra8386/cost-per-correct`](https://huggingface.co/datasets/karmendra8386/cost-per-correct)
  (pinned revision `f4cbcc261ebff9ee4e8752e83933f2e829956131`)
- **First hosted run:** Kaggle Benchmarks, 11 October 2026 — Gemini 2.5
  Flash 5/5 PASS; GPT-OSS 120B genuinely failed one task; three "Error"
  rows on one task were Kaggle **platform errors, not model failures**,
  disclosed at the time and carried in [ERRATA.md](ERRATA.md).

## Run it

```bash
uv sync            # or: pip install .
inspect eval src/cost_per_correct_inspect/task.py --model groq/openai/gpt-oss-120b
```

Protocol (fixed): one attempt per task, temperature 0, every completion
token — including reasoning tokens — counted and billed.

## How the scorer prices a run

Token usage comes from Inspect's own usage records. Costs are computed
with [tokenecon](https://pypi.org/project/tokenecon/) (software DOI
10.5281/zenodo.23427025) from the **dated price snapshot** in
`src/cost_per_correct_inspect/prices.json` (snapshot date is printed in
every score explanation and recorded in every log). Two honesty rules:

- tokenecon's built-in tier prices are illustrative placeholders and are
  **not** used; only the dated, sourced snapshot prices a run.
- A model absent from the snapshot is reported **unpriced** and its cost
  per correct is undefined — never silently priced, never $0. Cost-per-
  correct figures are comparable only across runs priced with the same
  snapshot. Add your model's dated rates to `prices.json` to price it.

If no answer is correct, cost per correct is reported as NaN ("no correct
answers"), never zero or infinity.

## Limitations — read before citing any number from this suite

Five easy-tier tasks is a **smoke-test-sized, cost-efficiency
micro-benchmark**. It is not a capability benchmark, not a general model
ranking, and not hard. Models are expected to saturate or near-saturate
the accuracy side; the signal is in what the correct answers cost and how
that changes across harnesses and provider routes. Full provenance, the
verification audit of the task set, and all known errata:
[METHODS.md](METHODS.md) and [ERRATA.md](ERRATA.md).

## Verification logs

`logs/` contains end-to-end verification logs produced with Inspect's
`mockllm` test double (scripted outputs — **not** model results), proving
the pipeline runs and the metric math behaves, including the
zero-correct guard. See `logs/README.md`.

## Citation

```bibtex
@dataset{pandey2026costpercorrect,
  author    = {Pandey, Karmendra},
  title     = {Cost Per Correct: a verified benchmark of cost per
               correct answer for AI agents},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.23439614},
  url       = {https://doi.org/10.5281/zenodo.23439614}
}
```

## License

CC BY 4.0 (see `LICENSE`). Maintained by Karmendra Pandey
(ORCID [0009-0000-3461-9889](https://orcid.org/0009-0000-3461-9889)),
Practice Architect, AI & ML Practice, TEKsystems Global Services.

## Citation

If you use this benchmark or cite any number from this suite, please cite the dataset deposit:

```bibtex
@misc{pandey2026costpercorrect,
  author       = {Pandey, Karmendra},
  title        = {Cost Per Correct: a verified benchmark of cost per correct answer for AI agents},
  year         = {2026},
  publisher    = {Zenodo},
  doi          = {10.5281/zenodo.23439613},
  url          = {https://doi.org/10.5281/zenodo.23439613},
  note         = {Concept DOI (all versions). Current version: v2.0.0, DOI 10.5281/zenodo.24879508}
}
```

A `CITATION.cff` file is included for automated citation tooling.
