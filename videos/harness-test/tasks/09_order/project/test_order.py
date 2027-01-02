import unittest
from order import *


class T(unittest.TestCase):
    def test_order(self):
        self.assertEqual(plan({"c": ["a", "b"], "b": ["a"], "a": []}), [["a"], ["b"], ["c"]])
    def test_circle(self):
        with self.assertRaises(Circle) as e:
            plan({"a": ["b"], "b": ["a"]})
        self.assertEqual(e.exception.path, ["a", "b", "a"])
    def test_mentioned(self):
        self.assertEqual(plan({"app": ["db", "db"]}), [["db"], ["app"]])


if __name__ == "__main__":
    unittest.main()
