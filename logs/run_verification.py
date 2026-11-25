"""Produce the verification logs in this directory.

Uses Inspect AI's built-in ``mockllm`` test double with scripted outputs
and synthetic token usage. These logs prove the eval runs end-to-end and
the scorer behaves as documented — they are NOT model results.

    python logs/run_verification.py
"""

from inspect_ai import eval as inspect_eval
from inspect_ai.model import (
    ChatCompletionChoice,
    ChatMessageAssistant,
    ModelOutput,
    ModelUsage,
)

from cost_per_correct_inspect.task import cost_per_correct


def _outputs(texts: list[str]) -> list[ModelOutput]:
    return [
        ModelOutput(
            model="mockllm/model",
            choices=[
                ChatCompletionChoice(
                    message=ChatMessageAssistant(content=text),
                    stop_reason="stop",
                )
            ],
            usage=ModelUsage(input_tokens=42, output_tokens=6, total_tokens=48),
        )
        for text in texts
    ]


def _run(texts: list[str], dest_name: str) -> None:
    import glob
    import os
    import shutil
    import tempfile

    tmp = tempfile.mkdtemp(prefix="cpc-verify-")
    try:
        inspect_eval(
            cost_per_correct(),
            model="mockllm/model",
            model_args={"custom_outputs": _outputs(texts)},
            log_dir=tmp,
        )
        produced = glob.glob(os.path.join(tmp, "*.eval"))
        assert len(produced) == 1, produced
        dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), dest_name)
        shutil.copyfile(produced[0], dest)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main() -> None:
    _run(["1898", "2019", "negative", "43200", "330"], "verify_all_correct.eval")
    _run(["1898", "2019", "positive", "43200", "300"], "verify_mixed.eval")


if __name__ == "__main__":
    main()
