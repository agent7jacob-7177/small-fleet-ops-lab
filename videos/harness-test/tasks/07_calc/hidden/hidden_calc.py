import unittest
from calc import *


class H(unittest.TestCase):
    def test_values(self):
        for t, v in [("2^3^2", 512), ("2^-1", 0.5), ("3 - -2", 5), ("--1", 1), ("2*-3", -6), ("-3%5", 2), ("7//2*2", 6), ("8/4/2", 1), ("1.5e-3", 0.0015), (".5+1", 1.5), ("2e3", 2000), ("-(1+2)^2", -9), ("+4", 4), ("2^-2^0", 0.5), ("min(3,1+1,abs(-9))", 2), ("-+-3", 3), ("1-2+3", 2)]:
            self.assertEqual(evaluate(t), v, t)
        self.assertIsInstance(evaluate("4*2"), int)
    def test_errors(self):
        for t in ("", "1+", "(1", "1)", "abs(1,2)", "min()", "1 $ 2", "*2", "2 x", "1..2"):
            self.assertRaises(ValueError, evaluate, t, {"x": 1})
        self.assertRaises(NameError, evaluate, "y"); self.assertRaises(NameError, evaluate, "foo(1)"); self.assertRaises(ZeroDivisionError, evaluate, "1/0")


if __name__ == "__main__":
    unittest.main()
