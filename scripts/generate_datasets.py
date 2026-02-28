#!/usr/bin/env python3
"""CLI entry point: generate parameterized benchmark tasks from templates."""

from __future__ import annotations

import json
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config.settings import TASKS_DIR
from src.datasets.generator import generate_all_from_templates
from src.datasets.registry import load_all_tasks

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


def main() -> None:
    # Generate from templates
    generated = generate_all_from_templates()
    logger.info("Generated %d tasks from templates", len(generated))

    # Save generated tasks to a directory
    gen_dir = TASKS_DIR / "generated"
    gen_dir.mkdir(parents=True, exist_ok=True)

    for task in generated:
        data = {
            "task_id": task.task_id,
            "category": task.category.value,
            "task_type": task.task_type.value,
            "difficulty": task.difficulty.value,
            "prompt": task.prompt,
            "expected_answer": _answer_to_dict(task.expected_answer),
            "tags": task.tags,
        }
        path = gen_dir / f"{task.task_id}.json"
        path.write_text(json.dumps(data, indent=2))

    logger.info("Saved %d generated tasks to %s", len(generated), gen_dir)

    # Report total
    all_tasks = load_all_tasks(include_generated=False)
    logger.info("Total hand-crafted: %d, generated: %d, combined: %d",
                len(all_tasks), len(generated), len(all_tasks) + len(generated))


def _answer_to_dict(answer) -> dict:
    d = {}
    if answer.numeric_value is not None:
        d["numeric_value"] = answer.numeric_value
    if answer.unit:
        d["unit"] = answer.unit
    if answer.tolerance_percent != 5.0:
        d["tolerance_percent"] = answer.tolerance_percent
    if answer.code_output:
        d["code_output"] = answer.code_output
    if answer.keywords:
        d["keywords"] = answer.keywords
    return d


if __name__ == "__main__":
    main()
