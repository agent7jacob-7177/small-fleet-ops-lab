import unittest
from table import *


class H(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(parse_table("a | b\n:-:|-\n1\n1|2|3\n\nnot | table"), (["a", "b"], ["center", None], [["1", ""], ["1", "2"]]))
    def test_empty_cells(self):
        self.assertEqual(parse_table("| a | b |\n|---|---|\n| | 2 |\n|| 3 |")[2], [["", "2"], ["", "3"]])
    def test_ends_with_escaped(self):
        self.assertEqual(parse_table("a | b\n--|--\n1 | x \\|")[2], [["1", "x |"]])
    def test_errors(self):
        for t in ("", "a | b", "a | b\n1 | 2", "a | b\n---"):
            self.assertRaises(ValueError, parse_table, t)
    def test_render(self):
        self.assertEqual(render(["a"], ["center"], [["abcd"], ["x"], ["p|q"]]), "|  a   |\n| :--: |\n| abcd |\n|  x   |\n| p\\|q |")
        self.assertEqual(render(["a"], [None], []), "| a   |\n| --- |")
    def test_round(self):
        t = (["a|b", "c"], ["right", "center"], [["", "x|"], ["12", "3"]])
        self.assertEqual(parse_table(render(*t)), t)


if __name__ == "__main__":
    unittest.main()
