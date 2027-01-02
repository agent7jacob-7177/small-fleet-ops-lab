import unittest
from cron import *


class H(unittest.TestCase):
    def test_either(self):
        self.assertTrue(matches("0 0 1 * 1", datetime(2026, 12, 1)))
        self.assertTrue(matches("0 0 1 * 1", datetime(2026, 12, 7)))
        self.assertFalse(matches("0 0 1 * 1", datetime(2026, 12, 8)))
        self.assertFalse(matches("0 0 */2 * 1", datetime(2026, 12, 8)))
        self.assertFalse(matches("0 0 */2 * 1", datetime(2026, 12, 9)))
    def test_step_from(self):
        self.assertTrue(matches("5/20 * * * *", datetime(2026, 1, 1, 0, 45)))
        self.assertFalse(matches("5/20 * * * *", datetime(2026, 1, 1, 0, 40)))
    def test_strictly_after(self):
        self.assertEqual(next_run("30 2 * * *", datetime(2026, 11, 1, 2, 30, 5)), datetime(2026, 11, 2, 2, 30))
        self.assertEqual(next_run("0 0 29 2 *", datetime(2026, 1, 1)), datetime(2028, 2, 29))
    def test_sunday_alone(self):
        for d in ("0", "7"):
            self.assertTrue(matches("0 9 * * " + d, datetime(2026, 11, 1, 9, 0)))
        self.assertFalse(matches("0 9 * * 5-7", datetime(2026, 11, 5, 9, 0)))
    def test_errors(self):
        for e in ("60 * * * *", "* * 0 * *", "9-5 * * * *", "*/0 * * * *", "* * * *", "* * * * 8"):
            self.assertRaises(ValueError, matches, e, datetime(2026, 1, 1))
        self.assertRaises(ValueError, next_run, "0 0 31 2 *", datetime(2026, 1, 1))


if __name__ == "__main__":
    unittest.main()
