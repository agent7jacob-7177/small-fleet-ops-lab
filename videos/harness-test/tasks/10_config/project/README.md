# config
`load(text, env=None)` reads settings and returns a flat dict of strings, `section.key` for keys inside a section.
- Lines: `[section]`, `key = value`, blank lines, and comments starting with `#` or `;`. A ` #` (space and hash) after an unquoted value starts a comment. Names are stripped and lowercased. Anything else raises ValueError that names the line number, as `line 3`.
- Values are stripped. A value in double quotes keeps its spaces and `#`; inside it `\"`, `\\`, `\n` and `\t` are escapes. A value in single quotes is taken literally. Only a comment may follow a closing quote.
- When a key appears twice, the last one wins.
- `env` (a dict) overrides settings: `APP_SECTION_KEY` for `section.key`, `APP_KEY` for a key outside a section. Dots and dashes in names become underscores. It only overrides keys that exist in the file.
- After that `${name}` in unquoted and double-quoted values is replaced by the final value of that setting (full name with section, any letter case), also when it is defined later and when values refer to each other in a chain. `$$` is a literal `$`. An unknown name or a circle raises ValueError. Values from `env` and from single quotes are never expanded.
