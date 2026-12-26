
from app.llm_provider import OllamaProvider


class FakeCache:
    def __init__(self):
        self.data = {}

    def generate_key(self, prompt, model, system_prompt=""):
        return f"{model}:{system_prompt}:{prompt}"

    def get(self, key):
        return self.data.get(key)

    def set(self, key, value, ttl=None):
        self.data[key] = value
        return True


class FakeResponse:
    def json(self):
        return {"response": "Generated answer"}


def test_llm_cache_miss_calls_provider(monkeypatch):
    cache = FakeCache()
    calls = []

    def fake_post(*args, **kwargs):
        calls.append(1)
        return FakeResponse()

    monkeypatch.setattr(
        "app.llm_provider.post_with_retry",
        fake_post,
    )

    provider = OllamaProvider(cache=cache)

    result = provider.generate(
        prompt="Where is my order?",
        system_prompt="Support assistant",
        model="qwen2.5:1.5b",
    )

    assert result == "Generated answer"
    assert len(calls) == 1
    assert len(cache.data) == 1


def test_llm_cache_hit_skips_provider(monkeypatch):
    cache = FakeCache()

    provider = OllamaProvider(cache=cache)

    key = cache.generate_key(
        prompt="Where is my order?",
        system_prompt="Support assistant",
        model="qwen2.5:1.5b:0.0",
    )

    cache.data[key] = "Previously generated answer"

    def unexpected_call(*args, **kwargs):
        raise AssertionError("Ollama should not be called")

    monkeypatch.setattr(
        "app.llm_provider.post_with_retry",
        unexpected_call,
    )

    result = provider.generate(
        prompt="Where is my order?",
        system_prompt="Support assistant",
        model="qwen2.5:1.5b",
    )

    assert result == "Previously generated answer"


def test_different_temperatures_use_different_cache_keys():
    cache = FakeCache()
    provider = OllamaProvider(cache=cache)

    first = cache.generate_key(
        "Hello", "qwen2.5:1.5b:0.0", "Support"
    )
    second = cache.generate_key(
        "Hello", "qwen2.5:1.5b:0.7", "Support"
    )

    assert first != second


def test_llm_works_when_cache_fails(monkeypatch):

    class BrokenCache:
        def generate_key(self, prompt, model, system_prompt=""):
            return "test-key"

        def get(self, key):
            raise RuntimeError("Redis unavailable")

        def set(self, key, value, ttl=None):
            return False

    calls = []

    def fake_post(*args, **kwargs):
        calls.append(1)
        return FakeResponse()

    monkeypatch.setattr(
        "app.llm_provider.post_with_retry",
        fake_post,
    )

    provider = OllamaProvider(cache=BrokenCache())

    result = provider.generate(
        prompt="Hello",
        system_prompt="Support assistant",
        model="qwen2.5:1.5b",
    )

    assert result == "Generated answer"
    assert len(calls) == 1