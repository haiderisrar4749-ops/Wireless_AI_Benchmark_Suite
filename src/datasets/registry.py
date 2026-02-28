"""Dataset registry — combines hand-crafted and generated tasks."""

from __future__ import annotations

import logging

from src.datasets.base_task import BenchmarkTask, TaskCategory
from src.datasets.loader import load_tasks_from_directory
from src.datasets.generator import generate_all_from_templates

logger = logging.getLogger(__name__)


def load_all_tasks(include_generated: bool = True) -> list[BenchmarkTask]:
    """Load all tasks from hand-crafted JSON files and optionally generated templates."""
    tasks = load_tasks_from_directory()
    logger.info("Loaded %d hand-crafted tasks", len(tasks))

    if include_generated:
        generated = generate_all_from_templates()
        logger.info("Loaded %d generated tasks", len(generated))
        tasks.extend(generated)

    # Deduplicate by task_id
    seen: set[str] = set()
    unique: list[BenchmarkTask] = []
    for t in tasks:
        if t.task_id not in seen:
            seen.add(t.task_id)
            unique.append(t)

    logger.info("Total unique tasks: %d", len(unique))
    return unique


def load_tasks_by_category(
    category: TaskCategory, include_generated: bool = True
) -> list[BenchmarkTask]:
    """Load tasks filtered to a specific category."""
    all_tasks = load_all_tasks(include_generated=include_generated)
    return [t for t in all_tasks if t.category == category]
