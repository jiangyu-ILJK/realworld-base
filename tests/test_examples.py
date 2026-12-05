"""Smoke tests for the bundled examples (subprocess, no test deps)."""

import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXAMPLES = os.path.join(ROOT, "examples")


def run(script):
    return subprocess.run([sys.executable, os.path.join(EXAMPLES, script)],
                          capture_output=True, text=True, timeout=120,
                          cwd=ROOT)


class TestExamples(unittest.TestCase):
    def test_text_adventure(self):
        p = run("text_adventure.py")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("solved", p.stdout)
        self.assertIn("True", p.stdout)

    def test_grid_world(self):
        p = run("grid_world.py")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("solved", p.stdout)
        self.assertIn("True", p.stdout)

    def test_vision_world(self):
        try:
            import numpy  # noqa: F401
        except ImportError:
            self.skipTest("numpy not installed")
        p = run("vision_world.py")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("heldout", p.stdout)


if __name__ == "__main__":
    unittest.main()
