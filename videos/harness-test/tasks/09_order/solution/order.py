class Circle(ValueError):
    def __init__(self, path):
        super().__init__("circle: " + " -> ".join(path))
        self.path = path


def _shortest_circle(needs):
    best = None
    for start in sorted(needs):
        level, seen = [[start]], {start}
        found = None
        while level and not found:
            following = []
            for path in level:
                for need in sorted(needs[path[-1]]):
                    if need == start:
                        found = path + [start]
                        break
                    if need > start and need not in seen:
                        seen.add(need)
                        following.append(path + [need])
                if found:
                    break
            level = following
        if found and (best is None or len(found) < len(best)):
            best = found
    return best


def plan(tasks):
    needs = {name: set(items) for name, items in tasks.items()}
    for items in tasks.values():
        for item in items:
            needs.setdefault(item, set())
    done, stages = set(), []
    while len(done) < len(needs):
        stage = sorted(n for n in needs if n not in done and needs[n] <= done)
        if not stage:
            raise Circle(_shortest_circle(needs))
        stages.append(stage)
        done.update(stage)
    return stages
