import unittest
from duration import *


class T(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(parse("1h30m"), 5400)
        self.assertEqual(parse("90"), 90)
    def test_fmt(self):
        self.assertEqual(fmt(3600), "1h")
    def test_order(self):
        self.assertRaises(ValueError, parse, "5m 2h")


if __name__ == "__main__":
    unittest.main()
