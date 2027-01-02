# ignore
`ignored(patterns, path)` tells whether a file is ignored, a small version of .gitignore. `path` is a file path with `/`, relative to the root, without a leading `/`. `patterns` is a list of lines.
- Empty lines and lines starting with `#` are skipped. The last matching line decides. A line starting with `!` makes matching files not ignored again.
- `*` matches any characters except `/`, `?` one character except `/`. All other characters are literal.
- A pattern without a `/`, or with one only at its end, matches at any depth. Any other pattern is anchored to the root; a leading `/` is dropped.
- A pattern matches a file, or a directory: then everything below it matches as well. A pattern ending in `/` matches directories only.
- `**/` at the start or in the middle matches zero or more directories; `/**` at the end matches everything below a directory.
- As in git, a file cannot be un-ignored by `!` when one of its parent directories is ignored.
