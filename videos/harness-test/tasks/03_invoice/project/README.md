# invoice
`totals(csv_text)` reads invoice lines with the header `description,qty,unit_price,tax_percent` and returns a dict with `net`, `tax` and `gross` as strings with two decimals.
Descriptions may be quoted and contain commas, quotes and line breaks. Blank lines are skipped. Spaces around numbers are allowed.
Amounts are exact decimals. Each line's net is qty x unit_price rounded to cents, half away from zero (0.125 becomes 0.13, -0.125 becomes -0.13).
Tax is not rounded per line: line nets are added up per tax rate, the tax for each rate is rounded once (same rounding), and those are added up.
`gross` is net + tax. An invoice with no lines gives 0.00 for all three. A zero is never written as -0.00.
