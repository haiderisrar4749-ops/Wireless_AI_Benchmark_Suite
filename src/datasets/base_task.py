"""Core data model for benchmark tasks."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class TaskCategory(str, Enum):
    RF_PROPAGATION = "rf_propagation"
    LINK_BUDGET = "link_budget"
    MODULATION = "modulation"
    STANDARDS = "standards"


class TaskType(str, Enum):
    MATH_PROBLEM = "math_problem"
    CODE_GENERATION = "code_generation"
    TEXT_QA = "text_qa"
    MULTI_PART = "multi_part"


class Difficulty(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


@dataclass
class ExpectedAnswer:
    """Structured expected answer for a benchmark task."""
    numeric_value: float | None = None
    unit: str | None = None
    tolerance_percent: float = 5.0
    code_output: str | None = None
    keywords: list[str] = field(default_factory=list)
    parts: list[ExpectedAnswer] = field(default_factory=list)
    part_id: str | None = None
    raw: Any = None  # original value if string/number shorthand

    @classmethod
    def from_dict(cls, data: Any) -> ExpectedAnswer:
        if isinstance(data, (int, float)):
            return cls(numeric_value=float(data), raw=data)
        if isinstance(data, str):
            return cls(keywords=[data], raw=data)
        if isinstance(data, dict):
            parts = [cls.from_dict(p) for p in data.get("parts", [])]
            return cls(
                numeric_value=data.get("numeric_value"),
                unit=data.get("unit"),
                tolerance_percent=data.get("tolerance_percent", 5.0),
                code_output=data.get("code_output"),
                keywords=data.get("keywords", []),
                parts=parts,
                part_id=data.get("part_id"),
            )
        raise ValueError(f"Cannot parse expected answer from {type(data)}")


@dataclass
class BenchmarkTask:
    """A single benchmark evaluation task."""
    task_id: str
    category: TaskCategory
    task_type: TaskType
    difficulty: Difficulty
    prompt: str
    expected_answer: ExpectedAnswer
    context: str = ""
    tags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict) -> BenchmarkTask:
        return cls(
            task_id=data["task_id"],
            category=TaskCategory(data["category"]),
            task_type=TaskType(data["task_type"]),
            difficulty=Difficulty(data["difficulty"]),
            prompt=data["prompt"],
            expected_answer=ExpectedAnswer.from_dict(data["expected_answer"]),
            context=data.get("context", ""),
            tags=data.get("tags", []),
            metadata=data.get("metadata", {}),
        )
