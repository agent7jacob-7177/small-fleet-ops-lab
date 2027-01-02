import unittest
from retention import *


class T(unittest.TestCase):
    def test_december(self):
        self.assertIn(date(2026, 12, 5), keep([date(2026, 12, 5)] + [date(2027, 1, d) for d in range(1, 21)], date(2027, 1, 20)))
    def test_break(self):
        self.assertEqual(keep([date(2026, 1, 1), date(2026, 1, 2)], date(2026, 12, 1)), [date(2026, 1, 2)])
    def test_daily(self):
        ds = [date(2026, 6, d) for d in range(1, 31)]
        self.assertEqual(keep(ds, date(2026, 6, 30), weekly=0, monthly=0), ds[-7:])


if __name__ == "__main__":
    unittest.main()
