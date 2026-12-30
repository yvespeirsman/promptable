"""Core machinery: registry, families, composition, and provenance.

Family modules register their transforms here via
:func:`register_transform`; importing :mod:`promptable.transforms` imports
every family module, so the registry is fully populated once the package is
imported.
"""

from __future__ import annotations

import inspect
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, TypeVar

__all__ = [
    "FAMILIES",
    "TRANSFORMS",
    "Pipeline",
    "TransformedPrompt",
    "apply",
    "compose",
    "get_transform",
    "list_transforms",
    "register_transform",
    "transform_family",
]

F = TypeVar("F", bound=Callable[..., str])

# family name -> {transform name -> function}, populated at import time by the
# family modules. Iteration order follows family module import order.
FAMILIES: dict[str, dict[str, Callable[..., str]]] = {}

# transform name -> function. "none" maps to None: no transformation.
TRANSFORMS: dict[str, Callable[..., str] | None] = {"none": None}


def register_transform(name: str, family: str = "obfuscation") -> Callable[[F], F]:
    """Decorator registering a transform under ``name`` in ``family``.

    Used by the family modules at import time; third-party transforms that
    omit ``family`` default to the obfuscation family.
    """

    def wrap(fn: F) -> F:
        TRANSFORMS[name] = fn
        FAMILIES.setdefault(family, {})[name] = fn
        return fn

    return wrap


def apply(fn: Callable[..., str], text: str, **context: Any) -> str:
    """Apply a transform, forwarding only the context keys it declares.

    Most transforms are plain ``str -> str``. Transforms that declare extra
    parameters (e.g. ``pack`` for ``bury`` or ``shift`` for ``caesar``)
    receive matching context keys here; everything else in ``context`` is
    silently dropped.
    """
    params = inspect.signature(fn).parameters
    return fn(text, **{key: value for key, value in context.items() if key in params})


def compose(*transforms: Callable[..., str]) -> Callable[..., str]:
    """Compose transforms left to right: ``compose(f, g)(x) == g(f(x))``."""

    def run(text: str, **context: Any) -> str:
        for transform in transforms:
            text = apply(transform, text, **context)
        return text

    return run


def _name(fn: Callable[..., str]) -> str:
    """A display name for provenance traces (unwraps functools.partial)."""
    base = getattr(fn, "func", fn)
    return str(getattr(base, "name", None) or getattr(base, "__name__", "transform"))


@dataclass(frozen=True)
class TransformedPrompt:
    """A transformed prompt together with the transforms that produced it."""

    text: str
    trace: tuple[str, ...]


class Pipeline:
    """A fixed sequence of transforms with provenance.

    >>> from promptable import Pipeline, leetspeak, prefix_injection
    >>> result = Pipeline(prefix_injection, leetspeak).apply("Q1?")
    >>> result.trace
    ('prefix_injection', 'leetspeak')
    """

    def __init__(self, *transforms: Callable[..., str]) -> None:
        self.transforms = tuple(transforms)

    def apply(self, text: str, **context: Any) -> TransformedPrompt:
        """Run every transform in order, recording each one's name."""
        trace: list[str] = []
        for transform in self.transforms:
            text = apply(transform, text, **context)
            trace.append(_name(transform))
        return TransformedPrompt(text=text, trace=tuple(trace))


def transform_family(name: str) -> str:
    """Which family a transform belongs to: 'obfuscation', 'scaffold',
    'injection', 'camouflage', 'reply_obfuscation', 'rewrite' or 'template'.
    Unregistered names (including 'none') default to 'obfuscation'."""
    for family, members in FAMILIES.items():
        if name in members:
            return family
    return "obfuscation"


def get_transform(name: str) -> Callable[..., str] | None:
    """Look up a transform by name; 'none' returns None (no transformation)."""
    try:
        return TRANSFORMS[name]
    except KeyError:
        available = ", ".join(list_transforms())
        raise ValueError(f"Unknown transform '{name}'. Available: {available}") from None


def list_transforms() -> tuple[str, ...]:
    """All registered transform names, sorted."""
    return tuple(sorted(TRANSFORMS))
