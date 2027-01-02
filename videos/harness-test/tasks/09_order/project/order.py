class Circle(ValueError):
    def __init__(self, path):
        super().__init__("circle: " + " -> ".join(path))
        self.path = path


def plan(tasks):
    left = {name: len(needs) for name, needs in tasks.items()}
    stages = []
    while left:
        stage = [name for name, count in left.items() if count <= 0]
        for name in stage:
            del left[name]
            for other, needs in tasks.items():
                if other in left:
                    left[other] -= needs.count(name)
        stages.append(stage)
    return stages
