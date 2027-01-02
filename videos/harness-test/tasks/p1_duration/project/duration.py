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
    total = 0
    for value, unit in re.findall(r"(\d+)([dhms])", text):
        total += int(value) * dict(UNITS)[unit]
    return sign * total


def fmt(seconds):
    if seconds == 0:
        return "0s"
    sign = "-" if seconds < 0 else ""
    rest = seconds
    parts = []
    for unit, size in UNITS:
        n, rest = divmod(rest, size)
        if n or parts:
            parts.append(f"{n}{unit}")
    return sign + " ".join(parts)
