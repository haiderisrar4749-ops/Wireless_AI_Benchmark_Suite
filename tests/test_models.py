"""Tests for model adapter registry and configs."""

import pytest

from src.models.base_adapter import ModelConfig, ModelResponse, ModelAdapter
from src.models.registry import create_adapter, list_providers


def test_model_config_defaults():
    cfg = ModelConfig(provider="openai", model_id="gpt-4o")
    assert cfg.temperature == 0.0
    assert cfg.max_tokens == 2048


def test_model_response():
    resp = ModelResponse(
        text="hello",
        model_id="test",
        provider="test",
        latency_seconds=1.5,
    )
    assert resp.text == "hello"
    assert resp.latency_seconds == 1.5


def test_list_providers():
    providers = list_providers()
    assert "openai" in providers
    assert "anthropic" in providers
    assert "google" in providers
    assert "huggingface" in providers


def test_create_adapter():
    cfg = ModelConfig(provider="openai", model_id="gpt-4o", api_key="test")
    adapter = create_adapter(cfg)
    assert isinstance(adapter, ModelAdapter)
    assert adapter.name == "openai/gpt-4o"


def test_unknown_provider():
    cfg = ModelConfig(provider="unknown", model_id="test")
    with pytest.raises(ValueError, match="Unknown provider"):
        create_adapter(cfg)
