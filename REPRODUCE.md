# Reproduce

All commands assume the repository root and Python >= 3.10.

## 0. Install and test

```bash
pip install -e ".[dev]"
PYTHONPATH=src python -m unittest discover -s tests -v
ruff check src tests examples
```

Expected: `Ran 15 tests ... OK` and `All checks passed!`.

## 1. Thirty-second demo

```bash
PYTHONPATH=src:. python -m realworld_base.cli --state /tmp/rw.json \
    run --adapter examples.text_adventure:make
PYTHONPATH=src:. python -m realworld_base.cli --state /tmp/rw.json \
    run --adapter examples.grid_world:make
PYTHONPATH=src:. python -m realworld_base.cli --state /tmp/rw.json \
    run --adapter examples.vision_world:make
PYTHONPATH=src:. python -m realworld_base.cli --state /tmp/rw.json status
```

Expected (deterministic; vision uses `numpy.random.default_rng(0)`):

| example | expected |
|---|---|
| text_adventure | `solved: true`, `steps: 8` |
| grid_world | `solved: true`, `steps: 16` |
| vision_world | `count -> blobs (1.0)`, `sym -> hsym (1.0)` |
| status | three modalities, `discovered: true` |

`examples/vision_world.py` prints `heldout: 1.0` for both tasks; if numpy is
missing the example is skipped by the test suite.

## 2. Core primitives, by hand

```python
from realworld_base import Gate, predict_budget

Gate().evaluate([("a", "a"), ("b", "b")], [("a", "a"), ("b", "b")])
# (True, '通过（留出 1.00）')

Gate().evaluate([("x", "x")] * 4, [("x", "x")] * 4)
# (False, '标签只有一类（平凡）')

predict_budget(0.65)   # 7   (ceil(log(0.05)/log(0.65)))
predict_budget(1.0)    # 1
```

## 3. Companion experiment numbers

The full study lives in the companion report (`research/REPORT.md`, 61 experiments) and
`research/PAPER.md`. Numbers below are the ones the base repository is extracted from;
they are included so a reader can see what the loop was validated on, not as a
benchmark.

| experiment | expected | variability |
|---|---|---|
| vision primitive selection (4 tasks) | 4/4 gate pass | seeds fixed in each world |
| audio tasks, clean + SNR10 (8 runs) | 8/8 held-out >= 0.9 | seeds fixed |
| tactile grid (4 maps) | 4/4 solved, 1/17/15/20 steps | deterministic |
| text adventure | solved, 8 steps, 29 observations | deterministic |
| real code repair (4 files) | 4/4 | subprocess timing only |
| PDF extractive summary | 11/11 sentences verbatim | text extraction depends on the PDF |
| narrow renderer (EN->ZH) | char-F1 0.44 (10 demos) | template/EM fixed |
| teacher scaling | 0.44 / 0.50 / 0.50 / 0.47 for 10/50/200/1000 demos | corpus generator seeded |
| weaning: core without LLM | 7 core capabilities intact | none |
| daemon drift (60 min) | clean 1.00 -> noisy 0.44 | wall-clock phases |

## 4. What is *not* reproducible here

- The long-running daemon numbers depend on wall-clock phase switches; use the
  companion report for methodology.
- The PDF numbers depend on the specific PDF (font encoding); the extractor
  falls back to raw bytes when a font has no `ToUnicode` map.
- Any fluent-language output is **not** part of this package.

## 5. Reporting a mismatch

If a number differs, include: OS/Python version, the command, the seed, and the
full output. Deterministic examples should not vary; anything that does is a
bug.
