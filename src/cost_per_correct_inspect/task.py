"""Cost Per Correct — Inspect AI task definition.

The task set is the published Cost Per Correct v1.0.0 dataset (5 easy-tier
tasks), loaded from Hugging Face **pinned to an explicit revision** so the
suite a reviewer runs is byte-identical to the suite the DOI names:

- Dataset DOI: 10.5281/zenodo.23439614 (CC BY 4.0)
- HF mirror: karmendra8386/cost-per-correct, config "tasks"
- Pinned HF revision: f4cbcc261ebff9ee4e8752e83933f2e829956131

Run protocol (fixed, mirrors the benchmark's own method): one attempt per
task, temperature 0, every completion token counted and billed.
"""

from __future__ import annotations

from inspect_ai import Task, task
from inspect_ai.dataset import FieldSpec, hf_dataset
from inspect_ai.model import GenerateConfig
from inspect_ai.solver import generate

from cost_per_correct_inspect.scorer import cost_per_correct_scorer

HF_DATASET = "karmendra8386/cost-per-correct"
HF_REVISION = "f4cbcc261ebff9ee4e8752e83933f2e829956131"


@task
def cost_per_correct() -> Task:
    """Cost Per Correct v1.0.0 (5 tasks, easy tier) for Inspect AI."""
    dataset = hf_dataset(
        path=HF_DATASET,
        name="tasks",
        split="train",
        revision=HF_REVISION,
        sample_fields=FieldSpec(
            input="prompt",
            target="expected_answer",
            id="id",
            metadata=["grading_pattern", "type", "tier", "kaggle_task_name"],
        ),
    )
    return Task(
        dataset=dataset,
        solver=generate(),
        scorer=cost_per_correct_scorer(),
        config=GenerateConfig(temperature=0.0, max_retries=0),
        name="cost_per_correct",
    )
