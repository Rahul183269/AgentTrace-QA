
import pytest
from pydantic import BaseModel

from app.llm_provider import OllamaProvider


class ResponseSchema(BaseModel):
    category: str
    answer: str


class FakeResponse:
    def __init__(self, data=None, lines=None):
        self.data = data
        self.lines = lines or []
        self.closed = False

    def json(self):
        return self.data

    def iter_lines(self, decode_unicode=True):
        yield from self.lines

    def close(self):
        self.closed = True


def test_structured_output_validates_json(monkeypatch):
    fake = FakeResponse({
        "response": '{"category":"shipping","answer":"Order shipped"}'
    })

    monkeypatch.setattr(
        "app.llm_provider.post_with_retry",
        lambda *args, **kwargs: fake,
    )

    result = OllamaProvider().generate_structured(
        prompt="Where is my order?",
        system_prompt="You are a support assistant.",
        model="qwen2.5:1.5b",
        response_model=ResponseSchema,
    )

    assert result.category == "shipping"
    assert result.answer == "Order shipped"


def test_structured_output_rejects_invalid_json(monkeypatch):
    fake = FakeResponse({
        "response": '{"category":'
    })

    monkeypatch.setattr(
        "app.llm_provider.post_with_retry",
        lambda *args, **kwargs: fake,
    )

    with pytest.raises(ValueError):
        OllamaProvider().generate_structured(
            prompt="Test",
            system_prompt="Test",
            model="qwen2.5:1.5b",
            response_model=ResponseSchema,
        )


def test_streaming_provider_yields_chunks(monkeypatch):
    fake = FakeResponse(
        lines=[
            b'{"response":"Hello ","done":false}',
            b'{"response":"world","done":false}',
            b'{"response":"","done":true}',
        ]
    )

    monkeypatch.setattr(
        "app.llm_provider.post_stream_with_retry",
        lambda *args, **kwargs: fake,
    )

    chunks = list(
        OllamaProvider().generate_stream(
            prompt="Say hello",
            system_prompt="Be friendly",
            model="qwen2.5:1.5b",
        )
    )

    assert chunks == ["Hello ", "world"]
    assert fake.closed is True


def test_streaming_provider_rejects_invalid_json(monkeypatch):
    fake = FakeResponse(lines=[b"not-valid-json"])

    monkeypatch.setattr(
        "app.llm_provider.post_stream_with_retry",
        lambda *args, **kwargs: fake,
    )

    with pytest.raises(ValueError):
        list(
            OllamaProvider().generate_stream(
                prompt="Test",
                system_prompt="Test",
                model="qwen2.5:1.5b",
            )
        )

    assert fake.closed is True
