import unittest
from patch import *


class H(unittest.TestCase):
    def test_moved(self):
        self.assertEqual(apply("0\n0\na\nb\nc\nd\n", "@@ -1 +1 @@\n-a\n+A\n@@ -4 +4 @@\n-d\n+D\n"), "0\n0\nA\nb\nc\nD\n")
    def test_shift_carries(self):
        self.assertEqual(apply("n\nn\na\nx\nx\nx\nx\n", "@@ -1 +1 @@\n-a\n+A\n@@ -3 +3 @@\n-x\n+Y\n"), "n\nn\nA\nx\nY\nx\nx\n")
    def test_nearest_earlier(self):
        self.assertEqual(apply("x\nq\nq\nq\nx\n", "@@ -3 +3 @@\n-x\n+Y\n"), "Y\nq\nq\nq\nx\n")
    def test_insert(self):
        self.assertEqual(apply("a\nb\nc\n", "@@ -2,0 +3 @@\n+x\n"), "a\nb\nx\nc\n")
    def test_newline(self):
        self.assertEqual(apply("a", "@@ -1 +1,2 @@\n-a\n\\ No newline at end of file\n+a\n+b\n"), "a\nb\n"); self.assertEqual(apply("a\nb", "@@ -1 +1 @@\n-a\n+c\n"), "c\nb")
        self.assertRaises(PatchError, apply, "a", "@@ -1 +1 @@\n-a\n+b\n")
    def test_empty_context(self):
        self.assertEqual(apply("a\n\nb\n", "@@ -1,3 +1,3 @@ def\n a\n\n-b\n+c\n"), "a\n\nc\n")
    def test_errors(self):
        for t, d in [("a\n", "@@ -1 +1 @@\n-z\n+b\n"), ("a\nb\n", "@@ -1,2 +1,1 @@\n-a\n+b\n"), ("a\nb\n", "@@ -2 +2 @@\n-b\n+B\n@@ -1 +1 @@\n-a\n+A\n")]:
            self.assertRaises(PatchError, apply, t, d)
    def test_delete_all(self):
        self.assertEqual(apply("a\nb\n", "@@ -1,2 +0,0 @@\n-a\n-b\n"), "")


if __name__ == "__main__":
    unittest.main()
