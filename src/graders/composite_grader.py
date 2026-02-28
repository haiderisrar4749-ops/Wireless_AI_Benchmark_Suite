"""Composite grader for multi-part tasks."""

from __future__ import annotations

from src.datasets.base_task import BenchmarkTask, ExpectedAnswer, TaskType
from src.graders.base_grader import BaseGrader, GradeResult
from src.graders.math_grader import MathGrader
from src.graders.text_grader import TextGrader
from src.graders.code_grader import CodeGrader


class CompositeGrader(BaseGrader):
    """Grade multi-part tasks by delegating each part to the appropriate grader."""

    def __init__(self) -> None:
        self._math = MathGrader()
        self._text = TextGrader()
        self._code = CodeGrader()

    def grade(self, task: BenchmarkTask, response_text: str) -> GradeResult:
        parts = task.expected_answer.parts
        if not parts:
            return GradeResult(score=0.0, passed=False, feedback="No parts in expected answer")

        part_results: list[dict] = []
        total_score = 0.0

        for part in parts:
            # Create a temporary task for each part
            part_task = BenchmarkTask(
                task_id=f"{task.task_id}_part_{part.part_id or '?'}",
                category=task.category,
                task_type=self._infer_part_type(part),
                difficulty=task.difficulty,
                prompt=task.prompt,
                expected_answer=part,
            )
            grader = self._select_grader(part)
            result = grader.grade(part_task, response_text)
            part_results.append({
                "part_id": part.part_id,
                "score": result.score,
                "passed": result.passed,
                "feedback": result.feedback,
            })
            total_score += result.score

        avg_score = total_score / len(parts)
        all_passed = all(p["passed"] for p in part_results)

        return GradeResult(
            score=avg_score,
            passed=all_passed,
            feedback=f"Multi-part: {sum(1 for p in part_results if p['passed'])}/{len(parts)} parts passed",
            details={"parts": part_results},
        )

    def _select_grader(self, part: ExpectedAnswer) -> BaseGrader:
        if part.code_output is not None:
            return self._code
        if part.numeric_value is not None:
            return self._math
        if part.keywords:
            return self._text
        return self._math

    def _infer_part_type(self, part: ExpectedAnswer) -> TaskType:
        if part.code_output is not None:
            return TaskType.CODE_GENERATION
        if part.numeric_value is not None:
            return TaskType.MATH_PROBLEM
        return TaskType.TEXT_QA
