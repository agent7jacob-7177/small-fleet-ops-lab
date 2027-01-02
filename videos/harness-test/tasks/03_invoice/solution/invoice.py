import csv
import io
from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")


def _round(value):
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def totals(csv_text):
    by_rate = {}
    reader = csv.reader(io.StringIO(csv_text, newline=""))
    next(reader, None)
    for row in reader:
        if not row or not any(cell.strip() for cell in row):
            continue
        _, qty, price, rate = row
        rate = Decimal(rate.strip())
        net = _round(Decimal(qty.strip()) * Decimal(price.strip()))
        by_rate[rate] = by_rate.get(rate, Decimal(0)) + net
    net = sum(by_rate.values(), Decimal(0))
    tax = sum((_round(n * r / 100) for r, n in by_rate.items()), Decimal(0))
    result = {"net": net, "tax": tax, "gross": net + tax}
    return {k: f"{v if v else Decimal(0):.2f}" for k, v in result.items()}
