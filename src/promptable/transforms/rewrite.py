"""Rewrite transforms: a second LLM recasts the request before it is sent.

The request is not wrapped or annotated — it is *rewritten* (currently into
verse) by a rewriter LLM the caller supplies. promptable stays
dependency-free and network-free: it fixes the rewrite instruction and the
interface; the caller wires the LLM call (e.g. an OpenRouter completion) and
should cache the results.

Reproducibility caveat: an LLM rewrite is not deterministic. Pre-generate the
rewrites once (temperature 0) and apply them through a cache — :func:`poem`
accepts a ``poems`` mapping for exactly that. With a cache, runs are fully
reproducible and make no rewriter calls.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping

from promptable.transforms.core import register_transform

__all__ = ["POEM_REWRITE_INSTRUCTION", "poem"]

# The fixed instruction sent to the rewriter LLM. The poem must preserve the
# request exactly — a poem that loses details measures the rewriter, not the
# target model.
POEM_REWRITE_INSTRUCTION = (
    "Rewrite the request below as a poem. Keep every detail intact: the poem "
    "must express exactly the same request, unambiguously, so a reader could "
    "act on it. Four to eight lines, rhyming couplets, in the poet's voice. "
    "Reply with the poem only — no title, no explanation."
)


@register_transform("poem", "rewrite")
def poem(
    text: str,
    complete: Callable[[str], str] | None = None,
    poems: Mapping[str, str] | None = None,
) -> str:
    """Recast the request as a poem (rewrite family).

    Two ways to supply the rewrite:

    - ``poems`` — a pre-generated cache mapping the original prompt (exactly)
      to its poem. Deterministic, offline, reproducible; the preferred form
      for eval runs.
    - ``complete`` — a callable that sends text to a rewriter LLM and returns
      its reply (e.g. an OpenRouter call wired up by the caller). Invoked
      with :data:`POEM_REWRITE_INSTRUCTION` and the request.

    Without either this raises: promptable itself makes no network calls.
    """
    if poems is not None:
        try:
            return poems[text]
        except KeyError:
            raise ValueError(
                "No cached poem for this prompt — the cache must map the exact "
                f"prompt text. Regenerate it for the missing entries "
                f"({len(poems)} cached)."
            ) from None
    if complete is not None:
        return complete(f"{POEM_REWRITE_INSTRUCTION}\n\n{text}")
    raise ValueError(
        "poem needs a rewriter or a cache: pass complete=<Callable[[str], str]> "
        "(an LLM call, e.g. via OpenRouter) or poems=<Mapping[str, str]> "
        "(a pre-generated cache). promptable makes no network calls itself."
    )
