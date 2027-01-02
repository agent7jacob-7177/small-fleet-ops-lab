import csv
import io
from decimal import Decimal, ROUND_HALF_EVEN

CENT = Decimal("0.01")


def _round(value):
    return value.quantize(CENT, rounding=ROUND_HALF_EVEN)


def totals(csv_text):
    net = Decimal(0)
    tax = Decimal(0)
    for line in csv_text.splitlines()[1:]:
        _, qty, price, rate = line.split(",")
        amount = _round(Decimal(float(qty) * float(price)))
        net += amount
        tax += _round(amount * Decimal(rate) / 100)
    result = {"net": net, "tax": tax, "gross": net + tax}
    return {k: "%.2f" % v for k, v in result.items()}
