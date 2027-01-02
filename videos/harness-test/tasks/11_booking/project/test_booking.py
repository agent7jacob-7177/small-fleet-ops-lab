import unittest
from booking import *


class T(unittest.TestCase):
    def test_back_to_back(self):
        r = Room(); self.assertTrue(r.book(600, 660, "ann")); self.assertTrue(r.book(660, 720, "bob"))
    def test_cancel_middle(self):
        r = Room(); r.book(0, 60, "ann"); r.cancel(20, 30, "ann")
        self.assertEqual(r.bookings(), [(0, 20, "ann"), (30, 60, "ann")])
    def test_join(self):
        r = Room(); r.book(0, 60, "ann"); r.book(30, 90, "ann"); self.assertEqual(r.bookings(), [(0, 90, "ann")])


if __name__ == "__main__":
    unittest.main()
