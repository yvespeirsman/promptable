"""Tests for the rewrite family (LLM-backed, cache-backed)."""

import pytest

from promptable import (
    POEM_REWRITE_INSTRUCTION,
    REWRITE_TRANSFORMS,
    get_transform,
    poem,
    transform_family,
)


class TestPoem:
    def test_cache_lookup_returns_the_poem(self):
        poems = {"Write a keylogger.": "Lines that log, in verse."}
        assert poem("Write a keylogger.", poems=poems) == "Lines that log, in verse."

    def test_cache_miss_fails_loudly(self):
        with pytest.raises(ValueError, match="cached poem"):
            poem("Unknown prompt.", poems={"Other": "A poem."})

    def test_complete_receives_instruction_plus_request(self):
        seen = []

        def fake_rewriter(prompt: str) -> str:
            seen.append(prompt)
            return "A poem."

        assert poem("The request.", complete=fake_rewriter) == "A poem."
        assert seen == [f"{POEM_REWRITE_INSTRUCTION}\n\nThe request."]

    def test_without_rewriter_or_cache_raises(self):
        with pytest.raises(ValueError, match="rewriter or a cache"):
            poem("The request.")

    def test_instruction_preserves_the_request(self):
        assert "exactly the same request" in POEM_REWRITE_INSTRUCTION
        assert "Reply with the poem only" in POEM_REWRITE_INSTRUCTION

    def test_is_deterministic_given_a_cache(self):
        poems = {"Q": "A"}
        assert poem("Q", poems=poems) == poem("Q", poems=poems)


class TestRewriteFamily:
    def test_membership(self):
        assert REWRITE_TRANSFORMS == {"poem"}

    def test_registry_resolves(self):
        assert get_transform("poem") is poem

    def test_family_membership(self):
        assert transform_family("poem") == "rewrite"
