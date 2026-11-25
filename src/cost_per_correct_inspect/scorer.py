"""Scorer for Cost Per Correct.

Two paired readouts, by design — neither is meaningful alone:

- **accuracy**: fraction of tasks whose response matches the task's
  deterministic regex assertion (the exact assertions published in the
  dataset, DOI 10.5281/zenodo.23439614). No LLM judge.
- **cost_per_correct**: total priced spend (USD) across ALL samples in the
  run — including spend on wrong answers — divided by the number of correct
  answers. If no answer is correct, cost per correct is undefined and the
  metric reports NaN ("no correct answers"), never $0 or infinity.

Token usage is read from Inspect's own model-usage records and priced with
the dated snapshot in ``prices.json`` via tokenecon. A run is priced or it
is not: if the run's model is absent from the snapshot, samples are marked
unpriced (counted in the metric's ``n_unpriced`` field) and cost per correct
is undefined for the run — never silently priced, never reported as $0.
"""

from __future__ import annotations

import math
import re

from inspect_ai.scorer import (
    CORRECT,
    INCORRECT,
    Score,
    Scorer,
    Target,
    accuracy,
    metric,
    scorer,
    value_to_float,
)
from inspect_ai.solver import TaskState

from cost_per_correct_inspect.pricing import price_call, snapshot_date


@metric
def cost_per_correct():
    """Aggregate metric: total priced spend / number of correct answers."""

    def compute(scores: list) -> dict:
        total_cost = 0.0
        n_correct = 0
        n_priced = 0
        n_unpriced = 0
        to_float = value_to_float()
        for sample_score in scores:
            score = sample_score.score
            # Count correctness the way Inspect's own accuracy() does, so
            # the count is right whether score values arrive as "C"/"I"
            # or as reduced numerics (1.0/0.0) in the eval pipeline.
            if to_float(score.value) == 1.0:
                n_correct += 1
            metadata = score.metadata or {}
            if metadata.get("priced"):
                n_priced += 1
                total_cost += float(metadata.get("cost_usd") or 0.0)
            else:
                n_unpriced += 1
        # A run is priced or it is not: if any sample is unpriced, the run's
        # cost per correct is undefined (NaN) — never a partial-spend figure
        # and never $0. (Within one Inspect run all samples share one model,
        # so mixed pricing should not occur; this keeps it honest if it does.)
        cpc = (
            total_cost / n_correct
            if (n_correct > 0 and n_unpriced == 0)
            else float("nan")
        )
        return {
            "cost_per_correct_usd": cpc,
            "total_cost_usd": total_cost,
            "n_correct": n_correct,
            "n_priced": n_priced,
            "n_unpriced": n_unpriced,
        }

    return compute


@scorer(metrics=[accuracy(), cost_per_correct()])
def cost_per_correct_scorer() -> Scorer:
    """Regex correctness + per-sample cost accounting."""

    async def score(state: TaskState, target: Target) -> Score:
        pattern = (state.metadata or {}).get("grading_pattern")
        answer = state.output.completion if state.output else ""
        if pattern:
            correct = re.search(pattern, answer) is not None
            basis = f"dataset regex assertion {pattern!r}"
        else:  # fallback: exact target match (should not happen for v1.0.0)
            correct = answer.strip() == target.text.strip()
            basis = "exact target match (no pattern in metadata)"

        usage = state.output.usage if state.output else None
        input_tokens = int(usage.input_tokens) if usage else 0
        output_tokens = int(usage.output_tokens) if usage else 0
        cost = None
        if usage is not None:
            cost = price_call(state.model, input_tokens, output_tokens)

        return Score(
            value=CORRECT if correct else INCORRECT,
            answer=answer,
            explanation=(
                f"{'Correct' if correct else 'Incorrect'} by {basis}. "
                f"Tokens in/out: {input_tokens}/{output_tokens}. "
                + (
                    f"Priced at {snapshot_date()} snapshot: ${cost:.6f}."
                    if cost is not None
                    else "Model not in the price snapshot — reported unpriced."
                )
            ),
            metadata={
                "cost_usd": cost,
                "priced": cost is not None,
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "price_snapshot": snapshot_date(),
            },
        )

    return score
