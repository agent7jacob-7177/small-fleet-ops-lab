import unittest
from limiter import *


class H(unittest.TestCase):
    def test_edge(self):
        l = Limiter(1, 10); l.allow("a", 0)
        self.assertFalse(l.allow("a", 9)); self.assertEqual(l.wait("a", 9), 1); self.assertTrue(l.allow("a", 10))
    def test_len(self):
        l = Limiter(1, 10); l.allow("a", 0); l.allow("b", 5); self.assertEqual(len(l), 2)
        l.wait("zzz", 12); self.assertEqual(len(l), 1)
        l.allow("c", 30); self.assertEqual(len(l), 1)
    def test_wait(self):
        l = Limiter(2, 10); l.allow("a", 0); l.allow("a", 4)
        self.assertEqual(l.wait("a", 5), 5); self.assertEqual(l.wait("b", 5), 0); self.assertEqual(l.wait("a", 10), 0)


if __name__ == "__main__":
    unittest.main()
