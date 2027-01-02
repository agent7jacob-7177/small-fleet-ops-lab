import re


def _cells(line):
    line = line.strip()
    return [c.strip() for c in line.strip("|").split("|")]


def parse_table(text):
    lines = text.strip("\n").split("\n")
    if len(lines) < 2:
        raise ValueError("no table")
    header = _cells(lines[0])
    marks = _cells(lines[1])
    if len(marks) != len(header) :
        raise ValueError("bad alignment line")
    align = []
    for m in marks:
        left, right = m.startswith(":"), m.endswith(":")
        align.append("center" if left and right else "left" if left else "right" if right else None)
    rows = []
    for line in lines[2:]:
        cells = _cells(line)
        rows.append(cells + [""] * (len(header) - len(cells)))
    return header, align, rows


def _pad(cell, width, align):
    if align == "right":
        return cell.rjust(width)
    if align == "center":
        left = (width - len(cell)) // 2
        return " " * left + cell + " " * (width - len(cell) - left)
    return cell.ljust(width)


def _mark(width, align):
    if align == "center":
        return ":" + "-" * (width - 2) + ":"
    if align == "right":
        return "-" * (width - 1) + ":"
    if align == "left":
        return ":" + "-" * (width - 1)
    return "-" * width


def render(header, align, rows):
    grid = [[c.replace("|", "\\|") for c in row] for row in [header] + rows]
    widths = [max(len(row[i]) for row in grid) for i in range(len(header))]
    lines = [[_pad(c, w, a) for c, w, a in zip(row, widths, align)] for row in grid]
    lines.insert(1, ["-" * w for w in widths])
    return "\n".join("| " + " | ".join(line) + " |" for line in lines)
