# Changelog

## 0.1.0 (2026-12-05)

Initial public base.

- `Gate`: non-trivial labels, train-perfect, held-out threshold.
- `predict_budget`: probe count from smallest hypothesis disagreement.
- `State`: single-file persistent state (capabilities, budgets, results, gaps).
- `Agent`: discover → curriculum → solve loop; errors recorded, never crash.
- Examples: text adventure, tactile grid, vision primitives.
- Tests: core (no deps), examples (subprocess).
- CLI: `realworld status|version|run`.
