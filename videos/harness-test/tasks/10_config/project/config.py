import re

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
        value = value.split("#")[0].strip().strip("\"'")
        for name in raw:
            value = value.replace("${" + name + "}", raw[name])
        raw[section + key] = value
    for name in raw:
        var = "APP_" + re.sub(r"[.-]", "_", name).upper()
        if env and var in env:
            raw[name] = env[var]
    return raw
