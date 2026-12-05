"""Core tests: no numpy, no examples required."""

import json
import os
import tempfile
import unittest

from realworld_base.core import Agent, Gate, State, predict_budget


class FakeAdapter:
    name = "fake"

    def discover(self):
        return {"primitives": ["a", "b"]}

    def curriculum(self):
        return [{"task": "t"}]

    def solve(self):
        return {"solved": True}


class TestGate(unittest.TestCase):
    def test_trivial_labels_rejected(self):
        ok, why = Gate().evaluate([("x", "x")] * 4, [("x", "x")] * 4)
        self.assertFalse(ok)
        self.assertIn("平凡", why)

    def test_train_must_be_perfect(self):
        train = [("a", "a"), ("b", "b"), ("a", "b")]
        held = [("a", "a")] * 4
        self.assertFalse(Gate().evaluate(train, held)[0])

    def test_held_threshold(self):
        train = [("a", "a"), ("b", "b")]
        held = [("a", "a")] * 5 + [("b", "a")] * 5
        ok, why = Gate(min_held=0.9).evaluate(train, held)
        self.assertFalse(ok)
        self.assertIn("留出", why)

    def test_pass(self):
        train = [("a", "a"), ("b", "b")]
        held = [("a", "a"), ("b", "b")]
        self.assertTrue(Gate().evaluate(train, held)[0])

    def test_pick_first_passing(self):
        cands = [("bad", [("a", "b")], [("a", "b")]),
                 ("good", [("a", "a"), ("b", "b")], [("a", "a"), ("b", "b")])]
        name, _ = Gate().pick(cands)
        self.assertEqual(name, "good")


class TestBudget(unittest.TestCase):
    def test_bounds(self):
        self.assertEqual(predict_budget(1.0), 1)
        self.assertGreaterEqual(predict_budget(0.1), 2)
        self.assertLessEqual(predict_budget(0.01), 32)

    def test_more_disagreement_needs_fewer_probes(self):
        self.assertGreaterEqual(predict_budget(0.8), predict_budget(0.2))


class TestState(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "s.json")
            st = State(p)
            st.entry("vision")["discovered"] = True
            st.gap("vision/test", "broken_task", "labels random")
            st.resolve_gap("vision/test", "labels_fixed")
            st.save()
            st2 = State(p)
            self.assertTrue(st2.entry("vision")["discovered"])
            self.assertTrue(st2.known_gap("vision/test")["resolved"])

    def test_summary(self):
        with tempfile.TemporaryDirectory() as d:
            st = State(os.path.join(d, "s.json"))
            st.gap("grid/u", "broken_task", "unreachable")
            s = st.summary()
            self.assertEqual(s["by_verdict"]["broken_task"], 1)


class TestAgent(unittest.TestCase):
    def test_run_and_persist(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "s.json")
            agent = Agent(p)
            agent.register(FakeAdapter())
            out = agent.run("fake", cold=True)
            self.assertTrue(out["result"]["solved"])
            with open(p, encoding="utf-8") as f:
                data = json.load(f)
            self.assertTrue(data["modalities"]["fake"]["discovered"])

    def test_errors_are_recorded(self):
        class Broken:
            name = "broken"

            def discover(self):
                raise RuntimeError("boom")

        with tempfile.TemporaryDirectory() as d:
            agent = Agent(os.path.join(d, "s.json"))
            agent.register(Broken())
            out = agent.run("broken", cold=True)
            self.assertIn("error", out)

    def test_route(self):
        self.assertEqual(Agent.route("x", "hello"), "text")
        self.assertEqual(Agent.route("x", (("0", "0"), ("0", "0"))), "grid")


if __name__ == "__main__":
    unittest.main()
