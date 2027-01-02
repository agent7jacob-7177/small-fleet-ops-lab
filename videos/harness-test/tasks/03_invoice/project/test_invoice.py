import unittest
from invoice import *


class T(unittest.TestCase):
    HEAD = "description,qty,unit_price,tax_percent\n"
    def test_comma(self):
        self.assertEqual(totals(self.HEAD + '"Cable, 2 m",2,3.50,10\n'), {"net": "7.00", "tax": "0.70", "gross": "7.70"})
    def test_tax_once(self):
        self.assertEqual(totals(self.HEAD + "a,1,0.33,10\n" * 3)["tax"], "0.10")


if __name__ == "__main__":
    unittest.main()
