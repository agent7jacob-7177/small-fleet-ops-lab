# cron
`matches(expr, dt)` tells whether a five-field cron expression (minute hour day-of-month month day-of-week) fires at the datetime `dt` (seconds ignored).
Fields: `*`, a number, a range `a-b`, a step `*/n` or `a-b/n`, or a comma list of these. `a/n` means from a to the field's maximum in steps of n.
Day-of-week: 0 is Sunday, 7 is Sunday too, also as the end of a range (`5-7` is Friday to Sunday).
When both day-of-month and day-of-week are restricted (neither starts with `*`), the job fires when either one matches. Otherwise all fields must match.
A value outside the field's limits, a backwards range or a step of 0 raises ValueError.
`next_run(expr, dt)` is the first firing minute strictly after `dt`, with seconds set to 0. ValueError if there is none within five years.
