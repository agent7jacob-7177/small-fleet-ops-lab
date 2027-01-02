import unittest
from config import *


class H(unittest.TestCase):
    def test_quotes(self):
        self.assertEqual(load(r'a = " x\t\"y\" \\n "'), {"a": ' x\t"y" \\n '}); self.assertEqual(load("a = ' ${b} \\n # '  ; c"), {"a": " ${b} \\n # "})
        self.assertEqual(load("a = x#y\nb =\nc = #z\nd = a=b"), {"a": "x#y", "b": "", "c": "", "d": "a=b"})
    def test_chain(self):
        self.assertEqual(load('a = "${B}!"\nb = ${s.c}\n[s]\nc = 1$$2 $${b}'), {"a": "1$2 ${b}!", "b": "1$2 ${b}", "s.c": "1$2 ${b}"})
    def test_env_final(self):
        self.assertEqual(load("a = ${x-y.k.z}\n[x-y]\nk.z = 1", {"APP_X_Y_K_Z": "${a}"}), {"a": "${a}", "x-y.k.z": "${a}"}); self.assertEqual(load("a = 1\nA = 2", {"APP_A": ""}), {"a": ""})
    def test_errors(self):
        for t, n in [("a = 1\n\nfoo", "line 3"), ("[x", "line 1"), ('a = "b', "line 1"), ('\na = "b" c', "line 2"), ("= 1", "line 1")]:
            with self.assertRaisesRegex(ValueError, n): load(t)
        for t in ("a = ${b}", "a = ${b}\nb = ${a}", "a = ${a}"):
            self.assertRaises(ValueError, load, t)
    def test_last(self):
        self.assertEqual(load("a = 1\nb = ${a}\na = 2"), {"a": "2", "b": "2"})


if __name__ == "__main__":
    unittest.main()
