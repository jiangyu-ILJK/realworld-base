# Contributing

## Core is frozen

Anything in `src/realworld_base/core.py` is frozen at 0.1.x. To change it:

1. open an issue first;
2. include a **falsifier** — a test or experiment that fails today and would
   pass after the change;
3. update `docs/DESIGN.md` if the change touches gate/budget semantics.

## Adapters are the extension point

An adapter is any object with:

```python
name: str
def discover(self): ...
def curriculum(self): ...
def solve(self): ...
# optional: def predict_budget(self): ...
```

Rules:

- `discover` must not execute untrusted commands;
- `solve` returns a JSON-serializable result;
- adapters that execute commands/files must say so in their docstring.

## Tests

```bash
pip install -e ".[dev]"
PYTHONPATH=src python -m unittest discover -s tests -v
ruff check src tests examples
```

Every PR needs: a test for new behavior, a changelog entry, and a note on
whether it changes any reported number in `REPORT.md`.
