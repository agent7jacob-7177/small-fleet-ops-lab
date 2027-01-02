# semver
`compare(a, b)` returns -1, 0 or 1 for two versions `MAJOR.MINOR.PATCH[-pre][+build]`.
Build data is ignored. A version with a pre-release is lower than the same version without one.
Pre-release parts are split on dots and compared left to right: numeric parts by number, others as text, numeric parts are lower than text parts, and when all shared parts are equal the shorter list is lower.
`satisfies(version, rng)` checks a range: one or more conditions separated by spaces, all must hold. Conditions: `>=`, `<=`, `>`, `<`, `=` or nothing before a full version, `^1.2.3` and `~1.2.3`.
`~1.2.3` allows patch changes: below 1.3.0. `^` allows changes that keep the leftmost non-zero number: `^1.2.3` is below 2.0.0, `^0.2.3` below 0.3.0, `^0.0.3` below 0.0.4.
A pre-release version only satisfies a range when some condition in it has a pre-release on the same MAJOR.MINOR.PATCH.
`best(versions, rng)` returns the highest satisfying version (the text as given) or None.
