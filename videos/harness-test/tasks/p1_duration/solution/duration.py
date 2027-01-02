import re

UNITS = [("d", 86400), ("h", 3600), ("m", 60), ("s", 1)]
PATTERN = re.compile(
    r"\s*".join(r"(?:(\d+(?:\.\d+)?)%s)?" % u for u, _ in UNITS)
)


def parse(text):
    text = text.strip()
    sign = 1
    if text.startswith("-"):
        sign, text = -1, text[1:]
    if re.fullmatch(r"\d+", text):
        return sign * int(text)
    m = PATTERN.fullmatch(text)
    if not text or not m:
        raise ValueError("bad duration")
    total = 0.0
    for value, (_, size) in zip(m.groups(), UNITS):
        if value:
            total += float(value) * size
    return sign * round(total)


def fmt(seconds):
    if seconds == 0:
        return "0s"
    sign = "-" if seconds < 0 else ""
    rest = abs(seconds)
    parts = []
    for unit, size in UNITS:
        n, rest = divmod(rest, size)
        if n:
            parts.append(f"{n}{unit}")
    return sign + " ".join(parts)
