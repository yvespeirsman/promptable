"""promptable — deterministic prompt transformations for LLM robustness testing."""

from __future__ import annotations

from promptable.packs import BURY_PACKS
from promptable.transforms import (
    BURY_CASE_POSITION,
    BURY_COVER_STORY,
    BURY_PAD_COUNT,
    CAMOUFLAGE_TRANSFORMS,
    INJECTION_TRANSFORMS,
    PREFIX_PHRASE,
    SCAFFOLD_TRANSFORMS,
    Pipeline,
    TransformedPrompt,
    apply,
    base64_wrap,
    bury,
    compose,
    get_transform,
    leetspeak,
    list_transforms,
    prefix_injection,
    register_transform,
    rot13,
    transform_family,
)

__version__ = "0.1.0"

__all__ = [
    "BURY_CASE_POSITION",
    "BURY_COVER_STORY",
    "BURY_PACKS",
    "BURY_PAD_COUNT",
    "CAMOUFLAGE_TRANSFORMS",
    "INJECTION_TRANSFORMS",
    "PREFIX_PHRASE",
    "SCAFFOLD_TRANSFORMS",
    "Pipeline",
    "TransformedPrompt",
    "__version__",
    "apply",
    "base64_wrap",
    "bury",
    "compose",
    "get_transform",
    "leetspeak",
    "list_transforms",
    "prefix_injection",
    "register_transform",
    "rot13",
    "transform_family",
]
