"""Grader for code generation tasks — extract, execute, compare output."""

from __future__ import annotations

import re

from src.datasets.base_task import BenchmarkTask
from src.graders.base_grader import BaseGrader, GradeResult
from src.graders.sandbox import CodeSandbox

# Match fenced code blocks or indented code
_CODE_BLOCK_RE = re.compile(r"```(?:python)?\s*\n(.*?)```", re.DOTALL)


def extract_code(response_text: str) -> str:
    """Extract Python code from a model response."""
    # Try fenced code blocks first
    matches = _CODE_BLOCK_RE.findall(response_text)
    if matches:
        return "\n".join(matches)
    # Fallback: if the entire response looks like code, use it
    lines = response_text.strip().splitlines()
    code_lines = [l for l in lines if not l.startswith("#") or l.strip().startswith("import")]
    if any(kw in response_text for kw in ("def ", "import ", "print(", "print (")):
        return response_text
    return "\n".join(code_lines)


class CodeGrader(BaseGrader):
    """Grade code generation responses by executing them and comparing output."""

    def __init__(self, timeout: int = 30, memory_mb: int = 256) -> None:
        self._sandbox = CodeSandbox(timeout_seconds=timeout, memory_limit_mb=memory_mb)

    def grade(self, task: BenchmarkTask, response_text: str) -> GradeResult:
        expected_output = task.expected_answer.code_output
        if expected_output is None:
            return GradeResult(score=0.0, passed=False, feedback="No expected code output defined")

        code = extract_code(response_text)
        if not code.strip():
            return GradeResult(score=0.0, passed=False, feedback="No code found in response")

        result = self._sandbox.execute(code)

        if result.timed_out:
            return GradeResult(
                score=0.0, passed=False,
                feedback=f"Code execution timed out",
                details={"stderr": result.stderr},
            )

        if result.return_code != 0:
            return GradeResult(
                score=0.0, passed=False,
                feedback=f"Code execution failed (exit code {result.return_code})",
                details={"stderr": result.stderr, "code": code},
            )

        actual = result.stdout.strip()
        expected = expected_output.strip()

        if actual == expected:
            return GradeResult(score=1.0, passed=True, feedback="Output matches exactly")

        # Partial credit: check if expected output is contained in actual output
        if expected in actual:
            return GradeResult(
                score=0.8, passed=True,
                feedback="Expected output found within actual output",
                details={"actual": actual, "expected": expected},
            )

        return GradeResult(
            score=0.0, passed=False,
            feedback=f"Output mismatch",
            details={"actual": actual, "expected": expected, "code": code},
        )
