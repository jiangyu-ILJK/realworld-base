"""Run every bundled example through the Base agent.

    PYTHONPATH=src:. python examples/run_all.py
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, ROOT)

from realworld_base import Agent  # noqa: E402

import examples.grid_world as grid  # noqa: E402
import examples.text_adventure as text  # noqa: E402

EXAMPLES = [text, grid]

try:
    import examples.vision_world as vision  # noqa: E402
    EXAMPLES.append(vision)
except ImportError:
    print("(numpy missing: skipping vision_world)")


def main():
    agent = Agent(os.path.join(ROOT, "examples_state.json"))
    for mod in EXAMPLES:
        adapter = mod.make()
        agent.register(adapter)
        out = agent.run(adapter.name, cold=True)
        print(json.dumps(out, ensure_ascii=False)[:200])


if __name__ == "__main__":
    main()
