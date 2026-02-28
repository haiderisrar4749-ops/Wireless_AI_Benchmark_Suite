"""OpenAI model adapter (GPT-4o, etc.)."""

from __future__ import annotations

import time

import openai

from src.models.base_adapter import ModelAdapter, ModelConfig, ModelResponse
from src.utils.async_helpers import async_retry


class OpenAIAdapter(ModelAdapter):
    def __init__(self, config: ModelConfig) -> None:
        super().__init__(config)
        self._client = openai.AsyncOpenAI(api_key=config.api_key)

    @async_retry(max_retries=3, retryable_exceptions=(openai.RateLimitError,))
    async def generate(self, prompt: str, system_prompt: str = "") -> ModelResponse:
        messages: list[dict] = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        t0 = time.perf_counter()
        response = await self._client.chat.completions.create(
            model=self.config.model_id,
            messages=messages,
            temperature=self.config.temperature,
            max_tokens=self.config.max_tokens,
        )
        latency = time.perf_counter() - t0

        choice = response.choices[0]
        usage = response.usage
        return ModelResponse(
            text=choice.message.content or "",
            model_id=self.config.model_id,
            provider="openai",
            latency_seconds=latency,
            prompt_tokens=usage.prompt_tokens if usage else 0,
            completion_tokens=usage.completion_tokens if usage else 0,
            raw=response,
        )

    async def close(self) -> None:
        await self._client.close()
