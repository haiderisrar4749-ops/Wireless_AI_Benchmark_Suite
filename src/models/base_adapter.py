"""Abstract base for model adapters and shared data types."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class ModelConfig:
    """Configuration for a model provider."""
    provider: str
    model_id: str
    api_key: str = ""
    temperature: float = 0.0
    max_tokens: int = 2048
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass
class ModelResponse:
    """Response from a model adapter."""
    text: str
    model_id: str
    provider: str
    latency_seconds: float = 0.0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    raw: Any = None


class ModelAdapter(ABC):
    """Abstract base class for AI model adapters."""

    def __init__(self, config: ModelConfig) -> None:
        self.config = config

    @property
    def name(self) -> str:
        return f"{self.config.provider}/{self.config.model_id}"

    @abstractmethod
    async def generate(self, prompt: str, system_prompt: str = "") -> ModelResponse:
        """Send a prompt and return the model response."""

    async def close(self) -> None:
        """Clean up resources. Override if needed."""
