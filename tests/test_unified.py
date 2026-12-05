"""Unified agent tests: discover → synthesize → gate → triage → repair."""

import os
import random
import tempfile
import unittest

from realworld_base.unified import UnifiedAgent


def data(fn, n=10, seed=1):
    rng = random.Random(seed)
    return [(x, fn(x)) for x in (rng.randint(-5, 5) for _ in range(n))]


class TestUnified(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "s.json")
        self.agent = UnifiedAgent(self.path)
        self.agent.register("inc", lambda x: x + 1)
        self.agent.register("dbl", lambda x: x * 2)
        self.agent.register("neg", lambda x: -x)

    def tearDown(self):
        self.tmp.cleanup()

    def test_discover_single_primitive(self):
        out = self.agent.fit("inc_task", data(lambda x: x + 1),
                             data(lambda x: x + 1, n=12, seed=2))
        self.assertTrue(out["ok"])
        self.assertEqual(out["skeleton"], ["inc"])
        self.assertEqual(self.agent.table.summary()["count"], 1)

    def test_synthesize_composition(self):
        self.agent.fit("inc_task", data(lambda x: x + 1),
                       data(lambda x: x + 1, n=12, seed=2))
        out = self.agent.fit("compose", data(lambda x: (x + 1) * 2),
                             data(lambda x: (x + 1) * 2, n=12, seed=2))
        self.assertTrue(out["ok"])
        self.assertEqual(out["skeleton"], ["inc", "dbl"])

    def test_depth_probe_finds_deeper(self):
        target = lambda x: -((x + 1) * 2)  # noqa: E731
        out = self.agent.fit("deep", data(target), data(target, n=12,
                                                       seed=2))
        self.assertTrue(out["ok"])
        self.assertEqual(out["skeleton"], ["inc", "dbl", "neg"])
        self.assertEqual(out["via"], "depth_probe")

    def test_repair_when_probe_disabled(self):
        agent = UnifiedAgent(self.path + ".noprobe", probe=False)
        agent.register("inc", lambda x: x + 1)
        agent.register("dbl", lambda x: x * 2)
        agent.register("neg", lambda x: -x)
        target = lambda x: -((x + 1) * 2)  # noqa: E731
        out = agent.fit("deep", data(target), data(target, n=12, seed=2))
        self.assertFalse(out["ok"])
        repaired = agent.repair("deep", data(target),
                                data(target, n=12, seed=2))
        self.assertTrue(repaired["ok"])
        self.assertEqual(repaired["skeleton"], ["inc", "dbl", "neg"])
        self.assertTrue(agent.state.known_gap("deep")["resolved"])

    def test_duplicate_conflict_is_broken(self):
        train = [(1, 0), (1, 1), (2, 0), (3, 1), (4, 0), (5, 1)]
        held = [(6, 0), (7, 1), (8, 0), (9, 1), (10, 0), (11, 1)]
        out = self.agent.fit("dup", train, held)
        self.assertFalse(out["ok"])
        self.assertEqual(out["verdict"], "broken_task")
        self.assertEqual(out["evidence"]["reason"], "duplicate_conflict")

    def test_broken_task_is_triaged(self):
        rng = random.Random(7)
        train = [(x, rng.randint(0, 5)) for x in range(6)]
        held = [(x, rng.randint(0, 5)) for x in range(6, 16)]
        out = self.agent.fit("random", train, held)
        self.assertFalse(out["ok"])
        self.assertIn(out["verdict"],
                      {"broken_task", "missing_primitive"})
        self.assertIsNotNone(self.agent.state.known_gap("random"))

    def test_capabilities_persist(self):
        self.agent.fit("inc_task", data(lambda x: x + 1),
                       data(lambda x: x + 1, n=12, seed=2))
        other = UnifiedAgent(self.path)
        self.assertEqual(other.table.summary()["count"], 1)


if __name__ == "__main__":
    unittest.main()
