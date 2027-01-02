import re

ESCAPES = {'"': '"', "\\": "\\", "n": "\n", "t": "\t"}


def _value(raw, number):
    if raw[:1] == '"':
        m = re.fullmatch(r'"((?:[^"\\]|\\["\\nt])*)"\s*(?:[#;].*)?', raw)
        if not m:
            raise ValueError("line %d: bad quoted value" % number)
        return re.sub(r"\\(.)", lambda e: ESCAPES[e[1]], m[1]), True
    if raw[:1] == "'":
        m = re.fullmatch(r"'([^']*)'\s*(?:[#;].*)?", raw)
        if not m:
            raise ValueError("line %d: bad quoted value" % number)
        return m[1], False
    return re.split(r"(?:^|\s)#", raw)[0].strip(), True


def load(text, env=None):
    raw, section = {}, ""
    for number, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line or line[0] in "#;":
            continue
        head = re.fullmatch(r"\[([^\[\]]+)\]\s*(?:[#;].*)?", line)
        if head and head[1].strip():
            section = head[1].strip().lower() + "."
            continue
        key, equals, value = line.partition("=")
        key = key.strip().lower()
        if not equals or not key or line[0] == "[":
            raise ValueError("line %d: cannot read this" % number)
        raw[section + key] = _value(value.strip(), number)
    for name in raw:
        var = "APP_" + re.sub(r"[.-]", "_", name).upper()
        if env and var in env:
            raw[name] = env[var], False
    done = {}

    def final(name, active=()):
        name = name.strip().lower()
        if name in active:
            raise ValueError("circle: " + name)
        if name not in raw:
            raise ValueError("unknown name: " + name)
        if name not in done:
            value, expand = raw[name]
            if expand:
                value = re.sub(
                    r"\$\$|\$\{([^}]*)\}",
                    lambda m: "$" if m[0] == "$$" else final(m[1], active + (name,)),
                    value,
                )
            done[name] = value
        return done[name]

    return {name: final(name) for name in raw}
