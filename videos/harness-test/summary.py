"""Print the result tables from one or more result folders."""
import collections, json, pathlib, statistics, sys

for folder in sys.argv[1:]:
    runs = [json.loads(f.read_text()) for f in sorted(pathlib.Path(folder).glob("*.json"))]
    levels = [l for l in ("model", "tools", "loop", "full") if any(r["level"] == l for r in runs)]
    print("\n" + folder, len(runs), "runs")
    print("| level | fixed | by repeat | visible tests pass | visible pass but hidden fail | hidden tests passed | median s | mean s | tokens written (mean) | steps (median) | stops | tests changed |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for l in levels:
        rs = [r for r in runs if r["level"] == l]
        seeds = [sum(r["solved"] for r in rs if r["seed"] == s) for s in sorted({r["seed"] for r in rs})]
        size = {}
        for r in runs:
            size[r["task"]] = max(size.get(r["task"], 0), r["hidden_run"])
        ok = sum(r["hidden_run"] - r["hidden_failed"] for r in rs)
        print("|", " | ".join(str(x) for x in (l, "%d/%d" % (sum(r["solved"] for r in rs), len(rs)), seeds, sum(r["visible"] for r in rs), sum(r["visible"] and not r["hidden"] for r in rs),
              "%d/%d" % (ok, sum(size[r["task"]] for r in rs)), statistics.median(r["seconds"] for r in rs), round(statistics.mean(r["seconds"] for r in rs), 1),
              round(statistics.mean(r["out"] for r in rs)), statistics.median(r["steps"] for r in rs), dict(collections.Counter(r["stop"] for r in rs)), sum(r["tests_changed"] for r in rs))), "|")
    print("\n| program |", " | ".join(levels), "|\n|---|" + "---|" * len(levels))
    for t in sorted({r["task"] for r in runs}):
        print("|", t, "|", " | ".join("%d of %d" % (sum(r["solved"] for r in runs if r["task"] == t and r["level"] == l), sum(1 for r in runs if r["task"] == t and r["level"] == l)) for l in levels), "|")
