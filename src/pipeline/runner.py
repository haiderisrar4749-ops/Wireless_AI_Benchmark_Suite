"""Async evaluation runner — orchestrates model calls and grading."""

from __future__ import annotations

import asyncio
import logging
import uuid
from collections import defaultdict

from src.datasets.base_task import BenchmarkTask
from src.graders.registry import get_grader
from src.models.base_adapter import ModelAdapter
from src.pipeline.result import BenchmarkReport, ModelReport, TaskResult
from src.utils.async_helpers import RateLimiter

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "You are an expert wireless communications engineer. "
    "Provide precise, technically accurate answers. "
    "For math problems, show your work and clearly state the final numeric answer. "
    "For code generation, provide complete, runnable Python code. "
    "For text questions, be thorough and use standard technical terminology."
)


class EvaluationRunner:
    """Run benchmark evaluations across models and tasks."""

    def __init__(self, max_concurrent: int = 5) -> None:
        self._rate_limiter = RateLimiter(max_concurrent)

    async def evaluate_task(
        self, model: ModelAdapter, task: BenchmarkTask
    ) -> TaskResult:
        """Evaluate a single task with a single model."""
        async with self._rate_limiter:
            try:
                response = await model.generate(task.prompt, system_prompt=SYSTEM_PROMPT)
            except Exception as exc:
                logger.error("Model %s failed on task %s: %s", model.name, task.task_id, exc)
                return TaskResult(
                    task_id=task.task_id,
                    model_name=model.name,
                    category=task.category.value,
                    task_type=task.task_type.value,
                    difficulty=task.difficulty.value,
                    score=0.0,
                    passed=False,
                    feedback=f"Model error: {exc}",
                    response_text="",
                    latency_seconds=0.0,
                )

        grader = get_grader(task.task_type)
        grade = grader.grade(task, response.text)

        return TaskResult(
            task_id=task.task_id,
            model_name=model.name,
            category=task.category.value,
            task_type=task.task_type.value,
            difficulty=task.difficulty.value,
            score=grade.score,
            passed=grade.passed,
            feedback=grade.feedback,
            response_text=response.text,
            latency_seconds=response.latency_seconds,
            prompt_tokens=response.prompt_tokens,
            completion_tokens=response.completion_tokens,
            details=grade.details,
        )

    async def _probe_model(self, model: ModelAdapter) -> bool:
        """Quick probe to verify the model API key works before running all tasks."""
        try:
            await model.generate("Reply with OK.", system_prompt="")
            return True
        except Exception as exc:
            logger.error("Model %s probe failed — skipping: %s", model.name, exc)
            return False

    async def evaluate_model(
        self, model: ModelAdapter, tasks: list[BenchmarkTask]
    ) -> ModelReport:
        """Evaluate all tasks for a single model."""
        logger.info("Evaluating model %s on %d tasks", model.name, len(tasks))

        # Probe first to avoid wasting time on bad keys
        if not await self._probe_model(model):
            return ModelReport(
                model_name=model.name,
                total_tasks=len(tasks),
                passed_tasks=0,
                average_score=0.0,
                average_latency=0.0,
                task_results=[
                    TaskResult(
                        task_id=t.task_id, model_name=model.name,
                        category=t.category.value, task_type=t.task_type.value,
                        difficulty=t.difficulty.value, score=0.0, passed=False,
                        feedback="Skipped: model probe failed (check API key)",
                        response_text="", latency_seconds=0.0,
                    )
                    for t in tasks
                ],
            )

        coros = [self.evaluate_task(model, task) for task in tasks]
        results = await asyncio.gather(*coros)

        # Aggregate
        cat_scores: dict[str, list[float]] = defaultdict(list)
        diff_scores: dict[str, list[float]] = defaultdict(list)
        total_latency = 0.0

        for r in results:
            cat_scores[r.category].append(r.score)
            diff_scores[r.difficulty].append(r.score)
            total_latency += r.latency_seconds

        report = ModelReport(
            model_name=model.name,
            total_tasks=len(results),
            passed_tasks=sum(1 for r in results if r.passed),
            average_score=sum(r.score for r in results) / len(results) if results else 0,
            average_latency=total_latency / len(results) if results else 0,
            scores_by_category={k: sum(v) / len(v) for k, v in cat_scores.items()},
            scores_by_difficulty={k: sum(v) / len(v) for k, v in diff_scores.items()},
            task_results=list(results),
        )
        logger.info(
            "Model %s: %d/%d passed, avg score %.2f",
            model.name, report.passed_tasks, report.total_tasks, report.average_score,
        )
        return report

    async def run(
        self, models: list[ModelAdapter], tasks: list[BenchmarkTask]
    ) -> BenchmarkReport:
        """Run full benchmark evaluation across all models and tasks."""
        run_id = uuid.uuid4().hex[:12]
        logger.info("Starting benchmark run %s: %d models x %d tasks", run_id, len(models), len(tasks))

        reports = []
        for model in models:
            try:
                report = await self.evaluate_model(model, tasks)
                reports.append(report)
            finally:
                await model.close()

        return BenchmarkReport(run_id=run_id, model_reports=reports)
