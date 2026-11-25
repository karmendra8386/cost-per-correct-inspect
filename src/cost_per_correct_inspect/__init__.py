"""Cost Per Correct for Inspect AI.

A cost-per-correct-answer micro-benchmark: five easy-tier tasks graded by
deterministic regex assertions, with each run priced from its token usage
so the headline metric is USD per correct answer, reported next to
accuracy. Dataset DOI: 10.5281/zenodo.23439614 (CC BY 4.0).
"""

from cost_per_correct_inspect.task import cost_per_correct

__all__ = ["cost_per_correct"]
