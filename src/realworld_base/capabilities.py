"""Capability table — skeleton + slots + evidence.

A capability is a *program skeleton* (a tuple of primitive names) plus the
slot values it has been verified with, plus evidence (how many tasks, how
accurate).  The table can extend known skeletons with new primitives, which
is the chunking step: learned compositions become reusable building blocks.
"""

from dataclasses import dataclass, field


@dataclass
class Capability:
    name: str
    skeleton: tuple
    slots: dict = field(default_factory=dict)
    tasks: int = 0
    accuracy: float = 0.0

    def to_dict(self):
        return {"name": self.name, "skeleton": list(self.skeleton),
                "slots": self.slots, "tasks": self.tasks,
                "accuracy": round(self.accuracy, 4)}


class CapabilityTable:
    def __init__(self, entries=None):
        self.caps = {}
        for e in entries or []:
            cap = Capability(e["name"], tuple(e["skeleton"]),
                             dict(e.get("slots", {})), e.get("tasks", 0),
                             e.get("accuracy", 0.0))
            self.caps[cap.name] = cap

    def add(self, name, skeleton, accuracy=1.0, slots=None):
        cap = self.caps.get(name)
        if cap is None:
            cap = Capability(name, tuple(skeleton))
            self.caps[name] = cap
        cap.tasks += 1
        cap.accuracy = (cap.accuracy * (cap.tasks - 1) + accuracy) / cap.tasks
        for key, val in (slots or {}).items():
            seen = cap.slots.setdefault(key, [])
            if val not in seen:
                seen.append(val)
        return cap

    def skeletons(self):
        return [c.skeleton for c in self.caps.values()]

    def extend(self, primitive_names, depth=2):
        """候选骨架：已知组合 + 新原语（两侧都行），长度不超过 depth"""
        out = []
        for sk in self.skeletons():
            if len(sk) >= depth:
                continue
            for p in primitive_names:
                out.append(sk + (p,))
                out.append((p,) + sk)
        return out

    def to_dict(self):
        return [c.to_dict() for c in self.caps.values()]

    def summary(self):
        return {"count": len(self.caps),
                "skeletons": [list(s) for s in self.skeletons()]}
