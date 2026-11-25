"""Pricing for Cost Per Correct runs.

Costs are computed with tokenecon's ``ModelTier.call_cost`` engine, priced
from the dated snapshot in ``prices.json`` shipped with this package.

Honesty rules (see METHODS.md):
- tokenecon's built-in ``DEFAULT_TIERS`` are illustrative placeholders and
  are deliberately NOT used as prices.
- A model absent from the snapshot is UNPRICED. The scorer reports it as
  such; it never substitutes a placeholder rate.
"""

from __future__ import annotations

import json
from functools import lru_cache
from importlib import resources

from tokenecon.pricing import ModelTier


@lru_cache(maxsize=1)
def load_snapshot() -> dict:
    """Load the dated price snapshot shipped with this package."""
    text = (
        resources.files("cost_per_correct_inspect")
        .joinpath("prices.json")
        .read_text(encoding="utf-8")
    )
    return json.loads(text)


def snapshot_date() -> str:
    return str(load_snapshot()["snapshot_date"])


def tier_for_model(model: str) -> ModelTier | None:
    """Return the priced tier for an Inspect model name, or None if unpriced.

    Inspect reports models as ``provider/model-id`` (e.g.
    ``groq/openai/gpt-oss-120b``); the snapshot is keyed by the model-id
    portion. An exact key match on the full string is tried first.
    """
    model = str(model)  # Inspect may hand us a ModelName, not a plain str
    models = load_snapshot()["models"]
    candidates = [model]
    if "/" in model:
        candidates.append(model.split("/", 1)[1])
    for candidate in candidates:
        entry = models.get(candidate)
        if entry is not None:
            return ModelTier(
                name=candidate,
                input_per_mtok=float(entry["input_per_mtok"]),
                output_per_mtok=float(entry["output_per_mtok"]),
                capability=0.5,  # capability is unused by this benchmark
            )
    return None


def price_call(model: str, input_tokens: int, output_tokens: int) -> float | None:
    """USD cost of one call, or None if the model is not in the snapshot."""
    tier = tier_for_model(model)
    if tier is None:
        return None
    return tier.call_cost(int(input_tokens), int(output_tokens))
