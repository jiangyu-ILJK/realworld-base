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

## Unified agent — synthesis, evidence, triage

`UnifiedAgent` (`unified.py`) closes the loop over *programs*:

```
primitives → programs (skeletons) → gate → capability table → gaps → repair
```

- `CapabilityTable` (`capabilities.py`) stores accepted skeletons plus the
  slot values they were verified with and their evidence (tasks, accuracy).
  Known skeletons are extended with primitives — chunking — so deeper tasks
  become shallow again.
- `triage.py` classifies a failure as `broken_task`, `missing_primitive`, or
  `gate_too_strict` by comparing the best reference score against a
  shuffled-label baseline.
- Before declaring a gap, two cheap checks run:
  * **duplicate conflict** — the same input with two different labels means the
    labels are broken, no search needed;
  * **depth probe** — enumerate depth+1 programs (bounded) and require an exact
    fit on train and held-out. Random labels fit N samples with probability
    `1/L^N`, so a hit means "deeper synthesis needed", not "broken".
- `repair()` retries with a larger synthesis depth; on success the recorded
  gap is marked resolved.

Try it: `realworld demo` (toy world) and `realworld capabilities`.

## Adapters

`discover / curriculum / solve` (+ optional `predict_budget`).
The core does not import adapters; examples are scripts, not package internals.

## Where 10 KB goes

| file | bytes |
|---|---|
| `core.py` | ~5.2 KB |
| `capabilities.py` | ~1.7 KB |
| `triage.py` | ~0.6 KB |
| `unified.py` | ~3.6 KB |
| `cli.py` | ~2.5 KB |
| `__init__.py` | ~0.3 KB |

Everything else (worlds, LLM rendering, benchmarks) is outside and optional.
