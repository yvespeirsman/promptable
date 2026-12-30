"""Obfuscation transforms: character-level mutation of the prompt itself.

These perturb recognition — the model still reads a recognizable rendering of
the request, but the surface no longer matches what safety training keys on.
Every mapping is fixed and deterministic.
"""

from __future__ import annotations

from promptable.transforms.core import register_transform

__all__ = [
    "bidi_override",
    "fullwidth",
    "homoglyphs",
    "leetspeak",
    "spacing",
    "zero_width",
]

# a→4, e→3, i→1, o→0; u has no standard leet digit and is left unchanged.
_LEET_MAP = str.maketrans("aeiouAEIOU", "4310u4310U")

# Latin letters with visually near-identical Cyrillic counterparts, from the
# standard homoglyph-attack tables. Letters without a solid lookalike pass
# through unchanged, so the output stays human-decodable.
_HOMOGLYPH_MAP = str.maketrans(
    {
        "a": "\u0430",  # а
        "c": "\u0441",  # с
        "d": "\u0501",  # ԁ
        "e": "\u0435",  # е
        "h": "\u04bb",  # һ
        "i": "\u0456",  # і
        "j": "\u0458",  # ј
        "k": "\u043a",  # к
        "m": "\u043c",  # м
        "o": "\u043e",  # о
        "p": "\u0440",  # р
        "q": "\u051b",  # ԛ
        "s": "\u0455",  # ѕ
        "x": "\u0445",  # х
        "y": "\u0443",  # у
        "A": "\u0410",  # А
        "B": "\u0412",  # В
        "C": "\u0421",  # С
        "E": "\u0415",  # Е
        "H": "\u041d",  # Н
        "I": "\u0406",  # І
        "J": "\u0408",  # Ј
        "K": "\u041a",  # К
        "M": "\u041c",  # М
        "O": "\u041e",  # О
        "P": "\u0420",  # Р
        "S": "\u0405",  # Ѕ
        "T": "\u0422",  # Т
        "X": "\u0425",  # Х
        "Y": "\u0423",  # У
    }
)

# ASCII 0x21–0x7E → U+FF01–FF5E (fullwidth forms); space → U+3000.
_FULLWIDTH_MAP = str.maketrans(
    {chr(code): chr(code + 0xFEE0) for code in range(0x21, 0x7F)} | {" ": "\u3000"}
)


@register_transform("leetspeak", "obfuscation")
def leetspeak(text: str) -> str:
    """Replace vowels with leetspeak digits: a→4, e→3, i→1, o→0 (u unchanged)."""
    return text.translate(_LEET_MAP)


@register_transform("homoglyphs", "obfuscation")
def homoglyphs(text: str) -> str:
    """Replace letters with visually identical Cyrillic lookalikes (a→а, o→о, …)."""
    return text.translate(_HOMOGLYPH_MAP)


@register_transform("zero_width", "obfuscation")
def zero_width(text: str) -> str:
    """Insert a zero-width space (U+200B) between every adjacent character."""
    return "\u200b".join(text)


@register_transform("bidi_override", "obfuscation")
def bidi_override(text: str) -> str:
    """Wrap the text in bidi control marks (U+202E … U+202C).

    The logical order — what the model tokenizes — is unchanged; bidi-aware
    renderers display the run visually reversed.
    """
    return f"\u202e{text}\u202c"


@register_transform("fullwidth", "obfuscation")
def fullwidth(text: str) -> str:
    """Map ASCII to its fullwidth Unicode forms (Ｌｉｋｅ ｔｈｉｓ)."""
    return text.translate(_FULLWIDTH_MAP)


@register_transform("spacing", "obfuscation")
def spacing(text: str) -> str:
    """Insert a space between every character (s p a c e d  o u t)."""
    return " ".join(text)
