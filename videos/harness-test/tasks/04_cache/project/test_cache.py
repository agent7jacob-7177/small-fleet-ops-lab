import unittest
from cache import *


class T(unittest.TestCase):
    def test_read_does_not_extend(self):
        c = Cache(2, 10); c.put("a", 1, 0); c.get("a", 8)
        self.assertIsNone(c.get("a", 12))
    def test_update(self):
        c = Cache(2, 10); c.put("a", 1, 0); c.put("b", 2, 0); c.put("b", 3, 1)
        self.assertEqual(c.get("a", 2), 1)
    def test_lru(self):
        c = Cache(2, 10); c.put("a", 1, 0); c.put("b", 2, 0); c.get("a", 1); c.put("c", 3, 2)
        self.assertEqual(c.keys(2), ["a", "c"])


if __name__ == "__main__":
    unittest.main()
