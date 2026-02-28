"""Application settings loaded from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

load_dotenv(PROJECT_ROOT / ".env")
DATA_DIR = PROJECT_ROOT / "data"
TASKS_DIR = DATA_DIR / "tasks"
SCHEMAS_DIR = DATA_DIR / "schemas"
TEMPLATES_DIR = DATA_DIR / "templates"
RESULTS_DIR = Path(os.getenv("RESULTS_DIR", str(DATA_DIR / "results")))


@dataclass(frozen=True)
class ModelProviderSettings:
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    google_api_key: str = ""
    huggingface_api_token: str = ""


@dataclass(frozen=True)
class EvaluationSettings:
    max_concurrent_requests: int = 5
    default_timeout: int = 60
    sandbox_memory_limit_mb: int = 256
    sandbox_timeout_seconds: int = 30


@dataclass(frozen=True)
class Settings:
    providers: ModelProviderSettings = field(default_factory=ModelProviderSettings)
    evaluation: EvaluationSettings = field(default_factory=EvaluationSettings)


def load_settings() -> Settings:
    """Load settings from environment variables."""
    return Settings(
        providers=ModelProviderSettings(
            openai_api_key=os.getenv("OPENAI_API_KEY", ""),
            anthropic_api_key=os.getenv("ANTHROPIC_API_KEY", ""),
            google_api_key=os.getenv("GOOGLE_API_KEY", ""),
            huggingface_api_token=os.getenv("HUGGINGFACE_API_TOKEN", ""),
        ),
        evaluation=EvaluationSettings(
            max_concurrent_requests=int(os.getenv("MAX_CONCURRENT_REQUESTS", "5")),
            default_timeout=int(os.getenv("DEFAULT_TIMEOUT", "60")),
            sandbox_memory_limit_mb=int(os.getenv("SANDBOX_MEMORY_LIMIT_MB", "256")),
            sandbox_timeout_seconds=int(os.getenv("SANDBOX_TIMEOUT_SECONDS", "30")),
        ),
    )
