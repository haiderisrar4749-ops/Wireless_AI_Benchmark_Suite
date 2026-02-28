"""Result dataclasses for evaluation pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from src.datasets.base_task import TaskCategory


@dataclass
class TaskResult:
    """Result of evaluating a single task with a single model."""
    task_id: str
    model_name: str
    category: str
    task_type: str
    difficulty: str
    score: float
    passed: bool
    feedback: str
    response_text: str
    latency_seconds: float
    prompt_tokens: int = 0
    completion_tokens: int = 0
    details: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "task_id": self.task_id,
            "model_name": self.model_name,
            "category": self.category,
            "task_type": self.task_type,
            "difficulty": self.difficulty,
            "score": self.score,
            "passed": self.passed,
            "feedback": self.feedback,
            "response_text": self.response_text,
            "latency_seconds": self.latency_seconds,
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
        }


@dataclass
class ModelReport:
    """Aggregated report for one model across all tasks."""
    model_name: str
    total_tasks: int = 0
    passed_tasks: int = 0
    average_score: float = 0.0
    average_latency: float = 0.0
    scores_by_category: dict[str, float] = field(default_factory=dict)
    scores_by_difficulty: dict[str, float] = field(default_factory=dict)
    task_results: list[TaskResult] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "model_name": self.model_name,
            "total_tasks": self.total_tasks,
            "passed_tasks": self.passed_tasks,
            "average_score": self.average_score,
            "average_latency": self.average_latency,
            "scores_by_category": self.scores_by_category,
            "scores_by_difficulty": self.scores_by_difficulty,
            "task_results": [r.to_dict() for r in self.task_results],
        }


@dataclass
class BenchmarkReport:
    """Full benchmark evaluation report."""
    run_id: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    model_reports: list[ModelReport] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "timestamp": self.timestamp,
            "model_reports": [r.to_dict() for r in self.model_reports],
        }
