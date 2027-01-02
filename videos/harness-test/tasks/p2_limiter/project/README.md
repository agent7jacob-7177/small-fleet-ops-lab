# limiter
`Limiter(limit, window)`: at most `limit` accepted calls per key in any `window` seconds (sliding window).
`allow(key, now)` returns True or False. Refused calls do not count. A call made exactly `window` seconds after another is outside its window.
`wait(key, now)` returns the seconds until the next call would be accepted, 0 when it would be accepted now. It never changes any state.
Keys with no calls left inside the window are dropped from memory: `len(limiter)` is the number of keys with at least one live call as of the last `now` seen by any call.
