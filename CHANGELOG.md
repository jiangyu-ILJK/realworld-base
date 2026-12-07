# Changelog

## 0.3.0 (2026-12-07)

- Research companion updated to 83 chapters: grounding and transfer, measured.
  Four AGI criteria now carry numbers: few-shot new algorithms with a learned
  prior (18/20 vs 11/20), three-level transfer (order −67% destructive
  actions, schema −56% IO, knowledge −98.6% IO), continual learning
  (coverage sets accuracy, abstraction sets cost), and self-set goals
  (abstraction goals −42.5% IO vs +1 task for coverage goals).
- New `docs/SYNTHESIS.md`: consolidated findings, mechanism inventory with
  boundaries, three laws (strategy vs representation, coverage vs
  abstraction, prior as ordering only), open problems, reproduction entry.
- No API or behavior changes in `src/`; this release is the research
  companion and documentation.


## 0.2.0 (2026-12-05)

- Unified agent loop (`UnifiedAgent`): primitives → programs → capability
  table (skeleton + slots + evidence) → gate → gap triage → repair by
  increasing synthesis depth.
- Gap triage now checks **duplicate conflicts** (same input, different label
  → broken) and runs a bounded **depth probe** (exact fit at depth+1 on
  train and held-out; random labels fit N samples with probability 1/L^N)
  before declaring a task broken.
- New modules: `capabilities.py` (CapabilityTable), `triage.py`
  (broken_task / missing_primitive / gate_too_strict), `unified.py`.
- CLI: `realworld capabilities` (table summary) and `realworld demo`
  (end-to-end toy loop).
- Tests: `tests/test_unified.py` covers discover, synthesize, repair and
  broken-task triage.
- Research companion updated to 82 chapters (gate audit, depth probe,
  self-invented diagnostics, adversarial self-play).

## 0.1.6 (2026-12-05)

- Research companion updated to 75 chapters: M5 scale (1000 tools, 1000 cells),
  open-ended goals (propose-fail-extend-cache loop), gap triage in the daemon,
  and the NL -> machine-IR bridge (execution-verified lexicon).

## 0.1.5 (2026-12-05)

- Research companion updated to 72 chapters: M1 x M3 synthesis (composition,
  depth-3 pruning, chunking, parameterized multi-slot macros), M5 autonomy
  (single- and cross-world goal selection), gap triage in the daemon, and the
  newkinds retest (0.000 -> 0.999 with task fix + candidate variants).

## 0.1.4 (2026-12-05)

- Research companion: M2 skill transfer (snapshot policy, 0.30 -> 0.00 damage),
  M3 language-as-thought (order 1.00 vs 0.00, composition 1.00 vs 0.38,
  machine-language mapping opcode 5/5 + atoms 7/7, nested 8/8).

## 0.1.3 (2026-12-05)

- Research companion updated: self-tasks/probes (3.16), M1/M4 status (3.17),
  roadmap status, and the stale-reuse correction.

## 0.1.2 (2026-12-05)

- Strip UTF-8 BOM from edited files (fixes CI install of 0.1.1).

## 0.1.1 (2026-12-05)

- Add `research/` companion: `PAPER.md`, `REPORT.md` (61 experiments), index.
- Point README/REPRODUCE at the bundled research documents.

## 0.1.0 (2026-12-05)

Initial public base.

- `Gate`: non-trivial labels, train-perfect, held-out threshold.
- `predict_budget`: probe count from smallest hypothesis disagreement.
- `State`: single-file persistent state (capabilities, budgets, results, gaps).
- `Agent`: discover → curriculum → solve loop; errors recorded, never crash.
- Examples: text adventure, tactile grid, vision primitives.
- Tests: core (no deps), examples (subprocess).
- CLI: `realworld status|version|run`.
