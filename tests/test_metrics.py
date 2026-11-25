"""Unit tests for the cost-per-correct metric math and pricing honesty rules.

Run: python -m pytest tests/ -q
"""

import math
from types import SimpleNamespace

from inspect_ai.scorer import CORRECT, INCORRECT, Score

from cost_per_correct_inspect.pricing import price_call, tier_for_model
from cost_per_correct_inspect.scorer import cost_per_correct


def _sample(value, cost, priced=True):
    return SimpleNamespace(
        score=Score(value=value, metadata={"cost_usd": cost, "priced": priced})
    )


def _aggregate(samples):
    return cost_per_correct()(samples)


def test_metric_total_spend_includes_wrong_answers():
    # 3 correct, 1 wrong; spend on the wrong answer counts toward the total.
    samples = [
        _sample(CORRECT, 0.30),
        _sample(CORRECT, 0.30),
        _sample(CORRECT, 0.30),
        _sample(INCORRECT, 0.10),
    ]
    result = _aggregate(samples)
    assert result["n_correct"] == 3
    assert math.isclose(result["total_cost_usd"], 1.00)
    assert math.isclose(result["cost_per_correct_usd"], 1.00 / 3)


def test_metric_zero_correct_is_undefined_not_zero():
    result = _aggregate([_sample(INCORRECT, 0.50), _sample(INCORRECT, 0.50)])
    assert result["n_correct"] == 0
    assert math.isnan(result["cost_per_correct_usd"])


def test_metric_any_unpriced_sample_makes_run_unpriced():
    # A run is priced or it is not: one unpriced sample -> cost per correct
    # is undefined (NaN), never a partial-spend figure and never $0.
    samples = [
        _sample(CORRECT, None, priced=False),
        _sample(CORRECT, 0.20),
    ]
    result = _aggregate(samples)
    assert result["n_priced"] == 1
    assert result["n_unpriced"] == 1
    assert math.isclose(result["total_cost_usd"], 0.20)
    assert math.isnan(result["cost_per_correct_usd"])


def test_metric_fully_unpriced_run_is_not_zero_cost():
    result = _aggregate([_sample(CORRECT, None, priced=False)] * 5)
    assert result["n_correct"] == 5
    assert math.isnan(result["cost_per_correct_usd"])


def test_metric_counts_numeric_score_values():
    # The eval pipeline may hand metrics reduced numeric values (1.0/0.0)
    # instead of "C"/"I" — counting must be identical either way.
    samples = [
        SimpleNamespace(score=Score(value=1.0, metadata={"cost_usd": 0.30, "priced": True})),
        SimpleNamespace(score=Score(value=0.0, metadata={"cost_usd": 0.10, "priced": True})),
    ]
    result = _aggregate(samples)
    assert result["n_correct"] == 1
    assert math.isclose(result["cost_per_correct_usd"], 0.40)


def test_pricing_known_model_uses_snapshot_rates():
    # groq/openai/gpt-oss-120b at $0.15 in / $0.60 out per Mtok (2026-10-31).
    cost = price_call("groq/openai/gpt-oss-120b", 1_000_000, 1_000_000)
    assert cost is not None and math.isclose(cost, 0.75)


def test_pricing_unknown_model_is_none_never_placeholder():
    assert tier_for_model("openai/not-a-real-model") is None
    assert price_call("openai/not-a-real-model", 1000, 1000) is None
