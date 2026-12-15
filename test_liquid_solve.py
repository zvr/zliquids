"""Tests for parsing and solving liquid puzzles."""

import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).parent
SCRIPT = ROOT / "liquid-solve.py"
SPEC = importlib.util.spec_from_file_location("liquid_solve", SCRIPT)
liquid_solve = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(liquid_solve)


class PuzzleInputTests(unittest.TestCase):
    def read_puzzle(self, text):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "puzzle.txt"
            path.write_text(text, encoding="utf-8")
            return liquid_solve.read_puzzle(path)

    def test_empty_slots_around_liquid(self):
        state, capacity, labels = self.read_puzzle(
            "top-left: - - red green\nred green - -\n- red green -\n- - - -\n"
        )
        self.assertEqual(state, (("red", "green"),) * 3 + ((),))
        self.assertEqual(capacity, 4)
        self.assertEqual(labels, ("top-left", None, None, None))

    def test_empty_slot_between_liquids_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "line 1: empty slots cannot be between liquids"):
            self.read_puzzle("red - green -\n")

    def test_original_samples_are_read(self):
        state, capacity, labels = liquid_solve.read_puzzle(ROOT / "sample-1")
        self.assertEqual(state, (("red", "brown"), ("brown", "red"), ()))
        self.assertEqual(capacity, 2)
        self.assertEqual(labels, (None, None, None))

    def test_cli_solves_partially_filled_containers(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "puzzle.txt"
            path.write_text("top-left: - red\nright: - red\n", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "-v", str(path)],
                capture_output=True,
                text=True,
                check=True,
            )
        self.assertIn("from top-left to right", result.stdout)
        self.assertIn("right: red red", result.stdout)


if __name__ == "__main__":
    unittest.main()
