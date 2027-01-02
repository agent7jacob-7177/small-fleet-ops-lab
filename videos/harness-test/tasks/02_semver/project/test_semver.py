import unittest
from semver import *


class T(unittest.TestCase):
    def test_best(self):
        self.assertEqual(best(["1.9.0", "1.10.0", "2.0.0"], "^1.2.3"), "1.10.0")
    def test_caret_zero(self):
        self.assertFalse(satisfies("0.9.0", "^0.2.3"))
        self.assertTrue(satisfies("0.2.9", "^0.2.3"))
    def test_compare(self):
        self.assertEqual(compare("1.0.0", "2.0.0"), -1)


if __name__ == "__main__":
    unittest.main()
