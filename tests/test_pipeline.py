"""Tests for pipeline result dataclasses and aggregation."""

import json
import tempfile
from pathlib import Path

import pytest

from src.pipeline.result import TaskResult, ModelReport, BenchmarkReport
from src.pipeline.aggregator import save_report, load_report, build_leaderboard


def _make_task_result(**kwargs):
    defaults = {
        "task_id": "t1",
        "model_name": "test/model",
        "category": "rf_propagation",
        "task_type": "math_problem",
        "difficulty": "easy",
        "score": 0.9,
        "passed": True,
        "feedback": "ok",
        "response_text": "42",
        "latency_seconds": 1.0,
    }
    defaults.update(kwargs)
    return TaskResult(**defaults)


def test_task_result_to_dict():
    tr = _make_task_result()
    d = tr.to_dict()
    assert d["task_id"] == "t1"
    assert d["score"] == 0.9


def test_model_report():
    tr1 = _make_task_result(task_id="t1", score=1.0, passed=True)
    tr2 = _make_task_result(task_id="t2", score=0.5, passed=False)
    mr = ModelReport(
        model_name="test/model",
        total_tasks=2,
        passed_tasks=1,
        average_score=0.75,
        average_latency=1.0,
        task_results=[tr1, tr2],
    )
    d = mr.to_dict()
    assert d["total_tasks"] == 2
    assert len(d["task_results"]) == 2


def test_benchmark_report_roundtrip():
    tr = _make_task_result()
    mr = ModelReport(
        model_name="test/model",
        total_tasks=1,
        passed_tasks=1,
        average_score=0.9,
        average_latency=1.0,
        task_results=[tr],
    )
    report = BenchmarkReport(run_id="abc123", model_reports=[mr])

    with tempfile.TemporaryDirectory() as tmpdir:
        path = save_report(report, Path(tmpdir))
        loaded = load_report(path)

    assert loaded["run_id"] == "abc123"
    assert len(loaded["model_reports"]) == 1
    assert loaded["model_reports"][0]["average_score"] == 0.9


def test_build_leaderboard():
    report_data = {
        "run_id": "test1",
        "timestamp": "2025-01-01T00:00:00",
        "model_reports": [
            {
                "model_name": "model_a",
                "total_tasks": 10,
                "passed_tasks": 8,
                "average_score": 0.85,
                "average_latency": 2.0,
                "scores_by_category": {"rf_propagation": 0.9, "link_budget": 0.8},
                "scores_by_difficulty": {"easy": 1.0, "medium": 0.7},
                "task_results": [],
            },
            {
                "model_name": "model_b",
                "total_tasks": 10,
                "passed_tasks": 6,
                "average_score": 0.65,
                "average_latency": 1.5,
                "scores_by_category": {"rf_propagation": 0.7, "link_budget": 0.6},
                "scores_by_difficulty": {"easy": 0.8, "medium": 0.5},
                "task_results": [],
            },
        ],
    }
    df = build_leaderboard([report_data])
    assert len(df) == 2
    assert df.iloc[0]["model"] == "model_a"  # higher score first
    assert df.iloc[0]["avg_score"] == 0.85
