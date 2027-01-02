class Limiter:
    def __init__(self, limit, window):
        self.limit = limit
        self.window = window
        self.calls = {}
        self.last = float("-inf")

    def _live(self, key, now):
        return [t for t in self.calls.get(key, []) if t > now - self.window]

    def allow(self, key, now):
        self.last = max(self.last, now)
        for k in list(self.calls):
            live = self._live(k, now)
            if live:
                self.calls[k] = live
            else:
                del self.calls[k]
        live = self.calls.get(key, [])
        if len(live) >= self.limit:
            return False
        self.calls[key] = live + [now]
        return True

    def wait(self, key, now):
        self.last = max(self.last, now)
        live = self._live(key, now)
        if len(live) < self.limit:
            return 0
        return live[-self.limit] + self.window - now

    def __len__(self):
        return sum(1 for k in self.calls if self._live(k, self.last))
