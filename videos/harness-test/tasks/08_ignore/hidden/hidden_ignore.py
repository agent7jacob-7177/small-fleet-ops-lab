import unittest
from ignore import *


class H(unittest.TestCase):
    def test_literal(self):
        self.assertFalse(ignored(["*.log"], "xlog")); self.assertFalse(ignored(["a.b"], "acb")); self.assertTrue(ignored(["a+(1)"], "a+(1)"))
    def test_anchor(self):
        self.assertTrue(ignored(["/x.txt"], "x.txt")); self.assertFalse(ignored(["/x.txt"], "a/x.txt")); self.assertFalse(ignored(["a/b"], "c/a/b")); self.assertTrue(ignored(["a/b"], "a/b/c"))
    def test_star_no_slash(self):
        self.assertFalse(ignored(["a/*.txt"], "a/b/c.txt")); self.assertFalse(ignored(["a?b"], "a/b"))
    def test_negate(self):
        self.assertFalse(ignored(["*.log", "!keep.log"], "a/keep.log")); self.assertTrue(ignored(["!keep.log", "*.log"], "keep.log"))
        self.assertTrue(ignored(["logs/", "!logs/keep.log"], "logs/keep.log")); self.assertFalse(ignored(["logs/*", "!logs/keep.log"], "logs/keep.log"))
    def test_tail(self):
        self.assertTrue(ignored(["a/**"], "a/b/c")); self.assertFalse(ignored(["a/**"], "a")); self.assertTrue(ignored(["**/tmp"], "tmp/x")); self.assertTrue(ignored(["deep/"], "x/deep/y"))
    def test_comment(self):
        self.assertFalse(ignored(["#a", ""], "#a")); self.assertFalse(ignored([], "a"))


if __name__ == "__main__":
    unittest.main()
