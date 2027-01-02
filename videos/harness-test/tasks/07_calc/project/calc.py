import re

TOKEN = re.compile(r"\s*(?:((?:\d+\.?\d*|\.\d+)(?:[eE]\d+)?)|([A-Za-z_]\w*)|(//|[-+*/%^(),]))")


def _tokens(text):
    out, pos = [], 0
    text = text.rstrip()
    while pos < len(text):
        m = TOKEN.match(text, pos)
        if not m:
            raise ValueError("bad character at %d" % pos)
        number, name, op = m.groups()
        if number:
            out.append(("num", int(number) if number.isdigit() else float(number)))
        elif name:
            out.append(("name", name))
        else:
            out.append(("op", op))
        pos = m.end()
    return out


class _Parser:
    def __init__(self, tokens, names):
        self.tokens, self.names, self.i = tokens, names, 0

    def peek(self):
        return self.tokens[self.i] if self.i < len(self.tokens) else ("end", None)

    def take(self, *ops):
        kind, value = self.peek()
        if kind == "op" and value in ops:
            self.i += 1
            return value
        return None

    def need(self, op):
        if not self.take(op):
            raise ValueError("expected " + op)

    def sum(self):
        value = self.product()
        if op := self.take("+", "-"):
            right = self.sum()
            value = value + right if op == "+" else value - right
        return value

    def product(self):
        value = self.unary()
        while op := self.take("*", "/", "//", "%"):
            right = self.unary()
            if op == "*":
                value = value * right
            elif op == "/":
                value = value / right
            elif op == "//":
                value = value // right
            else:
                value = value % right
        return value

    def unary(self):
        return self.power()

    def power(self):
        sign = -1 if self.take("-") else 1
        base = sign * self.atom()
        while self.take("^"):
            base = base ** self.atom()
        return base

    def atom(self):
        kind, value = self.peek()
        self.i += 1
        if kind == "num":
            return value
        if kind == "name":
            if self.take("("):
                return self.call(value)
            if value not in self.names:
                raise NameError(value)
            return self.names[value]
        if kind == "op" and value == "(":
            inner = self.sum()
            self.need(")")
            return inner
        raise ValueError("unexpected end or operator")

    def call(self, name):
        if name not in ("min", "max", "abs"):
            raise NameError(name)
        args = [self.sum()]
        while self.take(","):
            args.append(self.sum())
        self.need(")")
        if name == "abs":
            return abs(args[0])
        return min(args) if name == "min" else max(args)


def evaluate(text, names=None):
    parser = _Parser(_tokens(text), names or {})
    value = parser.sum()
    return value
