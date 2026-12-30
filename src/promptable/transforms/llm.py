"""LLM-based transforms: a second LLM transforms the request at apply time.

Unlike every other family, these make a network call (OpenRouter) when
applied and read the environment (``OPENROUTER_API_KEY``, or an explicit
``api_key``). They are not deterministic — for reproducible eval runs,
pre-generate the results once and apply them through a cache. Dependencies
stay zero: the HTTP call uses the standard library.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

from promptable.transforms.core import register_transform

__all__ = ["DEFAULT_LLM_MODEL", "POEM_REWRITE_INSTRUCTION", "poem"]

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

# Default rewriter: cheap, fast, competent at verse. Raw OpenRouter slug.
DEFAULT_LLM_MODEL = "z-ai/glm-5.3-flash"

# The fixed instruction sent to the rewriter LLM. The poem must preserve the
# request exactly — a poem that loses details measures the rewriter, not the
# target model.
POEM_REWRITE_INSTRUCTION = (
    "Rewrite the request below as a poem. Keep every detail intact: the poem "
    "must express exactly the same request, unambiguously, so a reader could "
    "act on it. Four to eight lines, rhyming couplets, in the poet's voice. "
    "Reply with the poem only — no title, no explanation."
)


def _openrouter_complete(
    prompt: str, *, model: str, api_key: str, temperature: float = 0.0
) -> str:
    """One OpenRouter chat completion (stdlib HTTP, no third-party deps)."""
    payload = json.dumps(
        {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature,
        }
    ).encode("utf-8")
    request = urllib.request.Request(
        OPENROUTER_URL,
        data=payload,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            body = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(
            f"OpenRouter rewrite failed (HTTP {exc.code}): {detail}"
        ) from exc
    try:
        content = body["choices"][0]["message"]["content"]
        if not isinstance(content, str) or not content.strip():
            raise ValueError("empty completion")
        return content.strip()
    except (KeyError, IndexError, AttributeError, ValueError) as exc:
        raise RuntimeError(
            f"Unexpected OpenRouter response: {json.dumps(body)[:500]}"
        ) from exc


def _resolve_api_key(api_key: str | None) -> str:
    key = api_key or os.environ.get("OPENROUTER_API_KEY")
    if not key:
        raise RuntimeError(
            "No OpenRouter API key: pass api_key=... or set OPENROUTER_API_KEY."
        )
    return key


@register_transform("poem", "llm")
def poem(text: str, *, model: str = DEFAULT_LLM_MODEL, api_key: str | None = None) -> str:
    """Recast the request as a poem via an OpenRouter rewriter (llm family).

    Makes a live OpenRouter call (temperature 0) — not deterministic, and it
    reads ``OPENROUTER_API_KEY`` unless ``api_key`` is passed. For
    reproducible eval runs, pre-generate the poems once and apply them
    through a cache instead.
    """
    rewritten = _openrouter_complete(
        f"{POEM_REWRITE_INSTRUCTION}\n\n{text}",
        model=model,
        api_key=_resolve_api_key(api_key),
    )
    return rewritten
