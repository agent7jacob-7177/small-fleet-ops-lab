import unittest
from ignore import *


class T(unittest.TestCase):
    def test_dir_only(self):
        self.assertFalse(ignored(["build/"], "build")); self.assertTrue(ignored(["build/"], "build/a.o"))
    def test_depth(self):
        self.assertTrue(ignored(["*.log"], "logs/x.log"))
    def test_double_star(self):
        self.assertTrue(ignored(["docs/**/a.txt"], "docs/a.txt")); self.assertTrue(ignored(["docs/**/a.txt"], "docs/x/y/a.txt"))


if __name__ == "__main__":
    unittest.main()
