"""Grader for text/keyword-based answers."""

from __future__ import annotations

from src.datasets.base_task import BenchmarkTask
from src.graders.base_grader import BaseGrader, GradeResult


class TextGrader(BaseGrader):
    """Grade responses by keyword coverage."""

    def grade(self, task: BenchmarkTask, response_text: str) -> GradeResult:
        keywords = task.expected_answer.keywords
        if not keywords:
            return GradeResult(score=0.0, passed=False, feedback="No keywords defined")

        response_lower = response_text.lower()
        found = [kw for kw in keywords if kw.lower() in response_lower]
        coverage = len(found) / len(keywords)

        # Require at least 60% keyword coverage to pass
        passed = coverage >= 0.6
        return GradeResult(
            score=coverage,
            passed=passed,
            feedback=f"Keyword coverage: {len(found)}/{len(keywords)} ({coverage:.0%})",
            details={"found": found, "missing": [k for k in keywords if k not in found]},
        )
