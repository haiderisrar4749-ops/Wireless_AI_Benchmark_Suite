"""Template-based task generator — load and run Python template scripts."""

from __future__ import annotations

import importlib.util
import logging
from pathlib import Path
from typing import Any

from src.config.settings import TEMPLATES_DIR
from src.datasets.base_task import BenchmarkTask

logger = logging.getLogger(__name__)


def load_template_module(path: Path) -> Any:
    """Dynamically import a template Python module."""
    spec = importlib.util.spec_from_file_location(path.stem, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load template: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def generate_from_template(path: Path) -> list[BenchmarkTask]:
    """Run a template module's `generate()` function to produce tasks."""
    module = load_template_module(path)
    if not hasattr(module, "generate"):
        raise AttributeError(f"Template {path} must define a generate() function")
    raw_tasks = module.generate()
    tasks = []
    for data in raw_tasks:
        tasks.append(BenchmarkTask.from_dict(data))
    return tasks


def generate_all_from_templates(directory: Path | None = None) -> list[BenchmarkTask]:
    """Run all template files and collect generated tasks."""
    directory = directory or TEMPLATES_DIR
    if not directory.is_dir():
        logger.warning("Templates directory not found: %s", directory)
        return []

    tasks: list[BenchmarkTask] = []
    for path in sorted(directory.glob("*_template.py")):
        try:
            generated = generate_from_template(path)
            logger.info("Generated %d tasks from %s", len(generated), path.name)
            tasks.extend(generated)
        except Exception:
            logger.exception("Failed to generate from template %s", path)
    return tasks
