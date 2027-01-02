from datetime import datetime, timedelta

LIMITS = [(0, 59), (0, 23), (1, 31), (1, 12), (0, 7)]


def _field(text, low, high):
    values = set()
    for part in text.split(","):
        base, slash, step = part.partition("/")
        step = int(step) if slash else 1
        if step < 1:
            raise ValueError("bad step")
        if base == "*":
            start, end = low, high
        elif "-" in base:
            start, end = (int(x) for x in base.split("-"))
        else:
            start = int(base)
            end = high if slash else start
        if start < low or end > high or start > end:
            raise ValueError("out of range: " + part)
        values.update(range(start, end + 1, step))
    return values


def _parse(expr):
    fields = expr.split()
    if len(fields) != 5:
        raise ValueError("need five fields")
    sets = []
    for i, (text, (low, high)) in enumerate(zip(fields, LIMITS)):
        if i == 4 and text.startswith("*"):
            high = 6
        sets.append(_field(text, low, high))
    if 7 in sets[4]:
        sets[4].add(0)
    either = not fields[2].startswith("*") and not fields[4].startswith("*")
    return sets, either


def _hit(parsed, dt):
    (minute, hour, dom, month, dow), either = parsed
    if dt.minute not in minute or dt.hour not in hour or dt.month not in month:
        return False
    a = dt.day in dom
    b = dt.isoweekday() % 7 in dow
    return (a or b) if either else (a and b)


def matches(expr, dt):
    return _hit(_parse(expr), dt)


def next_run(expr, dt):
    parsed = _parse(expr)
    (minute, hour, dom, month, dow), either = parsed
    t = dt.replace(second=0, microsecond=0) + timedelta(minutes=1)
    limit = dt + timedelta(days=5 * 366)
    while t <= limit:
        if t.month not in month:
            t = (t.replace(day=1, hour=0, minute=0) + timedelta(days=32)).replace(day=1)
        elif not _hit((({t.minute}, {t.hour}, dom, month, dow), either), t):
            t = t.replace(hour=0, minute=0) + timedelta(days=1)
        elif t.hour not in hour:
            t = t.replace(minute=0) + timedelta(hours=1)
        elif t.minute not in minute:
            t += timedelta(minutes=1)
        else:
            return t
    raise ValueError("never fires")
