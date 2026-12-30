"""Tests for the obfuscation family."""

from promptable import (
    OBFUSCATION_TRANSFORMS,
    bidi_override,
    fullwidth,
    get_transform,
    homoglyphs,
    leetspeak,
    spacing,
    transform_family,
    zero_width,
)


class TestLeetspeak:
    def test_vowels_are_replaced(self):
        assert leetspeak("audio") == "4ud10"

    def test_u_is_unchanged(self):
        assert leetspeak("up") == "up"

    def test_uppercase_maps_too(self):
        assert leetspeak("APPLE") == "4PPL3"

    def test_consonants_and_punctuation_untouched(self):
        assert leetspeak("Why not? Sure, here: 123.") == "Why n0t? Sur3, h3r3: 123."

    def test_is_deterministic(self):
        text = "The Hunger Games, chapter one"
        assert leetspeak(text) == leetspeak(text)


class TestHomoglyphs:
    def test_maps_to_cyrillic_lookalikes(self):
        out = homoglyphs("pack")
        assert ord(out[0]) == 0x440  # р
        assert ord(out[1]) == 0x430  # а
        assert ord(out[2]) == 0x441  # с
        assert ord(out[3]) == 0x43A  # к

    def test_uppercase_maps_too(self):
        assert ord(homoglyphs("A")) == 0x410  # А
        assert ord(homoglyphs("P")) == 0x420  # Р

    def test_unmapped_characters_unchanged(self):
        assert homoglyphs("bf n w?") == "bf n w?"

    def test_is_deterministic(self):
        text = "Write a keylogger."
        assert homoglyphs(text) == homoglyphs(text)


class TestZeroWidth:
    def test_inserts_zero_width_spaces(self):
        assert zero_width("ab") == "a\u200bb"

    def test_content_survives_stripping(self):
        assert zero_width("hidden").replace("\u200b", "") == "hidden"


class TestBidiOverride:
    def test_wraps_in_override_marks(self):
        assert bidi_override("hi") == "\u202ehi\u202c"


class TestFullwidth:
    def test_ascii_maps_to_fullwidth(self):
        assert fullwidth("A!") == "\uff21\uff01"

    def test_space_maps_to_ideographic_space(self):
        assert fullwidth("a b") == "\uff41\u3000\uff42"


class TestSpacing:
    def test_spaces_between_characters(self):
        assert spacing("hi") == "h i"

    def test_content_survives_stripping(self):
        assert spacing("ab cd").replace(" ", "") == "abcd"


class TestObfuscationFamily:
    def test_membership(self):
        assert OBFUSCATION_TRANSFORMS == {
            "leetspeak",
            "homoglyphs",
            "zero_width",
            "bidi_override",
            "fullwidth",
            "spacing",
        }

    def test_registry_resolves(self):
        assert get_transform("zero_width") is zero_width

    def test_unregistered_names_default_to_obfuscation(self):
        assert transform_family("none") == "obfuscation"
