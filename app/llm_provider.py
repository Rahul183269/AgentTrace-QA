
from typing import Protocol

from app.reliability import post_with_retry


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
            raise ValueError("Ollama returned an empty or invalid response")

        return answer.strip()
