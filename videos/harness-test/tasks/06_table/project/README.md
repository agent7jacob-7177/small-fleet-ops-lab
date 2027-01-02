# table
`parse_table(text)` reads a Markdown table and returns `(header, align, rows)`: a list of cell texts, a list of "left", "right", "center" or None, and a list of rows.
- Cells are stripped. `\|` inside a cell is a literal pipe and is returned as `|`. The outer pipes are optional.
- The second line gives the alignment: `:--` left, `--:` right, `:-:` center, `---` None (one dash or more).
- Short rows are filled with empty cells, extra cells are dropped. The table ends at the first blank line or at the end of the text.
- ValueError if there is no valid alignment line with as many cells as the header.
`render(header, align, rows)` writes the table back with outer pipes and one space around each cell, columns padded to equal width (at least 3), padded by the column's alignment (None as left; center puts the odd space on the right), pipes escaped, no line break at the end. In the alignment line the dashes and colons fill the whole column width.
