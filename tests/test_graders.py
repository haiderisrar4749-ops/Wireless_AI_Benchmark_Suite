"""Tests for grading system."""

import pytest

from src.datasets.base_task import (
    BenchmarkTask, TaskCategory, TaskType, Difficulty, ExpectedAnswer,
)
from src.graders.math_grader import MathGrader, extract_numbers, relative_error
from src.graders.text_grader import TextGrader
from src.graders.code_grader import CodeGrader, extract_code
from src.graders.composite_grader import CompositeGrader
from src.graders.registry import get_grader


def _make_task(task_type, expected_answer):
    return BenchmarkTask(
        task_id="test",
        category=TaskCategory.RF_PROPAGATION,
        task_type=task_type,
        difficulty=Difficulty.EASY,
        prompt="test prompt",
        expected_answer=expected_answer,
    )


class TestMathGrader:
    def test_exact_match(self):
        task = _make_task(TaskType.MATH_PROBLEM, ExpectedAnswer(numeric_value=80.0, tolerance_percent=5))
        result = MathGrader().grade(task, "The answer is 80.0 dB")
        assert result.passed
        assert result.score == pytest.approx(1.0)

    def test_within_tolerance(self):
        task = _make_task(TaskType.MATH_PROBLEM, ExpectedAnswer(numeric_value=100.0, tolerance_percent=5))
        result = MathGrader().grade(task, "I calculated 103.5")
        assert result.passed

    def test_outside_tolerance(self):
        task = _make_task(TaskType.MATH_PROBLEM, ExpectedAnswer(numeric_value=100.0, tolerance_percent=2))
        result = MathGrader().grade(task, "The result is 150")
        assert not result.passed

    def test_no_numbers(self):
        task = _make_task(TaskType.MATH_PROBLEM, ExpectedAnswer(numeric_value=42.0))
        result = MathGrader().grade(task, "I don't know")
        assert not result.passed

    def test_scientific_notation(self):
        task = _make_task(TaskType.MATH_PROBLEM, ExpectedAnswer(numeric_value=3.87e-6, tolerance_percent=10))
        result = MathGrader().grade(task, "BER = 3.87e-06")
        assert result.passed


class TestExtractNumbers:
    def test_basic(self):
        assert extract_numbers("42.5 dB") == [42.5]

    def test_multiple(self):
        assert extract_numbers("gain is 10 dBi, loss is 3.5 dB") == [10, 3.5]

    def test_negative(self):
        assert extract_numbers("-96.0 dBm") == [-96.0]

    def test_scientific(self):
        nums = extract_numbers("3.87e-06")
        assert len(nums) == 1
        assert nums[0] == pytest.approx(3.87e-6)


class TestTextGrader:
    def test_full_coverage(self):
        task = _make_task(TaskType.TEXT_QA, ExpectedAnswer(keywords=["hello", "world"]))
        result = TextGrader().grade(task, "Hello beautiful world!")
        assert result.passed
        assert result.score == pytest.approx(1.0)

    def test_partial_coverage(self):
        task = _make_task(TaskType.TEXT_QA, ExpectedAnswer(keywords=["a", "b", "c", "d", "e"]))
        result = TextGrader().grade(task, "has a, b, c in it")
        assert result.passed  # 3/5 = 60% >= 60%

    def test_no_coverage(self):
        task = _make_task(TaskType.TEXT_QA, ExpectedAnswer(keywords=["alpha", "beta"]))
        result = TextGrader().grade(task, "nothing relevant here")
        assert not result.passed


class TestCodeGrader:
    def test_correct_output(self):
        task = _make_task(TaskType.CODE_GENERATION, ExpectedAnswer(code_output="42"))
        result = CodeGrader().grade(task, '```python\nprint(42)\n```')
        assert result.passed
        assert result.score == 1.0

    def test_wrong_output(self):
        task = _make_task(TaskType.CODE_GENERATION, ExpectedAnswer(code_output="42"))
        result = CodeGrader().grade(task, '```python\nprint(99)\n```')
        assert not result.passed

    def test_syntax_error(self):
        task = _make_task(TaskType.CODE_GENERATION, ExpectedAnswer(code_output="42"))
        result = CodeGrader().grade(task, '```python\nprint(]\n```')
        assert not result.passed


class TestExtractCode:
    def test_fenced_block(self):
        code = extract_code("Here:\n```python\nprint(1)\n```\nDone")
        assert "print(1)" in code

    def test_no_fence(self):
        code = extract_code("import math\nprint(math.pi)")
        assert "import math" in code


class TestGraderRegistry:
    def test_math(self):
        assert isinstance(get_grader(TaskType.MATH_PROBLEM), MathGrader)

    def test_code(self):
        assert isinstance(get_grader(TaskType.CODE_GENERATION), CodeGrader)

    def test_text(self):
        assert isinstance(get_grader(TaskType.TEXT_QA), TextGrader)

    def test_multi(self):
        assert isinstance(get_grader(TaskType.MULTI_PART), CompositeGrader)
