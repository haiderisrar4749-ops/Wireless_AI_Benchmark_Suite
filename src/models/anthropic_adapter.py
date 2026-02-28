"""Anthropic model adapter (Claude)."""

from __future__ import annotations

import time

import anthropic

from src.models.base_adapter import ModelAdapter, ModelConfig, ModelResponse
from src.utils.async_helpers import async_retry


class AnthropicAdapter(ModelAdapter):
    def __init__(self, config: ModelConfig) -> None:
        super().__init__(config)
        self._client = anthropic.AsyncAnthropic(api_key=config.api_key)

    @async_retry(max_retries=3, retryable_exceptions=(anthropic.RateLimitError,))
    async def generate(self, prompt: str, system_prompt: str = "") -> ModelResponse:
        kwargs: dict = {
            "model": self.config.model_id,
            "max_tokens": self.config.max_tokens,
            "temperature": self.config.temperature,
            "messages": [{"role": "user", "content": prompt}],
        }
        if system_prompt:
            kwargs["system"] = system_prompt

        t0 = time.perf_counter()
        response = await self._client.messages.create(**kwargs)
        latency = time.perf_counter() - t0

        text = response.content[0].text if response.content else ""
        return ModelResponse(
            text=text,
            model_id=self.config.model_id,
            provider="anthropic",
            latency_seconds=latency,
            prompt_tokens=response.usage.input_tokens,
            completion_tokens=response.usage.output_tokens,
            raw=response,
        )

    async def close(self) -> None:
        await self._client.close()
