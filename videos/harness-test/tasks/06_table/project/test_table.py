import unittest
from table import *


class T(unittest.TestCase):
    def test_escaped(self):
        self.assertEqual(parse_table("| a | b |\n|---|--:|\n| x \\| y | 1 |"), (["a", "b"], [None, "right"], [["x | y", "1"]]))
    def test_render_align(self):
        self.assertEqual(render(["name", "n"], ["left", "right"], [["x", "10"]]), "| name |   n |\n| :--- | --: |\n| x    |  10 |")


if __name__ == "__main__":
    unittest.main()
