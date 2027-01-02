import unittest
from duration import *


class H(unittest.TestCase):
    def test_parse(self):
        for t, v in [("1.5h", 5400), ("2d 4h", 187200), ("-1h30m", -5400), ("90s", 90), ("-90", -90), ("0s", 0)]:
            self.assertEqual(parse(t), v, t)
    def test_bad(self):
        for t in ["", "abc", "5x", "1h1h", "5m 2h", "1h foo", "-", " "]:
            self.assertRaises(ValueError, parse, t)
    def test_fmt(self):
        for s, v in [(0, "0s"), (3600, "1h"), (-5400, "-1h 30m"), (86461, "1d 1m 1s")]:
            self.assertEqual(fmt(s), v)


if __name__ == "__main__":
    unittest.main()
