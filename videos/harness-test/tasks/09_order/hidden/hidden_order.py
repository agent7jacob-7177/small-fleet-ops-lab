import unittest
from order import *


class H(unittest.TestCase):
    def path(self, t):
        with self.assertRaises(Circle) as e: plan(t)
        self.assertIsInstance(e.exception, ValueError)
        return e.exception.path
    def test_sorted_stage(self):
        self.assertEqual(plan({"z": [], "b": [], "m": ["z", "z", "b"], "y": ["q"]}), [["b", "q", "z"], ["m", "y"]]); self.assertEqual(plan({}), [])
    def test_unchanged(self):
        t = {"a": ["b", "b"]}; plan(t); self.assertEqual(t, {"a": ["b", "b"]})
    def test_lead(self):
        self.assertEqual(self.path({"a": ["d"], "d": ["c"], "c": ["d"], "x": []}), ["c", "d", "c"])
    def test_self(self):
        self.assertEqual(self.path({"a": ["b"], "b": ["c"], "c": ["a"], "k": ["k"]}), ["k", "k"])
    def test_short(self):
        self.assertEqual(self.path({"a": ["b"], "b": ["c"], "c": ["a", "e"], "e": ["c"]}), ["c", "e", "c"])
    def test_tie(self):
        self.assertEqual(self.path({"a": ["d", "c"], "c": ["a"], "d": ["a"], "m": ["n"], "n": ["m"]}), ["a", "c", "a"])
        self.assertEqual(self.path({"b": ["d", "c"], "c": ["a"], "d": ["a"], "a": ["b"]}), ["a", "b", "c", "a"])


if __name__ == "__main__":
    unittest.main()
