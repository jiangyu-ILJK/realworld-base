"""Realworld Base CLI.

    realworld status
    realworld run --adapter examples.text_adventure:make
    realworld run --adapter examples.grid_world:make --cold
"""

import argparse
import importlib
import json
import os

from . import __version__
from .core import Agent

DEFAULT_STATE = os.path.join(os.getcwd(), "realworld_state.json")


def load_adapter(spec):
    if ":" not in spec:
        raise SystemExit("adapter spec must be module:factory")
    mod_name, attr = spec.split(":", 1)
    mod = importlib.import_module(mod_name)
    factory = getattr(mod, attr)
    return factory()


def cmd_status(args):
    agent = Agent(args.state)
    print(json.dumps(agent.state.summary(), ensure_ascii=False, indent=1))


def cmd_version(args):
    print(__version__)


def cmd_run(args):
    agent = Agent(args.state)
    adapter = load_adapter(args.adapter)
    agent.register(adapter)
    out = agent.run(adapter.name, cold=args.cold)
    print(json.dumps(out, ensure_ascii=False, default=str)[:400])


def cmd_capabilities(args):
    agent = Agent(args.state)
    from .capabilities import CapabilityTable
    table = CapabilityTable(agent.state.data.get("capabilities"))
    print(json.dumps(table.summary(), ensure_ascii=False, indent=1))


def cmd_demo(args):
    """Run the unified loop on a tiny toy world (discover → synthesize →
    gate → triage → repair)."""
    import random

    from .unified import UnifiedAgent

    agent = UnifiedAgent(args.state)
    agent.register("inc", lambda x: x + 1)
    agent.register("dbl", lambda x: x * 2)
    agent.register("neg", lambda x: -x)

    def data(fn, n=10, seed=1):
        rng = random.Random(seed)
        return [(x, fn(x)) for x in (rng.randint(-5, 5) for _ in range(n))]

    results = []
    results.append(agent.fit("inc", data(lambda x: x + 1),
                             data(lambda x: x + 1, n=12, seed=2)))
    results.append(agent.fit("compose", data(lambda x: (x + 1) * 2),
                             data(lambda x: (x + 1) * 2, n=12, seed=2)))
    deep = lambda x: -((x + 1) * 2)  # noqa: E731
    results.append(agent.fit("deep", data(deep), data(deep, n=12, seed=2)))
    results.append(agent.repair("deep", data(deep), data(deep, n=12, seed=2)))
    print(json.dumps({"results": results, "report": agent.report()},
                     ensure_ascii=False, default=str)[:900])


def main(argv=None):
    ap = argparse.ArgumentParser(prog="realworld")
    ap.add_argument("--state", default=DEFAULT_STATE,
                    help="path to the persistent state file")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("status")
    p.set_defaults(fn=cmd_status)

    p = sub.add_parser("version")
    p.set_defaults(fn=cmd_version)

    p = sub.add_parser("run")
    p.add_argument("--adapter", required=True,
                   help="module:factory returning discover/curriculum/solve")
    p.add_argument("--cold", action="store_true")
    p.set_defaults(fn=cmd_run)

    p = sub.add_parser("capabilities")
    p.set_defaults(fn=cmd_capabilities)

    p = sub.add_parser("demo")
    p.set_defaults(fn=cmd_demo)

    args = ap.parse_args(argv)
    args.fn(args)


if __name__ == "__main__":
    main()
