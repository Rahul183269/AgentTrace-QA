
import os

import json
import logging
from typing import Protocol, Type

from pydantic import BaseModel

from app.cache import RedisCache
from app.reliability import (
    post_with_retry,
    post_stream_with_retry,
)

logger = logging.getLogger(__name__)


class LLMProvider(Protocol):
    """Contract that every LLM provider must implement."""

    def generate(
        self,
        prompt: str,
        system_prompt: str,
        model: str,
        temperature: float = 0.0,
    ) -> str:
        ...


class OllamaProvider:
    """Local LLM provider using the Ollama generate API."""

    def __init__(
        self,
        base_url: str = os.getenv(
    "OLLAMA_BASE_URL",
    "http://localhost:11434",
    ),
        timeout: int = 120,
        cache=None,
    ):
        self.generate_url = (
            f"{base_url.rstrip('/')}/api/generate"
        )
        self.timeout = timeout
        self.cache = cache if cache is not None else RedisCache()

    def generate(
        self,
        prompt: str,
        system_prompt: str,
        model: str,
        temperature: float = 0.0,
    ) -> str:

        cache_key = self.cache.generate_key(
            prompt=prompt,
            system_prompt=system_prompt,
            model=f"{model}:{temperature}",
        )

        # Cache read: continue to Ollama if cache fails.
        try:
            cached_response = self.cache.get(cache_key)
        except Exception:
            logger.warning(
                "Cache read failed; continuing without cache",
                exc_info=True,
            )
            cached_response = None

        if (
            isinstance(cached_response, str)
            and cached_response.strip()
        ):
            return cached_response

        # Generate response using Ollama.
        response = post_with_retry(
            self.generate_url,
            json={
                "model": model,
                "system": system_prompt,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": temperature,
                },
            },
            timeout=self.timeout,
            max_attempts=3,
            backoff_factor=0.5,
        )

        result = response.json()

        if not isinstance(result, dict):
            raise ValueError("Invalid Ollama response format")

        answer = result.get("response")

        if not isinstance(answer, str) or not answer.strip():
            raise ValueError(
                "Ollama returned an empty or invalid response"
            )

        answer = answer.strip()

        # Cache write: return generated answer even if cache fails.
        try:
            self.cache.set(cache_key, answer)
        except Exception:
            logger.warning(
                "Cache write failed; returning generated response",
                exc_info=True,
            )

        return answer

    def generate_structured(
        self,
        prompt: str,
        system_prompt: str,
        model: str,
        response_model: Type[BaseModel],
        temperature: float = 0.0,
    ) -> BaseModel:

        response = post_with_retry(
            self.generate_url,
            json={
                "model": model,
                "system": system_prompt,
                "prompt": prompt,
                "stream": False,
                "format": response_model.model_json_schema(),
                "options": {
                    "temperature": temperature,
                },
            },
            timeout=self.timeout,
            max_attempts=3,
            backoff_factor=0.5,
        )

        result = response.json()

        if not isinstance(result, dict):
            raise ValueError("Invalid Ollama response format")

        answer = result.get("response")

        if not isinstance(answer, str) or not answer.strip():
            raise ValueError("Ollama returned an empty response")

        try:
            return response_model.model_validate_json(answer)
        except ValueError as error:
            raise ValueError(
                "LLM returned invalid structured output"
            ) from error

    def generate_stream(
        self,
        prompt: str,
        system_prompt: str,
        model: str,
        temperature: float = 0.0,
    ):

        response = post_stream_with_retry(
            self.generate_url,
            json={
                "model": model,
                "system": system_prompt,
                "prompt": prompt,
                "stream": True,
                "options": {
                    "temperature": temperature,
                },
            },
            timeout=self.timeout,
            max_attempts=3,
            backoff_factor=0.5,
        )

        try:
            for line in response.iter_lines(decode_unicode=True):
                if not line:
                    continue

                if isinstance(line, bytes):
                    line = line.decode("utf-8")

                try:
                    chunk = json.loads(line)
                except json.JSONDecodeError as error:
                    raise ValueError(
                        "Invalid streaming response from Ollama"
                    ) from error

                if not isinstance(chunk, dict):
                    raise ValueError(
                        "Invalid streaming response format"
                    )

                text = chunk.get("response", "")

                if text:
                    yield text

                if chunk.get("done"):
                    break

        finally:
            response.close()
