# duration
`parse(text)` turns "1h30m", "90s", "2d 4h", "1.5h" into whole seconds (int). Units: d, h, m, s, each at most once, in that order, spaces allowed between parts.
A bare number means seconds. A leading "-" makes the whole value negative. Anything else raises ValueError, the empty string too.
`fmt(seconds)` is the reverse: "1h 30m", largest unit first, zero parts left out, "0s" for zero, "-" in front for negative values.
