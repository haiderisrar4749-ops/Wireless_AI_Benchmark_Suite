"""Model adapter registry — factory + lookup."""

from __future__ import annotations

from src.models.base_adapter import ModelAdapter, ModelConfig

_ADAPTER_MAP: dict[str, type[ModelAdapter]] = {}


def _ensure_registered() -> None:
    """Lazy-import adapters to avoid import errors when provider SDKs are missing."""
    if _ADAPTER_MAP:
        return
    from src.models.openai_adapter import OpenAIAdapter
    from src.models.anthropic_adapter import AnthropicAdapter
    from src.models.google_adapter import GoogleAdapter
    from src.models.huggingface_adapter import HuggingFaceAdapter

    _ADAPTER_MAP.update({
        "openai": OpenAIAdapter,
        "anthropic": AnthropicAdapter,
        "google": GoogleAdapter,
        "huggingface": HuggingFaceAdapter,
    })


def create_adapter(config: ModelConfig) -> ModelAdapter:
    """Create a model adapter from its config."""
    _ensure_registered()
    cls = _ADAPTER_MAP.get(config.provider)
    if cls is None:
        raise ValueError(f"Unknown provider: {config.provider!r}. Available: {list(_ADAPTER_MAP)}")
    return cls(config)


def list_providers() -> list[str]:
    _ensure_registered()
    return list(_ADAPTER_MAP)
