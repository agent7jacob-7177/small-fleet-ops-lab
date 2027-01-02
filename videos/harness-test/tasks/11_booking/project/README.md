# booking
A `Room` keeps bookings as half-open times `[start, end)` in minutes.
- `book(start, end, who)` stores a booking and returns True, or returns False and changes nothing when it overlaps one of another person. Back-to-back bookings do not overlap.
- When it overlaps or touches bookings of the same person, they are joined into one, also when the new one fills the gap between two. If any part clashes with another person, nothing changes.
- `cancel(start, end, who)` frees that time, for this person only. A booking that is only partly covered is shortened or split in two. Returns the number of minutes freed.
- `free(start, end, length)` lists the free gaps inside `[start, end)` of at least `length` minutes, as (start, end), cut to that window, in order.
- `bookings()` lists `(start, end, who)` in order of start.
- An end that is not after the start raises ValueError in all three methods.
