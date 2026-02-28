"""Grader registry — auto-resolve grader from task type."""

from __future__ import annotations

from src.datasets.base_task import TaskType
from src.graders.base_grader import BaseGrader
from src.graders.math_grader import MathGrader
from src.graders.text_grader import TextGrader
from src.graders.code_grader import CodeGrader
from src.graders.composite_grader import CompositeGrader

_GRADER_MAP: dict[TaskType, BaseGrader] = {
    TaskType.MATH_PROBLEM: MathGrader(),
    TaskType.CODE_GENERATION: CodeGrader(),
    TaskType.TEXT_QA: TextGrader(),
    TaskType.MULTI_PART: CompositeGrader(),
}


def get_grader(task_type: TaskType) -> BaseGrader:
    """Return the appropriate grader for a task type."""
    grader = _GRADER_MAP.get(task_type)
    if grader is None:
        raise ValueError(f"No grader registered for task type: {task_type}")
    return grader
