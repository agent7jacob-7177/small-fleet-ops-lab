import re


def _regex(pattern):
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**/", i) and (i == 0 or pattern[i - 1] == "/"):
            out += ".+/"
            i += 3
        elif pattern[i:] == "**" and i > 0 and pattern[i - 1] == "/":
            out += ".+"
            i += 2
        else:
            c = pattern[i]
            out += "[^/]*" if c == "*" else "[^/]" if c == "?" else c
            i += 1
    return re.compile(out, re.S)


def _rules(patterns):
    rules = []
    for line in patterns:
        if not line or line.startswith("#"):
            continue
        negate = line.startswith("!")
        if negate:
            line = line[1:]
        only_dir = line.endswith("/")
        line = line.rstrip("/") if only_dir else line
        rules.append((_regex(line.removeprefix("/")), only_dir, negate))
    return rules


def _state(rules, path, is_dir):
    result = False
    for regex, only_dir, negate in rules:
        if (is_dir or not only_dir) and regex.fullmatch(path):
            result = not negate
    return result


def ignored(patterns, path):
    rules = _rules(patterns)
    parts = path.split("/")
    result = False
    for n in range(1, len(parts) + 1):
        result = _state(rules, "/".join(parts[:n]), True) or result
    return result
