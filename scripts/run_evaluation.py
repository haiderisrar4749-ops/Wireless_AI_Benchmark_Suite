#!/usr/bin/env python3
"""CLI entry point: run benchmark evaluation."""

from __future__ import annotations

import argparse
import asyncio
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config.settings import load_settings
from src.datasets.loader import load_tasks_from_directory
from src.models.base_adapter import ModelConfig
from src.models.registry import create_adapter
from src.pipeline.aggregator import save_report
from src.pipeline.runner import EvaluationRunner

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

# Default model configurations
DEFAULT_MODELS = [
    ModelConfig(provider="openai", model_id="gpt-4o", api_key=""),
    ModelConfig(provider="anthropic", model_id="claude-sonnet-4-20250514", api_key=""),
    ModelConfig(provider="google", model_id="gemini-2.0-flash", api_key=""),
]


def build_model_configs(settings) -> list[ModelConfig]:
    """Build model configs from settings, only including models with API keys."""
    configs = []
    if settings.providers.openai_api_key:
        key = settings.providers.openai_api_key.strip().strip("\"'")
        logger.info("OpenAI key loaded: %s...%s (%d chars)", key[:5], key[-4:], len(key))
        configs.append(ModelConfig(
            provider="openai", model_id="gpt-4o",
            api_key=key,
        ))
    if settings.providers.anthropic_api_key:
        key = settings.providers.anthropic_api_key.strip().strip("\"'")
        logger.info("Anthropic key loaded: %s...%s (%d chars)", key[:6], key[-4:], len(key))
        configs.append(ModelConfig(
            provider="anthropic", model_id="claude-sonnet-4-20250514",
            api_key=key,
        ))
    if settings.providers.google_api_key:
        key = settings.providers.google_api_key.strip().strip("\"'")
        logger.info("Google key loaded: %s...%s (%d chars)", key[:4], key[-4:], len(key))
        configs.append(ModelConfig(
            provider="google", model_id="gemini-2.0-flash",
            api_key=key,
        ))
    if settings.providers.huggingface_api_token:
        key = settings.providers.huggingface_api_token.strip().strip("\"'")
        logger.info("HuggingFace key loaded: %s...%s (%d chars)", key[:5], key[-4:], len(key))
        configs.append(ModelConfig(
            provider="huggingface", model_id="mistralai/Mistral-7B-Instruct-v0.2",
            api_key=key,
        ))
    return configs


async def main(args: argparse.Namespace) -> None:
    settings = load_settings()
    tasks = load_tasks_from_directory()

    if args.category:
        tasks = [t for t in tasks if t.category.value == args.category]
    if args.max_tasks:
        tasks = tasks[: args.max_tasks]

    if not tasks:
        logger.error("No tasks found. Check data/tasks/ directory.")
        sys.exit(1)

    logger.info("Loaded %d tasks", len(tasks))

    model_configs = build_model_configs(settings)
    if not model_configs:
        logger.error("No API keys configured. Copy .env.example to .env and set your keys.")
        sys.exit(1)

    adapters = [create_adapter(cfg) for cfg in model_configs]
    logger.info("Using models: %s", [a.name for a in adapters])

    runner = EvaluationRunner(max_concurrent=settings.evaluation.max_concurrent_requests)
    report = await runner.run(adapters, tasks)

    path = save_report(report)
    logger.info("Evaluation complete. Report: %s", path)


if __name__ == "__main__":
    import warnings
    # Suppress SSL cleanup noise on Python 3.10 — harmless, caused by
    # event loop closing before HTTP clients finish teardown.
    warnings.filterwarnings("ignore", message=".*Event loop is closed.*")

    # Also silence the asyncio error logger for this specific case
    _orig_handler = logging.getLogger("asyncio").handlers
    logging.getLogger("asyncio").setLevel(logging.CRITICAL)

    parser = argparse.ArgumentParser(description="Run wireless AI benchmark evaluation")
    parser.add_argument("--category", choices=["rf_propagation", "link_budget", "modulation", "standards"])
    parser.add_argument("--max-tasks", type=int, help="Limit number of tasks")
    args = parser.parse_args()

    loop = asyncio.new_event_loop()
    try:
        loop.run_until_complete(main(args))
    finally:
        # Shut down remaining async generators and give transports time to close
        loop.run_until_complete(loop.shutdown_asyncgens())
        loop.run_until_complete(asyncio.sleep(0.5))
        loop.close()
