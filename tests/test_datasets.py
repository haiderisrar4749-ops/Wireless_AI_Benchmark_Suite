"""Tests for dataset loading and task data model."""

import pytest
from pathlib import Path

from src.datasets.base_task import (
    BenchmarkTask, TaskCategory, TaskType, Difficulty, ExpectedAnswer,
)
from src.datasets.loader import load_tasks_from_directory, load_task_file
from src.config.settings import TASKS_DIR


def test_expected_answer_from_number():
    ea = ExpectedAnswer.from_dict(42.0)
    assert ea.numeric_value == 42.0
    assert ea.raw == 42.0


def test_expected_answer_from_string():
    ea = ExpectedAnswer.from_dict("hello")
    assert ea.keywords == ["hello"]
    assert ea.raw == "hello"


def test_expected_answer_from_dict():
    ea = ExpectedAnswer.from_dict({
        "numeric_value": 3.14,
        "unit": "dB",
        "tolerance_percent": 2,
    })
    assert ea.numeric_value == 3.14
    assert ea.unit == "dB"
    assert ea.tolerance_percent == 2


def test_expected_answer_with_parts():
    ea = ExpectedAnswer.from_dict({
        "parts": [
            {"part_id": "a", "numeric_value": 10},
            {"part_id": "b", "numeric_value": 20},
        ]
    })
    assert len(ea.parts) == 2
    assert ea.parts[0].part_id == "a"
    assert ea.parts[1].numeric_value == 20


def test_benchmark_task_from_dict():
    data = {
        "task_id": "test_001",
        "category": "rf_propagation",
        "task_type": "math_problem",
        "difficulty": "easy",
        "prompt": "Calculate something",
        "expected_answer": {"numeric_value": 42.0, "unit": "dB"},
        "tags": ["test"],
    }
    task = BenchmarkTask.from_dict(data)
    assert task.task_id == "test_001"
    assert task.category == TaskCategory.RF_PROPAGATION
    assert task.task_type == TaskType.MATH_PROBLEM
    assert task.difficulty == Difficulty.EASY
    assert task.expected_answer.numeric_value == 42.0


def test_load_tasks_from_directory():
    tasks = load_tasks_from_directory(TASKS_DIR)
    assert len(tasks) > 0
    for task in tasks:
        assert isinstance(task, BenchmarkTask)
        assert task.task_id
        assert task.prompt


def test_load_task_categories():
    tasks = load_tasks_from_directory(TASKS_DIR)
    categories = {t.category for t in tasks}
    assert TaskCategory.RF_PROPAGATION in categories
    assert TaskCategory.LINK_BUDGET in categories
    assert TaskCategory.MODULATION in categories
    assert TaskCategory.STANDARDS in categories
