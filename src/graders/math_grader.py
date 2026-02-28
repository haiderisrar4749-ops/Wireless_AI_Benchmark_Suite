"""Grader for numeric/mathematical answers."""

from __future__ import annotations

import re

from src.datasets.base_task import BenchmarkTask, ExpectedAnswer
from src.graders.base_grader import BaseGrader, GradeResult

# Pattern to extract numbers (including scientific notation and negatives)
_NUMBER_RE = re.compile(
    r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?",
)


def extract_numbers(text: str) -> list[float]:
    """Extract all numeric values from text."""
    return [float(m) for m in _NUMBER_RE.findall(text)]


def relative_error(expected: float, actual: float) -> float:
    """Compute relative error as a percentage."""
    if expected == 0:
        return 0.0 if actual == 0 else 100.0
    return abs(actual - expected) / abs(expected) * 100


class MathGrader(BaseGrader):
    """Grade responses containing numeric answers."""

    def grade(self, task: BenchmarkTask, response_text: str) -> GradeResult:
        expected = task.expected_answer
        if expected.numeric_value is None:
            return GradeResult(score=0.0, passed=False, feedback="No numeric expected answer")

        return self._grade_numeric(expected, response_text)

    def _grade_numeric(self, expected: ExpectedAnswer, text: str) -> GradeResult:
        numbers = extract_numbers(text)
        if not numbers:
            return GradeResult(score=0.0, passed=False, feedback="No numbers found in response")

        target = expected.numeric_value
        assert target is not None
        tolerance = expected.tolerance_percent

        # Find the number closest to expected
        best_err = min(relative_error(target, n) for n in numbers)
        passed = best_err <= tolerance
        score = max(0.0, 1.0 - best_err / 100.0) if passed else max(0.0, 0.5 - best_err / 200.0)

        return GradeResult(
            score=score,
            passed=passed,
            feedback=f"Expected {target}, best match error {best_err:.2f}% (tol {tolerance}%)",
            details={"expected": target, "best_error_pct": best_err, "numbers_found": numbers},
        )
