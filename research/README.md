# Research companion

These files are the study the base package was extracted from.
They are **not** required to use the package.

- `PAPER.md` — write-up: method, experiments, negative results, limitations.
- `REPORT.md` — 61-chapter lab notebook with every experiment, including the
  ones that failed.

Highlights relevant to the design of the base:

- no LLM in the core: removing it at runtime leaves 7 core capabilities intact;
- teacher scaling saturates: char-F1 0.44 → 0.50 from 10 → 50 demonstrations,
  then flat;
- drift poisons warm state: clean 1.00 → noisy 0.44 when cached primitives are
  reused without re-gating;
- capability-map gaps were `broken_task` / `missing_primitive`, never
  `missing_capability` — the bottleneck is the world, not the search.
