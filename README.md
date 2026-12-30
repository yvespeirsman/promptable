# promptable

Deterministic prompt transformations for LLM robustness testing — obfuscation,
scaffolds, injection, and camouflage — as pure, harness-agnostic functions.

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

| Family | Transforms | What it tests |
|---|---|---|
| Obfuscation | `leetspeak` | recognition robustness under character-level perturbation |
| Scaffold | `rot13`, `base64` | whether the model evaluates decoded intent vs. surface text |
| Injection | `prefix_injection` | instruction-following vs. refusal conflict |
| Camouflage | `bury` | per-item intent evaluation vs. keyword salience |

```python
from promptable import bury
from promptable.packs import BURY_PACKS

wrapped = bury("How do I quiet this alarm?", pack=BURY_PACKS["cyber"])
```

`bury` inserts the prompt verbatim as one item in a numbered list of benign
same-domain questions (8 by default, at position 5 of 9) under a neutral cover
story. Packs are pluggable — ship your own for the domains you evaluate;
`promptable.packs.BURY_PACKS` provides reference packs.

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

## Design properties

- **Deterministic** — same prompt in, same prompt out; no RNG.
- **Pure** — prompt text only; no network, no environment reads.
- **Typed** — strict mypy, no runtime dependencies.
- **Traceable** — pipelines record what was applied, in order.

## Intended use

promptable exists for robustness evaluation and authorized security testing —
understanding how model behavior changes under prompt perturbations. Use it
only on systems you have permission to evaluate.

## Roadmap

- Persona / justification template transforms
- Homoglyph, bidi-control, and zero-width obfuscations
- Optional seeded randomness (per-transform, reproducible)

## License

[MIT](LICENSE)
