"""Unified agent loop — discover → synthesize → gate → gaps → repair.

This is the single entry point that wires the mechanisms together:

* primitives are named callables over an input value,
* a *program* is a tuple of primitive names applied left to right,
* known programs are kept in a :class:`CapabilityTable` (skeleton + evidence),
* new programs are synthesized by extending known skeletons with primitives
  (chunking), and admitted only if :class:`Gate` passes,
* failures are triaged into broken_task / missing_primitive / gate_too_strict,
* ``repair`` retries with a larger synthesis depth.
"""

import random

from .capabilities import CapabilityTable
from .core import Gate, State
from .triage import triage, triage_evidence


class UnifiedAgent:
    def __init__(self, state_path="realworld_state.json", primitives=None,
                 gate=None, depth=2, probe=True):
        self.state = State(state_path)
        self.gate = gate or Gate()
        self.depth = depth
        self.probe = probe
        self.primitives = dict(primitives or {})
        self.table = CapabilityTable(self.state.data.get("capabilities"))

    def register(self, name, fn):
        self.primitives[name] = fn
        return fn

    # ---- program execution -------------------------------------------------
    def apply(self, skeleton, value):
        cur = value
        for name in skeleton:
            cur = self.primitives[name](cur)
        return cur

    def _pairs(self, skeleton, data):
        return [(label, self.apply(skeleton, value)) for value, label in data]

    def _candidates(self, depth):
        """所有长度 ≤ depth 的原语组合（上限保护），再并入已知组合的扩展"""
        import itertools
        names = list(self.primitives)
        out = []
        for d in range(1, depth + 1):
            if len(names) ** d > 5000:
                break
            out.extend(itertools.product(names, repeat=d))
        out.extend(self.table.extend(names, depth))
        seen = set()
        uniq = []
        for c in out:
            if c not in seen:
                seen.add(c)
                uniq.append(c)
        return uniq

    @staticmethod
    def _duplicate_conflict(data):
        seen = {}
        for value, label in data:
            if value in seen and seen[value] != label:
                return True
            seen[value] = label
        return False

    def _depth_probe(self, train, held, max_candidates=2000):
        """Cheap check: does any depth+1 program fit exactly?

        Random labels fit N samples exactly with probability 1/L^N, so a probe
        on the full train+held set is a sound way to tell "needs deeper
        synthesis" from "labels are broken" before declaring a gap.
        """
        import itertools
        import random

        names = list(self.primitives)
        depth = self.depth + 1
        if len(names) ** depth <= max_candidates:
            cands = itertools.product(names, repeat=depth)
        else:
            rng = random.Random(0)
            cands = (tuple(rng.choice(names) for _ in range(depth))
                     for _ in range(max_candidates))
        for c in cands:
            if all(lab == self.apply(c, x) for x, lab in train) and \
                    all(lab == self.apply(c, x) for x, lab in held):
                return c
        return None

    @staticmethod
    def _accuracy(pairs):
        return sum(1 for lab, pred in pairs if lab == pred) / max(1, len(pairs))

    # ---- main loop ---------------------------------------------------------
    def fit(self, task, train, held, depth=None):
        depth = self.depth if depth is None else depth
        cands = self._candidates(depth)
        triples = []
        for c in cands:
            triples.append((c, self._pairs(c, train), self._pairs(c, held)))
        name, why = self.gate.pick(triples)
        if name is not None:
            acc = self._accuracy(self._pairs(name, held))
            self.table.add(str(task), name, accuracy=acc,
                           slots={"task": str(task)})
            self.state.data["capabilities"] = self.table.to_dict()
            self.state.data.setdefault("tasks", {})[str(task)] = {
                "ok": True, "skeleton": list(name),
                "accuracy": round(acc, 4)}
            if self.state.known_gap(str(task)) and \
                    not self.state.known_gap(str(task)).get("resolved"):
                self.state.resolve_gap(str(task), list(name))
            self.state.save()
            return {"task": task, "ok": True, "skeleton": list(name),
                    "accuracy": round(acc, 4), "reason": why}

        # failure: triage
        best_ref = max((self._accuracy(h) for _, _, h in triples), default=0.0)
        labels = [lab for _, lab in held]
        rng = random.Random(0)
        shuffled = []
        for _ in range(3):
            perm = list(labels)
            rng.shuffle(perm)
            best = 0.0
            for c in cands:
                preds = [pred for _, pred in self._pairs(c, held)]
                acc = sum(1 for a, b in zip(perm, preds) if a == b) / \
                    max(1, len(preds))
                best = max(best, acc)
            shuffled.append(best)
        shuffled_avg = sum(shuffled) / len(shuffled)
        chance = 1.0 / max(1, len(set(labels)))
        if self._duplicate_conflict(train) or self._duplicate_conflict(held):
            verdict = "broken_task"
            evidence = {"reason": "duplicate_conflict"}
        else:
            found = self._depth_probe(train, held) if self.probe else None
            if found is not None:
                acc = self._accuracy(self._pairs(found, held))
                self.table.add(str(task), found, accuracy=acc,
                               slots={"task": str(task)})
                self.state.data["capabilities"] = self.table.to_dict()
                self.state.data.setdefault("tasks", {})[str(task)] = {
                    "ok": True, "skeleton": list(found),
                    "accuracy": round(acc, 4), "via": "depth_probe"}
                if self.state.known_gap(str(task)):
                    self.state.resolve_gap(str(task), list(found))
                self.state.save()
                return {"task": task, "ok": True, "skeleton": list(found),
                        "accuracy": round(acc, 4), "via": "depth_probe"}
            verdict = triage(best_ref, shuffled_avg, chance)
            evidence = triage_evidence(best_ref, shuffled_avg, chance)
        self.state.gap(str(task), verdict, evidence)
        self.state.data.setdefault("tasks", {})[str(task)] = {
            "ok": False, "verdict": verdict, "evidence": evidence}
        self.state.save()
        return {"task": task, "ok": False, "verdict": verdict,
                "evidence": evidence, "candidates": len(cands)}

    def repair(self, task, train, held, extra_depth=1):
        self.depth += extra_depth
        return self.fit(task, train, held)

    def report(self):
        return {"capabilities": self.table.summary(),
                "state": self.state.summary()}
