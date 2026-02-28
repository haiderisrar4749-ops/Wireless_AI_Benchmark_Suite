"""Abstract base grader and grading result."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

from src.datasets.base_task import BenchmarkTask


@dataclass
class GradeResult:
    """Result of grading a model response."""
    score: float  # 0.0 to 1.0
    passed: bool
    feedback: str = ""
    details: dict[str, Any] = field(default_factory=dict)


class BaseGrader(ABC):
    """Abstract grader interface."""

    @abstractmethod
    def grade(self, task: BenchmarkTask, response_text: str) -> GradeResult:
        """Grade a model's response against the expected answer."""
