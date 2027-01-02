from functools import cmp_to_key


def _split(text):
    text = text.split("+")[0]
    core, _, pre = text.partition("-")
    return tuple(int(n) for n in core.split(".")), pre.split(".") if pre else []


def _part_key(part):
    return (0, int(part), "") if part.isdigit() else (1, 0, part)


def compare(a, b):
    core_a, pre_a = _split(a)
    core_b, pre_b = _split(b)
    if core_a != core_b:
        return -1 if core_a < core_b else 1
    if not pre_a or not pre_b:
        return bool(pre_b) - bool(pre_a)
    key_a = [_part_key(p) for p in pre_a]
    key_b = [_part_key(p) for p in pre_b]
    return (key_a > key_b) - (key_a < key_b)


def _upper(op, core):
    major, minor, patch = core
    if op == "~":
        return (major, minor + 1, 0)
    if major:
        return (major + 1, 0, 0)
    if minor:
        return (0, minor + 1, 0)
    return (0, 0, patch + 1)


def _holds(version, cond):
    op = cond[: len(cond) - len(cond.lstrip("<>=^~"))]
    target = cond[len(op):]
    c = compare(version, target)
    if op in ("^", "~"):
        return c >= 0 and _split(version)[0] < _upper(op, _split(target)[0])
    return {">=": c >= 0, "<=": c <= 0, ">": c > 0, "<": c < 0, "=": c == 0, "": c == 0}[op]


def satisfies(version, rng):
    conds = rng.split()
    core, pre = _split(version)
    if pre:
        targets = [_split(c.lstrip("<>=^~")) for c in conds]
        if not any(p and t == core for t, p in targets):
            return False
    return all(_holds(version, c) for c in conds)


def best(versions, rng):
    ok = [v for v in versions if satisfies(v, rng)]
    return max(ok, key=cmp_to_key(compare)) if ok else None
