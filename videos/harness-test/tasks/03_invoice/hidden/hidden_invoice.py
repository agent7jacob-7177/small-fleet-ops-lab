import unittest
from invoice import *


class H(unittest.TestCase):
    HEAD = "description,qty,unit_price,tax_percent\n"
    def t(self, body): return totals(self.HEAD + body)
    def test_half(self):
        self.assertEqual(self.t("a,0.5,0.25,0\n")["net"], "0.13"); self.assertEqual(self.t("a,-0.5,0.25,0\n")["net"], "-0.13")
        self.assertEqual(self.t("a,3,1.115,0\n")["net"], "3.35"); self.assertEqual(self.t("a,1,1.005,0\n")["net"], "1.01")
    def test_rates(self):
        r = self.t("a,1,0.55,10\nb,1,0.55,7\nc,1,0.55,10.0\n")
        self.assertEqual(r, {"net": "1.65", "tax": "0.15", "gross": "1.80"})
    def test_text(self):
        r = self.t('"Rack 19"", black,\nused",1,10,20\n\n  \nb, 2 , 1.00 , 20\n')
        self.assertEqual(r, {"net": "12.00", "tax": "2.40", "gross": "14.40"})
    def test_empty(self):
        z = {"net": "0.00", "tax": "0.00", "gross": "0.00"}
        self.assertEqual(self.t(""), z); self.assertEqual(self.t("a,-1,0.001,10\n"), z)
    def test_big(self):
        self.assertEqual(self.t("a,1,99999999999999.99,0\n")["net"], "99999999999999.99")


if __name__ == "__main__":
    unittest.main()
