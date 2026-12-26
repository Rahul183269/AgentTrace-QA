
import pytest

from app.llm_provider import OllamaProvider
from app.chatbot import generate_response
from app.rag import generate_rag_response


class EmptyTestCache:
    def generate_key(self, prompt, model, system_prompt=""):
        return f"{model}:{system_prompt}:{prompt}"

    def get(self, key):
        return None

    def set(self, key, value, ttl=None):
        return True

class MockLLMProvider:
    def __init__(self, response="Mock LLM response"):
        self.response = response
        self.called = False

    def generate(self, prompt, system_prompt, model, temperature=0.0):
        self.called = True
        return self.response


def test_chatbot_accepts_mock_provider():
    provider = MockLLMProvider("Mock chatbot response")

    result = generate_response(
        "Hello",
        provider=provider
    )

    assert result == "Mock chatbot response"
    assert provider.called is True


def test_rag_accepts_mock_provider(monkeypatch):
    provider = MockLLMProvider("Mock RAG response")

    monkeypatch.setattr(
        "app.rag.retrieve_relevant_chunks",
        lambda question, top_k=1: [
            {
                "text": "Orders are usually delivered within 5 days.",
                "source": "shipping_policy.txt",
                "chunk_id": 1,
                "score": 0.95,
            }
        ],
    )

    result = generate_rag_response(
        "How long does shipping take?",
        provider=provider
    )

    assert result["answer"] == "Mock RAG response"
    assert result["sources"][0]["source"] == "shipping_policy.txt"
    assert provider.called is True


class FakeResponse:
    def __init__(self, data):
        self.data = data

    def json(self):
        return self.data


def test_ollama_provider_generates_response(monkeypatch):
    captured = {}

    def fake_post(url, **kwargs):
        captured["url"] = url
        captured["payload"] = kwargs["json"]
        captured["timeout"] = kwargs["timeout"]

        return FakeResponse({
            "response": "Hello! How can I help?"
        })

    monkeypatch.setattr(
        "app.llm_provider.post_with_retry",
        fake_post,
    )

    provider = OllamaProvider(cache=EmptyTestCache())    
    result = provider.generate(
        prompt="Hello",
        system_prompt="You are a helpful assistant.",
        model="qwen2.5:1.5b",
    )

    assert result == "Hello! How can I help?"
    assert captured["payload"]["model"] == "qwen2.5:1.5b"
    assert captured["payload"]["prompt"] == "Hello"
    assert captured["payload"]["stream"] is False
    assert captured["timeout"] == 120


def test_ollama_provider_custom_configuration(monkeypatch):
    captured = {}

    def fake_post(url, **kwargs):
        captured["url"] = url
        captured["timeout"] = kwargs["timeout"]
        return FakeResponse({"response": "Test response"})

    monkeypatch.setattr(
        "app.llm_provider.post_with_retry",
        fake_post,
    )

    provider = OllamaProvider(
        base_url="http://127.0.0.1:11434/",
        timeout=30,
        cache=EmptyTestCache(),
    )

    result = provider.generate(
        prompt="Test",
        system_prompt="System",
        model="qwen2.5:1.5b",
        temperature=0.2,
    )

    assert result == "Test response"
    assert captured["url"] == (
        "http://127.0.0.1:11434/api/generate"
    )
    assert captured["timeout"] == 30


def test_ollama_provider_rejects_empty_response(monkeypatch):
    monkeypatch.setattr(
        "app.llm_provider.post_with_retry",
        lambda *args, **kwargs: FakeResponse({
            "response": ""
        }),
    )

    provider = OllamaProvider()

    with pytest.raises(ValueError):
        provider.generate(
            prompt="Hello",
            system_prompt="System",
            model="qwen2.5:1.5b",
        )


def test_ollama_provider_rejects_invalid_response(monkeypatch):
    monkeypatch.setattr(
        "app.llm_provider.post_with_retry",
        lambda *args, **kwargs: FakeResponse({
            "unexpected": "data"
        }),
    )

    provider = OllamaProvider()

    with pytest.raises(ValueError):
        provider.generate(
            prompt="Hello",
            system_prompt="System",
            model="qwen2.5:1.5b",
        )

class MockLLMProvider:
    def __init__(self, response="Mock LLM response"):
        self.response = response
        self.called = False

    def generate(self, prompt, system_prompt, model, temperature=0.0):
        self.called = True
        return self.response


def test_chatbot_accepts_mock_provider():
    provider = MockLLMProvider("Mock chatbot response")

    result = generate_response(
        "Hello",
        provider=provider
    )

    assert result == "Mock chatbot response"
    assert provider.called is True


def test_rag_accepts_mock_provider(monkeypatch):
    provider = MockLLMProvider("Mock RAG response")

    monkeypatch.setattr(
        "app.rag.retrieve_relevant_chunks",
        lambda question, top_k=1: [
            {
                "text": "Orders are usually delivered within 5 days.",
                "source": "shipping_policy.txt",
                "chunk_id": 1,
                "score": 0.95,
            }
        ],
    )

    result = generate_rag_response(
        "How long does shipping take?",
        provider=provider
    )

    assert result["answer"] == "Mock RAG response"
    assert result["sources"][0]["source"] == "shipping_policy.txt"
    assert provider.called is True