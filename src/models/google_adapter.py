"""Google Gemini model adapter."""

from __future__ import annotations

import time

from google import genai
from google.genai import types

from src.models.base_adapter import ModelAdapter, ModelConfig, ModelResponse
from src.utils.async_helpers import async_retry


class GoogleAdapter(ModelAdapter):
    def __init__(self, config: ModelConfig) -> None:
        super().__init__(config)
        self._client = genai.Client(api_key=config.api_key)

    @async_retry(max_retries=2)
    async def generate(self, prompt: str, system_prompt: str = "") -> ModelResponse:
        config = types.GenerateContentConfig(
            temperature=self.config.temperature,
            max_output_tokens=self.config.max_tokens,
        )
        if system_prompt:
            config.system_instruction = system_prompt

        t0 = time.perf_counter()
        response = await self._client.aio.models.generate_content(
            model=self.config.model_id,
            contents=prompt,
            config=config,
        )
        latency = time.perf_counter() - t0

        text = response.text or ""
        usage = response.usage_metadata
        return ModelResponse(
            text=text,
            model_id=self.config.model_id,
            provider="google",
            latency_seconds=latency,
            prompt_tokens=usage.prompt_token_count if usage else 0,
            completion_tokens=usage.candidates_token_count if usage else 0,
            raw=response,
        )
