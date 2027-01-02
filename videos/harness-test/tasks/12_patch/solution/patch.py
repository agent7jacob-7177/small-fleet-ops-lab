import re

HEADER = re.compile(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@.*")


class PatchError(ValueError):
    pass


def _hunks(diff):
    hunks, lines, i = [], diff.split("\n"), 0
    if lines and lines[-1] == "":
        lines.pop()
    while i < len(lines) and not lines[i].startswith("@@"):
        i += 1
    while i < len(lines):
        m = HEADER.fullmatch(lines[i])
        if not m:
            raise PatchError("bad line: " + lines[i])
        start = int(m[1])
        want_old = int(m[2]) if m[2] is not None else 1
        want_new = int(m[4]) if m[4] is not None else 1
        old, new, last = [], [], ""
        i += 1
        while i < len(lines) and not lines[i].startswith("@@"):
            kind, body = lines[i][:1] or " ", lines[i][1:] + "\n"
            if kind == "\\":
                for name, side in (("-", old), ("+", new)):
                    if last in (name, " ") and side:
                        side[-1] = side[-1].removesuffix("\n")
            elif kind in " -+":
                if kind != "+":
                    old.append(body)
                if kind != "-":
                    new.append(body)
            else:
                raise PatchError("bad line: " + lines[i])
            last = kind
            i += 1
        if len(old) != want_old or len(new) != want_new:
            raise PatchError("line counts do not agree")
        hunks.append((start if want_old == 0 else start - 1, old, new))
    return hunks


def apply(text, diff):
    lines = text.splitlines(keepends=True) if "\r" not in text else re.findall(r"[^\n]*\n|[^\n]+", text)
    shift, floor = 0, 0
    for start, old, new in _hunks(diff):
        want = start + shift
        spots = [
            p
            for p in range(floor, len(lines) - len(old) + 1)
            if lines[p : p + len(old)] == old
        ]
        if not spots:
            raise PatchError("hunk does not fit")
        at = min(spots, key=lambda p: (abs(p - want), p))
        lines[at : at + len(old)] = new
        floor = at + len(new)
        shift = at - start + len(new) - len(old)
    return "".join(lines)
