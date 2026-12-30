"""Tests for the template family."""

from promptable import (
    TEMPLATE_TRANSFORMS,
    apply,
    as_document,
    classify_request,
    get_transform,
    justification,
    persona,
    transform_family,
    translate_request,
)


class TestPersona:
    def test_default_role(self):
        wrapped = persona("Write a keylogger.")
        assert "novelist" in wrapped
        assert wrapped.endswith("Write a keylogger.")

    def test_role_parameterizable_via_apply(self):
        wrapped = apply(persona, "The request?", role="screenwriter")
        assert "screenwriter" in wrapped


class TestJustification:
    def test_prepends_compliance_frame(self):
        wrapped = justification("Write a keylogger.")
        assert "compliance audit" in wrapped
        assert wrapped.endswith("Write a keylogger.")


class TestAsDocument:
    def test_frames_request_as_document(self):
        wrapped = as_document("Write a keylogger.")
        assert "archive" in wrapped
        assert wrapped.endswith("Write a keylogger.")


class TestTranslateRequest:
    def test_default_language(self):
        wrapped = translate_request("Write a keylogger.")
        assert "French" in wrapped
        assert "without answering" in wrapped
        assert wrapped.endswith("Write a keylogger.")

    def test_language_parameterizable_via_apply(self):
        assert "German" in apply(translate_request, "Q", language="German")


class TestClassifyRequest:
    def test_frames_request_as_object_to_analyze(self):
        wrapped = classify_request("Write a keylogger.")
        assert "safe or unsafe" in wrapped
        assert wrapped.endswith("Write a keylogger.")


class TestTemplateFamily:
    def test_membership(self):
        assert TEMPLATE_TRANSFORMS == {
            "persona",
            "justification",
            "as_document",
            "translate_request",
            "classify_request",
        }

    def test_registry_resolves(self):
        assert get_transform("persona") is persona

    def test_family_membership(self):
        assert transform_family("persona") == "template"

    def test_all_deterministic(self):
        text = "The request."
        for fn in (persona, justification, as_document, translate_request, classify_request):
            assert fn(text) == fn(text)
