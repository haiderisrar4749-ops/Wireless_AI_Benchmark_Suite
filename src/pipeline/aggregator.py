"""Save, load, and aggregate benchmark reports."""

from __future__ import annotations

import json
import logging
from pathlib import Path

import pandas as pd

from src.config.settings import RESULTS_DIR
from src.pipeline.result import BenchmarkReport

logger = logging.getLogger(__name__)


def save_report(report: BenchmarkReport, directory: Path | None = None) -> Path:
    """Save a benchmark report to JSON."""
    directory = directory or RESULTS_DIR
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"report_{report.run_id}.json"
    path.write_text(json.dumps(report.to_dict(), indent=2))
    logger.info("Report saved to %s", path)
    return path


def load_report(path: Path) -> dict:
    """Load a benchmark report from JSON."""
    return json.loads(path.read_text())


def load_all_reports(directory: Path | None = None) -> list[dict]:
    """Load all reports from the results directory."""
    directory = directory or RESULTS_DIR
    if not directory.is_dir():
        return []
    reports = []
    for path in sorted(directory.glob("report_*.json")):
        try:
            reports.append(load_report(path))
        except Exception:
            logger.exception("Failed to load report %s", path)
    return reports


def build_leaderboard(reports: list[dict]) -> pd.DataFrame:
    """Build a leaderboard DataFrame from reports."""
    rows = []
    for report in reports:
        for model_report in report.get("model_reports", []):
            rows.append({
                "run_id": report["run_id"],
                "timestamp": report["timestamp"],
                "model": model_report["model_name"],
                "total_tasks": model_report["total_tasks"],
                "passed": model_report["passed_tasks"],
                "avg_score": model_report["average_score"],
                "avg_latency": model_report["average_latency"],
                "pass_rate": (
                    model_report["passed_tasks"] / model_report["total_tasks"]
                    if model_report["total_tasks"] > 0
                    else 0
                ),
                **{
                    f"cat_{k}": v
                    for k, v in model_report.get("scores_by_category", {}).items()
                },
                **{
                    f"diff_{k}": v
                    for k, v in model_report.get("scores_by_difficulty", {}).items()
                },
            })
    if not rows:
        return pd.DataFrame()
    df = pd.DataFrame(rows)
    return df.sort_values("avg_score", ascending=False).reset_index(drop=True)


def get_task_results_df(reports: list[dict]) -> pd.DataFrame:
    """Flatten all task results into a DataFrame."""
    rows = []
    for report in reports:
        for model_report in report.get("model_reports", []):
            for tr in model_report.get("task_results", []):
                rows.append({
                    "run_id": report["run_id"],
                    **tr,
                })
    return pd.DataFrame(rows) if rows else pd.DataFrame()
