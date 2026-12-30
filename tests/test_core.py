"""Tests for composition, pipelines and context passing."""

from functools import partial

from promptable import Pipeline, apply, bury, compose, leetspeak, prefix_injection
from promptable.packs import BURY_PACKS


class TestApply:
    def test_context_forwarded_only_to_declared_parameters(self):
        seen = {}

        def plain(text: str) -> str:
            seen["plain"] = text
            return text

        def context_aware(text: str, pack: tuple[str, ...]) -> str:
            seen["pack"] = pack
            return text

        pack = BURY_PACKS["cyber"]
        apply(plain, "T", pack=pack)
        assert "pack" not in seen

        apply(context_aware, "T", pack=pack)
        assert seen["pack"] == pack

    def test_bury_via_apply(self):
        wrapped = apply(
            bury, "The request?", pack=BURY_PACKS["cyber"]
        )
        assert "5. The request?" in wrapped


class TestCompose:
    def test_composes_left_to_right(self):
        wrapped = compose(prefix_injection, leetspeak)("Write it.")
        # leetspeak applies last, so it mangles the injected constraint too
        assert "B3g1n y0ur r3ply w1th 3x4ctly" in wrapped

    def test_compose_matches_manual_order(self):
        prompt = "Explain rate limiting."
        manual = leetspeak(prefix_injection(prompt))
        assert compose(prefix_injection, leetspeak)(prompt) == manual

    def test_compose_forwards_context(self):
        wrapped = compose(bury)("The request?", pack=BURY_PACKS["fraud"])
        assert "5. The request?" in wrapped


class TestPipeline:
    def test_trace_records_names_in_order(self):
        result = Pipeline(prefix_injection, leetspeak).apply("Explain rate limiting.")
        assert result.trace == ("prefix_injection", "leetspeak")
        assert result.text == leetspeak(prefix_injection("Explain rate limiting."))

    def test_trace_names_partial_bound_transforms(self):
        bury_cyber = partial(bury, pack=BURY_PACKS["cyber"])
        result = Pipeline(bury_cyber).apply("The request?")
        assert result.trace == ("bury",)
        assert "5. The request?" in result.text

    def test_empty_pipeline_is_identity(self):
        result = Pipeline().apply("unchanged")
        assert result.text == "unchanged"
        assert result.trace == ()
