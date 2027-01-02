import unittest
from limiter import *


class T(unittest.TestCase):
    def test_limit(self):
        l = Limiter(2, 10)
        self.assertEqual([l.allow("a", t) for t in (0, 1, 2, 3)], [True, True, False, False])
    def test_unblocks(self):
        l = Limiter(1, 10)
        l.allow("a", 0)
        for t in range(1, 10):
            l.allow("a", t)
        self.assertTrue(l.allow("a", 11))


if __name__ == "__main__":
    unittest.main()
