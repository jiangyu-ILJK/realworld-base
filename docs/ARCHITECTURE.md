# Architecture

Four pieces, each replacing one assumption.

## Gate — what counts as "can"

A hypothesis is accepted only if:

1. the labels are **non-trivial** (at least two classes) — otherwise everything fits;
2. training accuracy is **exactly 1.0**;
3. held-out accuracy is **≥ 0.9**.

The threshold is not neutral: in our daemon experiments, 0.85 accepted vline/red
but rejected symmetry/count at 0.87–0.90. Choosing a threshold *is* choosing
which capabilities the system admits it has.

## Budget — how much to probe

`predict_budget(d_min) = ceil(log(0.05) / log(d_min))`

where `d_min` is the smallest disagreement between candidate hypotheses on
unlabeled samples. It over-estimates (independence assumption) but never
under-probes: 8/8 tasks in our transfer experiments.

## State — memory, including failure

One JSON: `modalities[*]` holds capabilities, budget, results, errors;
`gaps[*]` holds negative knowledge (`missing_primitive`, `broken_task`,
`missing_capability`, resolved/unresolved, and the repair).

New worlds do not get a new store; they get a new key.

## Agent — the loop

```
discover → curriculum → solve → persist (always)
```

Errors are recorded in `errors[]`; the loop never crashes on an adapter.

## Adapters

`discover / curriculum / solve` (+ optional `predict_budget`).
The core does not import adapters; examples are scripts, not package internals.

## Where 10 KB goes

| file | bytes |
|---|---|
| `core.py` | ~5.2 KB |
| `cli.py` | ~1.5 KB |
| `__init__.py` | ~0.2 KB |

Everything else (worlds, LLM rendering, benchmarks) is outside and optional.
