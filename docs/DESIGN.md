# Design notes: what we measured, including what failed

These are the findings behind keeping the core model-free and language-free.
All numbers come from the companion report (`REPORT.md`, 61 experiments).

## 1. Weaning: the core survives without an LLM

Every core capability was re-run with no model call at runtime:

| capability | result |
|---|---|
| vision primitive selection | 4/4 |
| audio tasks (clean / SNR10) | 8/8 |
| grid exploration | 4/4 |
| text adventure | 1/1 |
| real code repair | 4/4 |
| PDF extractive summary | 17/20 sentences verbatim |
| narrow renderer (EN→ZH) | char-F1 0.44 |
| fluent Chinese generation | **0** (needs a model) |

So: **language is a surface, not the substrate.** Facts must come from the
world; wording may come from a model, gated by grounding.

## 2. Teacher scaling saturates fast

With an LLM designing bilingual templates and generating demos:

| demos | EM | templates | combined |
|---|---|---|---|
| 10 | 0.151 | 0.426 | 0.442 |
| 50 | 0.262 | 0.426 | 0.503 |
| 200 | 0.283 | 0.426 | 0.495 |
| 1000 | 0.248 | 0.426 | 0.474 |

Data helps alignment, then plateaus (~0.50): the ceiling is method (no syntax),
not corpus size. Templates stay constant because they are not learned.

## 3. Negative knowledge matters

- Distribution drift turns warm state toxic: clean 1.00 → noisy 0.44 when
  cached primitives are reused; re-gating with in-distribution fitting → 0.65–0.68.
- Broken tasks must be recorded, not retried: label-inconsistent tasks are
  detected because no primitive gets close to the gate.
- Culture transfer saves *search budget*, not wall-clock: 476 → 40 evaluations.

## 4. Why the core does not search harder

In the capability map, no gap was classified `missing_capability`; every gap was
`broken_task` or `missing_primitive`. The bottleneck is the world's learnability
and primitive coverage, not search.

## 5. Non-goals

- open-ended goal generation (not implemented);
- continual learning without forgetting (only partial: re-gating, no replay);
- scale beyond tens of tools/tasks per world.

See `ROADMAP.md` for the milestones that would test these.
