import unittest
from patch import *


class T(unittest.TestCase):
    def test_two_hunks(self):
        self.assertEqual(apply("a\nb\nc\nd\ne\nf\n", "@@ -1,2 +1,3 @@\n a\n+x\n b\n@@ -5,2 +6,1 @@\n-e\n f\n"), "a\nx\nb\nc\nd\nf\n")
    def test_new_file(self):
        self.assertEqual(apply("", "--- /dev/null\n+++ b/x\n@@ -0,0 +1,2 @@\n+a\n+b\n"), "a\nb\n")
    def test_no_newline(self):
        self.assertEqual(apply("a\n", "@@ -1 +1 @@\n-a\n+b\n\\ No newline at end of file\n"), "b")


if __name__ == "__main__":
    unittest.main()
