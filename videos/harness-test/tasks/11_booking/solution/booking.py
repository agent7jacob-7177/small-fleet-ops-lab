def _check(start, end):
    if end <= start:
        raise ValueError("end must be after start")


class Room:
    def __init__(self):
        self.items = []

    def book(self, start, end, who):
        _check(start, end)
        for s, e, w in self.items:
            if w != who and s < end and start < e:
                return False
        rest = []
        for s, e, w in self.items:
            if w == who and s <= end and start <= e:
                start, end = min(s, start), max(e, end)
            else:
                rest.append((s, e, w))
        self.items = sorted(rest + [(start, end, who)])
        return True

    def cancel(self, start, end, who):
        _check(start, end)
        freed, rest = 0, []
        for s, e, w in self.items:
            if w != who or e <= start or end <= s:
                rest.append((s, e, w))
                continue
            freed += min(e, end) - max(s, start)
            if s < start:
                rest.append((s, start, w))
            if end < e:
                rest.append((end, e, w))
        self.items = sorted(rest)
        return freed

    def free(self, start, end, length):
        _check(start, end)
        gaps, at = [], start
        for s, e, _ in self.items:
            if e <= start or s >= end:
                continue
            if s > at:
                gaps.append((at, s))
            at = max(at, e)
        if at < end:
            gaps.append((at, end))
        return [g for g in gaps if g[1] - g[0] >= length]

    def bookings(self):
        return list(self.items)
