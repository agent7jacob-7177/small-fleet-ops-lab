# patch
`apply(text, diff)` applies a unified diff for one file and returns the new text.
- Lines before the first `@@` are ignored. Hunk header: `@@ -a,b +c,d @@ anything`; `,b` or `,d` may be missing and then is 1. Body lines start with a space (context), `-` or `+`. A completely empty body line counts as empty context.
- `\ No newline at end of file` after a line means that line has no line break. The result ends with a line break or not, exactly as the diff says; if the last line is not touched, as in `text`.
- A hunk belongs at line `a` moved by what earlier hunks added or removed (with `b` = 0 it goes after line `a`). If its context and removed lines do not match there, the nearest place where they match is used, at the same distance the earlier one; never before the end of the previous hunk. That shift also carries over to later hunks.
- If a hunk fits nowhere, or its line counts do not agree with the header, `PatchError` (a ValueError) is raised.
