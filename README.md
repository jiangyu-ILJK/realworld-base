# Realworld Base

**A 10 KB loop for capability acquisition in unknown worlds — no LLM, no gradients.**

Realworld Base is the smallest thing we found that still *learns*: it discovers
what a world offers, practices on simple tasks, gates what it can actually do,
and remembers everything (capabilities, budgets, and failures) in one JSON file.

It is **not** an AGI claim. It is the smallest *complete loop* we could isolate
from a larger research program, published so the loop itself can be tested,
criticized, and replaced.

## Install

```bash
pip install -e .
pip install -e ".[examples]"   # numpy, for the vision example
```

## 30-second demo

```bash
realworld run --adapter examples.text_adventure:make --state /tmp/rw.json
realworld run --adapter examples.grid_world:make     --state /tmp/rw.json
realworld status --state /tmp/rw.json
```

Each example prints what the agent discovered and whether it solved the task.
The agent sees only observations — never the map, labels, or source.

## The four pieces

| piece | what it does |
|---|---|
| `Gate` | accepts a hypothesis only if labels are non-trivial, training is perfect, and held-out ≥ threshold |
| `predict_budget` | how many probes are needed, from the smallest disagreement between hypotheses |
| `State` | one JSON: capabilities, budgets, results, gaps (negative knowledge) |
| `Agent` | the discover → curriculum → solve loop, with errors recorded instead of crashing |

Everything else is an **adapter**: implement `discover / curriculum / solve` and
register it. The core never executes anything, never calls a model, and has no
dependencies outside the standard library.

## Why no LLM

We measured it (`docs/DESIGN.md`): with an LLM removed at runtime, every core
capability above still runs; the only thing that collapses is fluent language
generation. So language is a *surface* here, not the substrate. You can attach
an LLM to render verified facts, but the facts must come from the world.

## Examples

- `examples/text_adventure.py` — partial observability, language grounding, search
- `examples/grid_world.py` — tactile 3×3 sensing, symbol discovery, exploration
- `examples/vision_world.py` — primitive selection under a gate (needs numpy)
- `examples/run_all.py` — run everything through the agent

## Status

`0.1.0`: the core is frozen; adapter interface is stable. See `ROADMAP.md` for
the five milestones toward a general agent, each with a measurable criterion and
a falsifier.

## Citation

If you use this, cite the repository and the companion report
(`research/REPORT.md`, 61 experiments, including negative results).

## License

MIT. Adapters may execute real commands — treat them as untrusted code.
