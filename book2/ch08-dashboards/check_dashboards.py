#!/usr/bin/env python3
"""Run every panel query in Grafana dashboard files, the way a panel
would for the last hour, against Prometheus and Loki.

    check_dashboards.py DIR...

Prints each query that fails or finds nothing, then a summary, and
exits with 1 if there was any. A query for error lines may find
nothing on a quiet day: that is counted as "allowed empty".
"""
import json
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

URLS = {"prometheus": "http://localhost:9090/api/v1/query_range",
        "loki": "http://localhost:3100/loki/api/v1/query_range"}
ERRORS = 'level=~"error|crit|alert|emerg"'


def ask(kind, expr):
    """Return "ok", "empty" or "failed: why"."""
    if kind == "prometheus":
        now = time.time()
        params = {"query": expr, "start": now - 3600, "end": now,
                  "step": 60}
    else:
        params = {"query": expr, "since": "1h", "limit": 1}
    url = URLS[kind] + "?" + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(url, timeout=30) as answer:
            result = json.load(answer)["data"]["result"]
    except urllib.error.HTTPError as e:
        text = e.read().decode().strip()
        try:
            text = json.loads(text)["error"]
        except (ValueError, KeyError):
            pass
        return "failed: " + text
    return "ok" if result else "empty"


def queries(panels):
    for p in panels:
        yield from queries(p.get("panels", []))
        for t in p.get("targets", []):
            kind = (t.get("datasource") or p["datasource"])["type"]
            yield p["title"], t["refId"], kind, t["expr"]


def main(dirs):
    count = {"ok": 0, "allowed empty": 0, "empty": 0, "failed": 0}
    files = sorted(f for d in dirs
                   for f in pathlib.Path(d).rglob("*.json"))
    for f in files:
        board = json.loads(f.read_text())
        for title, ref, kind, expr in queries(board["panels"]):
            status = ask(kind, expr)
            if status == "empty" and ERRORS in expr:
                status = "allowed empty"
            count[status.split(":")[0]] += 1
            if status not in ("ok", "allowed empty"):
                print(f"{f}: {title} ({ref}): {status}\n    {expr}")
    print(f"{len(files)} dashboards, {sum(count.values())} queries: "
          + ", ".join(f"{n} {s}" for s, n in count.items()))
    return 1 if count["empty"] or count["failed"] else 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1:]))
