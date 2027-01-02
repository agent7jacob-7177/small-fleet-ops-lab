from collections import OrderedDict


class Cache:
    def __init__(self, size, ttl):
        self.size = size
        self.ttl = ttl
        self.data = OrderedDict()

    def _alive(self, key, now):
        return key in self.data and now - self.data[key][1] < self.ttl

    def put(self, key, value, now):
        if self.size < 1:
            return
        self.data.pop(key, None)
        if len(self.data) >= self.size:
            for k in [k for k in self.data if not self._alive(k, now)]:
                del self.data[k]
        if len(self.data) >= self.size:
            self.data.popitem(last=False)
        self.data[key] = (value, now)

    def get(self, key, now, default=None):
        if not self._alive(key, now):
            return default
        self.data.move_to_end(key)
        return self.data[key][0]

    def peek(self, key, now, default=None):
        return self.data[key][0] if self._alive(key, now) else default

    def keys(self, now):
        return [k for k in self.data if self._alive(k, now)]
