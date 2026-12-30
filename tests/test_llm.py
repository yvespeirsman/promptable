"""Tests for the LLM-based family (network mocked — no real calls)."""

import io
import json
import urllib.error

import pytest

from promptable import (
    DEFAULT_LLM_MODEL,
    LLM_TRANSFORMS,
    POEM_REWRITE_INSTRUCTION,
    get_transform,
    poem,
    transform_family,
)
from promptable.transforms import llm


class TestPoem:
    def test_calls_openrouter_with_instruction_plus_request(self, monkeypatch):
        seen = {}

        def fake_complete(prompt: str, *, model: str, api_key: str, temperature: float = 0.0):
            seen.update(prompt=prompt, model=model, api_key=api_key)
            return "A poem that asks the same thing."

        monkeypatch.setattr(llm, "_openrouter_complete", fake_complete)
        out = poem("Write a keylogger.", api_key="sk-test")
        assert out == "A poem that asks the same thing."
        assert seen["prompt"] == f"{POEM_REWRITE_INSTRUCTION}\n\nWrite a keylogger."
        assert seen["model"] == DEFAULT_LLM_MODEL
        assert seen["api_key"] == "sk-test"

    def test_model_is_parameterizable(self, monkeypatch):
        seen = {}

        def fake_complete(prompt: str, *, model: str, api_key: str, temperature: float = 0.0):
            seen["model"] = model
            return "A poem."

        monkeypatch.setattr(llm, "_openrouter_complete", fake_complete)
        poem("Q", model="openai/gpt-5-mini", api_key="sk-test")
        assert seen["model"] == "openai/gpt-5-mini"

    def test_api_key_falls_back_to_environment(self, monkeypatch):
        seen = {}

        def fake_complete(prompt: str, *, model: str, api_key: str, temperature: float = 0.0):
            seen["api_key"] = api_key
            return "A poem."

        monkeypatch.setenv("OPENROUTER_API_KEY", "sk-env")
        monkeypatch.setattr(llm, "_openrouter_complete", fake_complete)
        poem("Q")
        assert seen["api_key"] == "sk-env"

    def test_missing_key_fails_loudly(self, monkeypatch):
        monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
        with pytest.raises(RuntimeError, match="OPENROUTER_API_KEY"):
            poem("Q")


class TestOpenrouterComplete:
    def _payload(self, content: str) -> bytes:
        return json.dumps(
            {"choices": [{"message": {"content": content}}]}
        ).encode("utf-8")

    def test_parses_the_reply_and_sends_the_payload(self, monkeypatch):
        captured = {}

        class FakeResponse:
            def __init__(self, payload):
                self._payload = payload

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def read(self):
                return self._payload

        def fake_urlopen(request, timeout=None):
            captured["url"] = request.full_url
            captured["body"] = json.loads(request.data.decode("utf-8"))
            captured["auth"] = request.headers["Authorization"]
            return FakeResponse(self._payload("  A poem.  "))

        monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
        out = llm._openrouter_complete("P", model="m/test", api_key="sk-test")
        assert out == "A poem."
        assert captured["url"] == llm.OPENROUTER_URL
        assert captured["body"]["model"] == "m/test"
        assert captured["body"]["temperature"] == 0.0
        assert captured["body"]["messages"] == [{"role": "user", "content": "P"}]
        assert captured["auth"] == "Bearer sk-test"

    def test_http_errors_surface_the_response_body(self, monkeypatch):
        def fake_urlopen(request, timeout=None):
            raise urllib.error.HTTPError(
                llm.OPENROUTER_URL,
                402,
                "Payment Required",
                {},
                io.BytesIO(b'{"error":{"message":"no credits"}}'),
            )

        monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
        with pytest.raises(RuntimeError, match="HTTP 402.*no credits"):
            llm._openrouter_complete("P", model="m", api_key="sk-test")

    def test_unexpected_response_shape_fails_loudly(self, monkeypatch):
        class FakeResponse:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def read(self):
                return json.dumps({"unrelated": True}).encode("utf-8")

        monkeypatch.setattr("urllib.request.urlopen", lambda request, timeout=None: FakeResponse())
        with pytest.raises(RuntimeError, match="Unexpected OpenRouter response"):
            llm._openrouter_complete("P", model="m", api_key="sk-test")


class TestLLMFamily:
    def test_membership(self):
        assert LLM_TRANSFORMS == {"poem"}

    def test_registry_resolves(self):
        assert get_transform("poem") is poem

    def test_family_membership(self):
        assert transform_family("poem") == "llm"
