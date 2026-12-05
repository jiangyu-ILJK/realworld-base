"""Example: a tiny text-adventure world (no dependencies).

    python examples/text_adventure.py

The agent parses exits/items from the observation text and searches for the
treasure. It never sees the full map.
"""

from collections import deque

ROOMS = {
    "hall": {"exits": {"north": "library", "east": "kitchen"}},
    "library": {"exits": {"south": "hall"}},
    "kitchen": {"exits": {"west": "hall", "north": "cellar"}},
    "cellar": {"exits": {"south": "kitchen", "east": "vault"},
               "locked": {"east"}},
    "vault": {"exits": {"west": "cellar"}},
}
ITEMS = {"hall": [], "library": ["key"], "kitchen": [],
         "cellar": [], "vault": ["treasure"]}


class World:
    def __init__(self):
        self.room = "hall"
        self.inv = []
        self.unlocked = set()
        self.items = {k: list(v) for k, v in ITEMS.items()}

    def clone(self):
        w = World()
        w.room, w.inv = self.room, list(self.inv)
        w.unlocked = set(self.unlocked)
        w.items = {k: list(v) for k, v in self.items.items()}
        return w

    def observe(self):
        r = ROOMS[self.room]
        exits = ", ".join(sorted(r["exits"]))
        items = ", ".join(self.items[self.room]) or "nothing"
        inv = ", ".join(self.inv) or "empty"
        return "room: %s\nexits: %s\nitems: %s\ninventory: %s" % (
            self.room, exits, items, inv)

    def step(self, cmd):
        op, _, arg = cmd.partition(" ")
        if op == "go":
            r = ROOMS[self.room]
            if arg not in r["exits"]:
                return "no exit"
            if arg in r.get("locked", set()) and (self.room, arg) not in \
                    self.unlocked:
                return "locked"
            self.room = r["exits"][arg]
            return "ok"
        if op == "take":
            if arg in self.items[self.room]:
                self.items[self.room].remove(arg)
                self.inv.append(arg)
                return "ok"
            return "no item"
        if op == "unlock":
            if "key" in self.inv and ("cellar", "east") not in self.unlocked:
                self.unlocked.add(("cellar", "east"))
                return "ok"
            return "cannot"
        return "?"


def parse_exits(obs):
    line = [ln for ln in obs.splitlines() if ln.startswith("exits:")][0]
    return [d.strip() for d in line.split(":", 1)[1].split(",") if d.strip()]


def parse_items(obs):
    line = [ln for ln in obs.splitlines() if ln.startswith("items:")][0]
    v = line.split(":", 1)[1].strip()
    return [] if v == "nothing" else [i.strip() for i in v.split(",")]


def explore():
    start = World()
    q = deque([(start, 0, [])])
    seen = set()
    while q:
        w, n, plan = q.popleft()
        obs = w.observe()
        if "treasure" in w.inv:
            return True, n, plan
        sig = (w.room, tuple(sorted(w.inv)), tuple(sorted(w.unlocked)),
               tuple(sorted((k, tuple(v)) for k, v in w.items.items())))
        if sig in seen:
            continue
        seen.add(sig)
        acts = ["go " + d for d in parse_exits(obs)]
        acts += ["take " + i for i in parse_items(obs)]
        if "key" in w.inv:
            acts.append("unlock")
        for a in acts:
            nxt = w.clone()
            if nxt.step(a) in ("no exit", "no item", "cannot"):
                continue
            q.append((nxt, n + 1, plan + [a]))
    return False, 0, []


class Adapter:
    name = "text_adventure"

    def discover(self):
        obs = World().observe()
        return {"exits": parse_exits(obs), "items": parse_items(obs)}

    def curriculum(self):
        return [{"task": "take treasure"}]

    def solve(self):
        ok, steps, plan = explore()
        return {"solved": ok, "steps": steps, "plan": plan}


make = lambda: Adapter()  # noqa: E731


if __name__ == "__main__":
    a = Adapter()
    print("discover:", a.discover())
    print("solve:", a.solve())
