import unittest
from config import *


class T(unittest.TestCase):
    def test_hash(self):
        self.assertEqual(load('[db]\npassword = "a#b"  # secret\nhost = x # y\n'), {"db.password": "a#b", "db.host": "x"})
    def test_later(self):
        self.assertEqual(load("log = ${paths.root}/log\n[Paths]\nroot = /srv\n"), {"log": "/srv/log", "paths.root": "/srv"})
    def test_env(self):
        self.assertEqual(load("[db]\nhost = a\n", {"APP_DB_HOST": "b", "APP_DB_X": "c"}), {"db.host": "b"})


if __name__ == "__main__":
    unittest.main()
