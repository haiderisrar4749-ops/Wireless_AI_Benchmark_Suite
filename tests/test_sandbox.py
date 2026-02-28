"""Tests for code sandbox."""

import pytest

from src.graders.sandbox import CodeSandbox


@pytest.fixture
def sandbox():
    return CodeSandbox(timeout_seconds=10, memory_limit_mb=64)


def test_simple_print(sandbox):
    result = sandbox.execute("print('hello')")
    assert result.stdout == "hello"
    assert result.return_code == 0


def test_math_calculation(sandbox):
    result = sandbox.execute("import math; print(round(math.pi, 4))")
    assert result.stdout == "3.1416"


def test_syntax_error(sandbox):
    result = sandbox.execute("print(")
    assert result.return_code != 0


def test_runtime_error(sandbox):
    result = sandbox.execute("raise ValueError('oops')")
    assert result.return_code != 0
    assert "ValueError" in result.stderr


def test_timeout(sandbox):
    sandbox_short = CodeSandbox(timeout_seconds=2)
    result = sandbox_short.execute("import time; time.sleep(10)")
    assert result.timed_out


def test_no_env_leak(sandbox):
    result = sandbox.execute("import os; print(os.environ.get('OPENAI_API_KEY', 'SAFE'))")
    assert result.stdout == "SAFE"


def test_multiline(sandbox):
    code = """
x = 10
y = 20
print(x + y)
"""
    result = sandbox.execute(code)
    assert result.stdout == "30"
