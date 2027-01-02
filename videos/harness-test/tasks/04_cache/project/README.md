# cache
`Cache(size, ttl)` is a small cache. All times are passed in as `now` (seconds).
- `put(key, value, now)` stores a value. It counts as a use and restarts the entry's life of `ttl` seconds.
- `get(key, now, default=None)` returns the value. It counts as a use but does not extend the life.
- An entry is expired when `ttl` seconds or more have passed since its `put`. Expired entries are never returned and never counted.
- When a new key does not fit, expired entries are removed first; only if it is still full, the least recently used entry goes. Overwriting an existing key never pushes another one out.
- `keys(now)` lists the live keys, least recently used first. `peek(key, now, default=None)` is like `get` but is not a use.
- A stored value of None is a real value: `get` with a default returns None for it. A `size` of 0 stores nothing.
