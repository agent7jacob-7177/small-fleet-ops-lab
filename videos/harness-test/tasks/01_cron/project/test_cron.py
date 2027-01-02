import unittest
from cron import *


class T(unittest.TestCase):
    def test_weekend(self):
        self.assertTrue(matches("0 9 * * 6-7", datetime(2026, 11, 1, 9, 0)))
    def test_simple(self):
        self.assertTrue(matches("*/15 * * * *", datetime(2026, 11, 1, 9, 30)))
        self.assertFalse(matches("*/15 * * * *", datetime(2026, 11, 1, 9, 31)))
    def test_next(self):
        self.assertEqual(next_run("30 2 * * *", datetime(2026, 11, 1, 3, 0)), datetime(2026, 11, 2, 2, 30))


if __name__ == "__main__":
    unittest.main()
