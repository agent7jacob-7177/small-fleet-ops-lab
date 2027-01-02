"""Was the program already fixed when the model first said "done", before the harness's final check?

Replays the file changes of every "full" run up to its first check and scores that state."""
import json, pathlib, shutil, sys, tempfile

import harness

before = after = count = broke = 0
for f in sorted(pathlib.Path(sys.argv[1]).glob("*-full-*.json")):
    r = json.loads(f.read_text())
    task = harness.HERE / "tasks" / r["task"]
    mod = next((task / "solution").glob("*.py")).stem

    def replay(stop_at_check):
        with tempfile.TemporaryDirectory() as tmp:
            work = pathlib.Path(tmp)
            shutil.copytree(task / "project", work, dirs_exist_ok=True)
            for item in r["log"]:
                if "check" in item and stop_at_check:
                    break
                for c in item.get("calls", []):
                    if c["name"] in ("write_file", "replace_text"):
                        try:
                            harness.run_tool(work, mod, c["name"], json.loads(c["arguments"]), {c["name"]})
                        except ValueError:
                            pass
            v, h, _ = harness.score(task, work, mod)
            return v and h, (work / (mod + ".py")).read_text() == r["code"]

    first, _ = replay(True)
    last, same = replay(False)
    count += 1
    before += first
    after += r["solved"]
    broke += first and not r["solved"]
    if not same or last != r["solved"]:
        print("replay differs from the run:", f.name)
    print("%-22s first done: %-5s end: %s" % (f.stem, bool(first), r["solved"]))
print("fixed at the first 'done': %d of %d, at the end: %d of %d, broken again by the check: %d" % (before, count, after, count, broke))
