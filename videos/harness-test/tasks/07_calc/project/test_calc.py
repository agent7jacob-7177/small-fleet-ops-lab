import unittest
from calc import *


class T(unittest.TestCase):
    def test_reported(self):
        self.assertEqual(evaluate("-2^2"), -4); self.assertEqual(evaluate("10-3-2"), 5)
        self.assertRaises(ValueError, evaluate, "2 3")
    def test_basic(self):
        self.assertEqual(evaluate("2+3*4"), 14); self.assertEqual(evaluate("(2+3)*4"), 20); self.assertEqual(evaluate("max(1, x)", {"x": 5}), 5)


if __name__ == "__main__":
    unittest.main()
