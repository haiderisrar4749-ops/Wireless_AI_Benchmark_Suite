"""Load and validate benchmark tasks from JSON files."""

from __future__ import annotations

import json
import logging
from pathlib import Path

from src.config.schemas import validate_task
from src.config.settings import TASKS_DIR
from src.datasets.base_task import BenchmarkTask, TaskCategory

logger = logging.getLogger(__name__)


def load_task_file(path: Path) -> BenchmarkTask:
    """Load and validate a single task JSON file."""
    data = json.loads(path.read_text())
    validate_task(data)
    return BenchmarkTask.from_dict(data)


def load_tasks_from_directory(directory: Path | None = None) -> list[BenchmarkTask]:
    """Load all tasks from a directory tree recursively."""
    directory = directory or TASKS_DIR
    tasks: list[BenchmarkTask] = []
    for path in sorted(directory.rglob("*.json")):
        try:
            tasks.append(load_task_file(path))
        except Exception:
            logger.exception("Failed to load task from %s", path)
    return tasks


def load_tasks_by_category(
    category: TaskCategory, directory: Path | None = None
) -> list[BenchmarkTask]:
    """Load tasks filtered to a specific category."""
    directory = directory or TASKS_DIR
    cat_dir = directory / category.value
    if not cat_dir.is_dir():
        return []
    return load_tasks_from_directory(cat_dir)
