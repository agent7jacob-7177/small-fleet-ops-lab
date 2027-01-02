# calc
`evaluate(text, names=None)` evaluates an arithmetic expression with numbers, names, `+ - * / // % ^`, parentheses and the functions `min`, `max` (one or more arguments) and `abs` (one).
- `^` is power, groups from the right (`2^3^2` is 512) and binds tighter than a minus in front: `-2^2` is -4, `2^-1` is 0.5.
- `* / // %` bind tighter than `+ -` and group from the left. `//` and `%` work as in Python.
- A minus or plus sign may stand in front of any operand, also repeatedly (`3 - -2`, `--1`).
- Numbers: `12`, `1.5`, `.5`, `2e3`, `1.5e-3`. Whole numbers without a dot or exponent are ints.
- Names come from the dict `names`; an unknown one raises NameError. Any syntax error raises ValueError, leftover text and the empty string included. Division by zero raises ZeroDivisionError.
