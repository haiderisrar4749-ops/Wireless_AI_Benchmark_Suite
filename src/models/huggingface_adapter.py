"""HuggingFace Inference API adapter."""

from __future__ import annotations

import time

from huggingface_hub import AsyncInferenceClient

from src.models.base_adapter import ModelAdapter, ModelConfig, ModelResponse
from src.utils.async_helpers import async_retry


class HuggingFaceAdapter(ModelAdapter):
    def __init__(self, config: ModelConfig) -> None:
        super().__init__(config)
        self._client = AsyncInferenceClient(
            model=config.model_id,
            token=config.api_key,
        )

    @async_retry(max_retries=1)
    async def generate(self, prompt: str, system_prompt: str = "") -> ModelResponse:
        messages: list[dict] = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        t0 = time.perf_counter()
        response = await self._client.chat_completion(
            messages=messages,
            max_tokens=self.config.max_tokens,
            temperature=self.config.temperature or 0.01,
        )
        latency = time.perf_counter() - t0

        text = response.choices[0].message.content or ""
        usage = response.usage
        return ModelResponse(
            text=text,
            model_id=self.config.model_id,
            provider="huggingface",
            latency_seconds=latency,
            prompt_tokens=usage.prompt_tokens if usage else 0,
            completion_tokens=usage.completion_tokens if usage else 0,
            raw=response,
        )
