import unittest
from cache import *


class H(unittest.TestCase):
    def test_edge(self):
        c = Cache(2, 10); c.put("a", 1, 0); self.assertEqual(c.get("a", 9), 1); self.assertIsNone(c.get("a", 10)); self.assertEqual(c.keys(10), [])
    def test_expired_first(self):
        c = Cache(2, 10); c.put("a", 1, 0); c.put("b", 2, 5); c.get("a", 6); c.put("c", 3, 11)
        self.assertEqual(c.keys(11), ["b", "c"])
    def test_overwrite_is_use(self):
        c = Cache(2, 10); c.put("a", 1, 0); c.put("b", 2, 0); c.put("a", 9, 1); c.put("c", 3, 2)
        self.assertEqual(c.keys(2), ["a", "c"]); self.assertEqual(c.get("a", 10), 9)
    def test_none(self):
        c = Cache(2, 10); c.put("a", None, 0); c.put("z", 0, 0)
        self.assertIsNone(c.get("a", 1, "x")); self.assertIsNone(c.peek("a", 1, "x")); self.assertEqual(c.get("z", 1, 5), 0); self.assertEqual(c.get("q", 1, 5), 5)
    def test_zero(self):
        c = Cache(0, 10); c.put("a", 1, 0); self.assertEqual(c.keys(0), [])
    def test_peek(self):
        c = Cache(2, 10); c.put("a", 1, 0); c.put("b", 2, 0); c.peek("a", 1); c.put("c", 3, 2); self.assertEqual(c.keys(2), ["b", "c"])


if __name__ == "__main__":
    unittest.main()
