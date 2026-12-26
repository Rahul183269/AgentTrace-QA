
import json
from typing import Protocol, Type

from pydantic import BaseModel

from app.reliability import (
    post_with_retry,
    post_stream_with_retry,
)


class LLMProvider(Protocol):

    def generate(
        self,
        prompt: str,
        system_prompt: str,
        model: str,
        temperature: float = 0.0,
    ) -> str:
        ...


class OllamaProvider:

    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        timeout: int = 120,
    ):
        self.generate_url = (
            f"{base_url.rstrip('/')}/api/generate"
        )
        self.timeout = timeout

    def generate(
        self,
        prompt: str,
        system_prompt: str,
        model: str,
        temperature: float = 0.0,
    ) -> str:

        response = post_with_retry(
            self.generate_url,
            json={
                "model": model,
                "system": system_prompt,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": temperature},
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
            raise ValueError("Ollama returned an empty or invalid response")

        return answer.strip()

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
                "options": {"temperature": temperature},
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
                "options": {"temperature": temperature},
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

                text = chunk.get("response", "")

                if text:
                    yield text

                if chunk.get("done"):
                    break

        finally:
            response.close()
