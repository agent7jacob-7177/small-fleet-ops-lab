import unittest
from booking import *


class H(unittest.TestCase):
    def test_gap(self):
        r = Room(); r.book(60, 90, "a"); r.book(0, 30, "a"); r.book(30, 60, "a"); self.assertEqual(r.bookings(), [(0, 90, "a")])
    def test_clash_changes_nothing(self):
        r = Room(); r.book(0, 30, "a"); r.book(40, 50, "b"); self.assertFalse(r.book(20, 45, "a")); self.assertEqual(r.bookings(), [(0, 30, "a"), (40, 50, "b")])
    def test_order(self):
        r = Room(); r.book(50, 60, "b"); r.book(0, 10, "a"); self.assertEqual(r.bookings(), [(0, 10, "a"), (50, 60, "b")])
    def test_cancel(self):
        r = Room(); r.book(0, 60, "a"); r.book(60, 120, "b")
        self.assertEqual(r.cancel(50, 100, "a"), 10); self.assertEqual(r.cancel(0, 200, "c"), 0); self.assertEqual(r.bookings(), [(0, 50, "a"), (60, 120, "b")])
    def test_free(self):
        r = Room(); r.book(0, 10, "a"); r.book(20, 30, "a"); r.book(35, 60, "b")
        self.assertEqual(r.free(5, 100, 1), [(10, 20), (30, 35), (60, 100)]); self.assertEqual(r.free(5, 100, 6), [(10, 20), (60, 100)])
        self.assertEqual(r.free(12, 18, 1), [(12, 18)]); self.assertEqual(r.free(36, 50, 1), []); self.assertEqual(Room().free(0, 5, 6), [])
        r.book(200, 210, "a"); self.assertEqual(r.free(5, 100, 11), [(60, 100)])
    def test_errors(self):
        r = Room()
        self.assertRaises(ValueError, r.book, 5, 5, "a"); self.assertRaises(ValueError, r.cancel, 5, 4, "a"); self.assertRaises(ValueError, r.free, 5, 4, 1)


if __name__ == "__main__":
    unittest.main()
