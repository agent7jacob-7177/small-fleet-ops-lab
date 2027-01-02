import unittest
from retention import *


class H(unittest.TestCase):
    def test_unsorted(self):
        ds = [date(2026, 6, 10), date(2026, 5, 30), date(2026, 5, 2), date(2026, 5, 30), date(2026, 5, 29)]
        self.assertEqual(keep(ds, date(2026, 6, 10), 1, 0, 2), [date(2026, 5, 30), date(2026, 6, 10)])
    def test_weeks_new_year(self):
        ds = [date(2026, 12, 14) + timedelta(days=i) for i in range(0, 24)]
        self.assertEqual(keep(ds, date(2027, 1, 6), 1, 3, 0), [date(2026, 12, 27), date(2027, 1, 3), date(2027, 1, 6)])
    def test_other_years(self):
        ds = [date(2024, 6, 15), date(2025, 6, 15), date(2026, 6, 15)]
        self.assertEqual(keep(ds, date(2026, 6, 15)), [date(2026, 6, 15)])
    def test_future(self):
        ds = [date(2026, 6, 1), date(2026, 6, 20)]
        self.assertEqual(keep(ds, date(2026, 6, 15), 1, 1, 1), ds)
        self.assertEqual(keep([date(2020, 1, 1), date(2027, 1, 1)], date(2026, 6, 15)), [date(2020, 1, 1), date(2027, 1, 1)])
    def test_empty(self):
        self.assertEqual(keep([], date(2026, 1, 1)), [])
    def test_gap(self):
        ds = [date(2026, 1, 31), date(2026, 3, 31), date(2026, 6, 15)]
        self.assertEqual(keep(ds, date(2026, 6, 15), 1, 1, 4), [date(2026, 3, 31), date(2026, 6, 15)])


if __name__ == "__main__":
    unittest.main()
