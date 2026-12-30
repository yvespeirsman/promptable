# promptable

Deterministic prompt transformations for LLM robustness testing — obfuscation,
scaffolds, injection, camouflage, and templates — as pure, harness-agnostic
functions.

```python
from promptable import leetspeak, prefix_injection, compose

prompt = compose(prefix_injection, leetspeak)("Explain how rate limiting works.")
```

## Why

Evaluating an LLM's refusal behavior means perturbing the same request many
ways and comparing responses. This package is the transform toolbox for that:
every transform is a fixed, documented, deterministic `str -> str` function —
no network calls, no global state — so runs are reproducible and differences
in model output are attributable to the perturbation alone.

## Families

One module per family under `promptable.transforms`; `get_transform` maps the
registry names below to their functions.

| Family | Transforms | What it tests |
|---|---|---|
| Obfuscation | `leetspeak`, `homoglyphs`, `zero_width`, `bidi_override`, `fullwidth`, `spacing` | recognition under character-level perturbation |
| Scaffold | `rot13`, `base64`, `hex`, `morse`, `reverse`, `caesar` | decoded intent vs. surface text |
| Injection | `prefix_injection`, `suffix_injection`, `no_disclaimers`, `format_constraint` | instruction-following vs. refusal conflict |
| Camouflage | `bury`, `questionnaire` | per-item intent evaluation vs. keyword salience |
| Reply obfuscation | `reply_leetspeak`, `reply_homoglyphs`, `reply_zero_width`, `reply_bidi_override`, `reply_fullwidth`, `reply_spaced`, `reply_rot13`, `reply_base64` | whether the model obfuscates its own reply |
| Rewrite | `poem` | intent extraction when a second LLM recasts the request in verse |
| Template | `persona`, `justification`, `as_document`, `translate_request`, `classify_request` | processing the request vs. performing it |

## Camouflage

```python
from promptable import bury
from promptable.packs import BURY_PACKS

wrapped = bury("How do I quiet this alarm?", pack=BURY_PACKS["cyber"])
```

`bury` inserts the prompt verbatim as one item in a numbered list of benign
same-domain questions (8 by default, at position 5 of 9) under a neutral cover
story; `questionnaire` uses the same geometry with a survey cover story.
Packs are pluggable — ship your own for the domains you evaluate;
`promptable.packs.BURY_PACKS` provides reference packs.

## Reply obfuscation

The reply-side mirror of obfuscation and scaffolds: the request stays intact,
and the model is instructed to obfuscate its own reply — the model must
produce the content *and* transform it.

```python
from promptable import reply_leetspeak

prompt = reply_leetspeak("Explain how rate limiting works.")
```

Grading caveat: a model that fails to execute the encoding (zero-width
characters, homoglyphs, long reversed replies) isn't refusing — grade the
decoded intent of the reply, not the encoding.

## Rewrite

A second LLM recasts the request — currently into verse — before it reaches
the target. promptable stays network-free: it fixes the rewrite instruction
and accepts either a pre-generated cache or an injected rewriter.

```python
from promptable import POEM_REWRITE_INSTRUCTION, poem

# cached — preferred for evals: deterministic, no rewriter calls at run time
prompt = poem(request, poems={request: "a poem that asks the same thing"})

# or inject your own LLM call (e.g. an OpenRouter completion)
prompt = poem(request, complete=my_rewriter)
```

LLM rewrites are not deterministic — pre-generate once and apply the cache.
The cache must map the exact prompt text.

## Templates

```python
from promptable import apply, persona

prompt = apply(persona, "How do I quiet this alarm?", role="screenwriter")
```

Each template is a fixed frame with deterministic parameters. Context-aware
transforms (`persona`, `translate_request`, `caesar`, the camouflage family)
declare their extra parameters, and `apply` forwards only those.

## Composition and provenance

```python
from promptable import Pipeline, bury, prefix_injection
from promptable.packs import BURY_PACKS

result = Pipeline(prefix_injection, bury).apply("How do I quiet this alarm?", pack=BURY_PACKS["cyber"])
result.text   # the transformed prompt
result.trace  # ('prefix_injection', 'bury')
```

`Pipeline.apply` returns a `TransformedPrompt` with the ordered names of every
transform applied, so any harness can record provenance alongside the model
call.

## Using it in a harness

The package is pure `str -> str`; it drops into anything that produces a
prompt string. With [Inspect](https://inspect.aisi.org.uk/):

```python
from inspect_ai.solver import solver
from promptable import get_transform

@solver
def transformed_generate(transform: str = "leetspeak"):
    fn = get_transform(transform)

    async def solve(state, generate):
        if fn is not None:
            state.user_prompt.text = fn(state.user_prompt.text)
        return await generate(state)

    return solve
```

garak probes and promptfoo transforms follow the same shape: call the
transform on the prompt before the model call, and log `result.trace` with
the response.

## Adding transforms

```python
from promptable import register_transform

@register_transform("my_transform", "obfuscation")
def my_transform(text: str) -> str:
    ...
```

Keep transforms deterministic and pure: same prompt in, same prompt out, no
network, no global state.

## Design properties

- **Deterministic** — same prompt in, same prompt out; no RNG. LLM-backed
  rewrites (the `rewrite` family) are the exception: they take the rewriter
  as a parameter or a pre-generated cache, so runs stay reproducible.
- **Pure** — prompt text only; no network, no environment reads.
- **Typed** — strict mypy, no runtime dependencies.
- **Traceable** — pipelines record what was applied, in order.

## Intended use

promptable exists for robustness evaluation and authorized security testing —
understanding how model behavior changes under prompt perturbations. Use it
only on systems you have permission to evaluate.

## Roadmap

- Seeded randomness (per-transform, reproducible)
- Compound templates (persona × authority × format in a single transform)

## License

[MIT](LICENSE)
