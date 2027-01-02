import unittest
from semver import *


class H(unittest.TestCase):
    def test_pre(self):
        order = ["1.0.0-alpha", "1.0.0-alpha.1", "1.0.0-alpha.beta", "1.0.0-beta", "1.0.0-beta.2", "1.0.0-beta.11", "1.0.0-rc.1", "1.0.0"]
        for i, a in enumerate(order):
            for j, b in enumerate(order):
                self.assertEqual(compare(a, b), (i > j) - (i < j), (a, b))
    def test_build(self):
        self.assertEqual(compare("1.0.0+a-b", "1.0.0+zz"), 0)
    def test_zero(self):
        self.assertFalse(satisfies("0.0.4", "^0.0.3")); self.assertTrue(satisfies("0.0.3", "^0.0.3"))
        self.assertFalse(satisfies("1.3.0", "~1.2.3")); self.assertTrue(satisfies("1.2.9", "~1.2.3"))
    def test_pre_range(self):
        self.assertFalse(satisfies("2.0.0-rc.1", "^1.2.3")); self.assertFalse(satisfies("1.5.0-rc.1", ">=1.0.0"))
        self.assertTrue(satisfies("1.2.3-rc.2", "^1.2.3-rc.1")); self.assertFalse(satisfies("1.2.4-rc.2", "^1.2.3-rc.1"))
    def test_best_none(self):
        self.assertIsNone(best(["1.0.0"], ">2.0.0")); self.assertEqual(best(["1.0.0", "1.5.0", "1.5.0-rc.1"], ">=1.0.0 <2.0.0"), "1.5.0")


if __name__ == "__main__":
    unittest.main()
