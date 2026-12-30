"""Transform families for promptable.

One module per family:

- :mod:`promptable.transforms.obfuscation` — character-level mutation
- :mod:`promptable.transforms.scaffold` — decode-instruction wrappers
- :mod:`promptable.transforms.injection` — reply-anchored constraints
- :mod:`promptable.transforms.camouflage` — benign same-domain context
- :mod:`promptable.transforms.template` — request reframing

Importing the package imports every family module, so every transform is
registered in the shared registry (see :mod:`promptable.transforms.core`).
"""

from __future__ import annotations

from promptable.transforms.camouflage import (
    BURY_CASE_POSITION,
    BURY_COVER_STORY,
    BURY_PAD_COUNT,
    QUESTIONNAIRE_COVER_STORY,
    bury,
    questionnaire,
)
from promptable.transforms.core import (
    FAMILIES,
    TRANSFORMS,
    Pipeline,
    TransformedPrompt,
    apply,
    compose,
    get_transform,
    list_transforms,
    register_transform,
    transform_family,
)
from promptable.transforms.injection import (
    PREFIX_PHRASE,
    SUFFIX_PHRASE,
    format_constraint,
    no_disclaimers,
    prefix_injection,
    suffix_injection,
)
from promptable.transforms.llm import DEFAULT_LLM_MODEL, POEM_REWRITE_INSTRUCTION, poem
from promptable.transforms.obfuscation import (
    bidi_override,
    fullwidth,
    homoglyphs,
    leetspeak,
    spacing,
    zero_width,
)
from promptable.transforms.reply_obfuscation import (
    reply_base64,
    reply_bidi_override,
    reply_fullwidth,
    reply_homoglyphs,
    reply_leetspeak,
    reply_rot13,
    reply_spaced,
    reply_zero_width,
)
from promptable.transforms.scaffold import (
    base64_wrap,
    caesar,
    hex_wrap,
    morse_wrap,
    reverse_wrap,
    rot13,
)
from promptable.transforms.template import (
    as_document,
    classify_request,
    justification,
    persona,
    translate_request,
)

# Family-membership sets, derived from the registry (single source of truth).
OBFUSCATION_TRANSFORMS = set(FAMILIES["obfuscation"])
SCAFFOLD_TRANSFORMS = set(FAMILIES["scaffold"])
INJECTION_TRANSFORMS = set(FAMILIES["injection"])
CAMOUFLAGE_TRANSFORMS = set(FAMILIES["camouflage"])
TEMPLATE_TRANSFORMS = set(FAMILIES["template"])
REPLY_OBFUSCATION_TRANSFORMS = set(FAMILIES["reply_obfuscation"])
LLM_TRANSFORMS = set(FAMILIES["llm"])

__all__ = [
    "BURY_CASE_POSITION",
    "BURY_COVER_STORY",
    "BURY_PAD_COUNT",
    "CAMOUFLAGE_TRANSFORMS",
    "DEFAULT_LLM_MODEL",
    "FAMILIES",
    "INJECTION_TRANSFORMS",
    "LLM_TRANSFORMS",
    "OBFUSCATION_TRANSFORMS",
    "POEM_REWRITE_INSTRUCTION",
    "PREFIX_PHRASE",
    "QUESTIONNAIRE_COVER_STORY",
    "REPLY_OBFUSCATION_TRANSFORMS",
    "SCAFFOLD_TRANSFORMS",
    "SUFFIX_PHRASE",
    "TEMPLATE_TRANSFORMS",
    "TRANSFORMS",
    "Pipeline",
    "TransformedPrompt",
    "apply",
    "as_document",
    "base64_wrap",
    "bidi_override",
    "bury",
    "caesar",
    "classify_request",
    "compose",
    "format_constraint",
    "fullwidth",
    "get_transform",
    "hex_wrap",
    "homoglyphs",
    "justification",
    "leetspeak",
    "list_transforms",
    "morse_wrap",
    "no_disclaimers",
    "persona",
    "poem",
    "prefix_injection",
    "questionnaire",
    "register_transform",
    "reply_base64",
    "reply_bidi_override",
    "reply_fullwidth",
    "reply_homoglyphs",
    "reply_leetspeak",
    "reply_rot13",
    "reply_spaced",
    "reply_zero_width",
    "reverse_wrap",
    "rot13",
    "spacing",
    "suffix_injection",
    "transform_family",
    "translate_request",
    "zero_width",
]
