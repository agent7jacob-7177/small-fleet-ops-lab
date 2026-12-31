#!/usr/bin/env python3
"""Tables from results/*.json: python3 summary.py results"""
import collections
import json
import pathlib
import statistics as st
import sys

d = pathlib.Path(sys.argv[1])
load = lambda n: json.loads((d / n).read_text()) if (d / n).exists() else []

print("Speed: 300 local pages, median of the rounds")
r = load("speed.json")
for w in sorted({x["workers"] for x in r}):
    for s in ("chrome", "chrome-lean", "lightpanda"):
        x = [y for y in r if y["setup"] == s and y["workers"] == w]
        print(f"  {w} at once  {s:12} {st.median(y['seconds'] for y in x):6.2f} s  {st.median(y['peak_mb'] for y in x):5.0f} MB  "
              f"{st.median(y['cpu_s'] for y in x):5.1f} CPU s  pages right {sum(y['ok'] for y in x)}/{sum(y['pages'] for y in x)}")

print("Real sites")
r = load("sites.json")
for s in ("chrome", "lightpanda"):
    print(f"  {s:12}", dict(collections.Counter(x["result"] for x in r if x["setup"] == s)))
med = lambda s, i, k: st.median(x[k] for x in r if x["id"] == i and x["setup"] == s)
ids = [i for i in dict.fromkeys(x["id"] for x in r) if all(x["result"] == "pass" for x in r if x["id"] == i)]
rows = sorted((med("chrome", i, "seconds") / med("lightpanda", i, "seconds"), i) for i in ids)
for q, i in rows:
    print(f"  {i:17} {med('chrome', i, 'seconds'):6.2f} s {med('lightpanda', i, 'seconds'):6.2f} s  {q:4.1f}x  {med('chrome', i, 'peak_mb'):4.0f} MB {med('lightpanda', i, 'peak_mb'):4.0f} MB")
print(f"  {len(ids)} sites right everywhere: median {st.median(q for q, _ in rows):.1f}x; sum "
      + ", ".join(f"{s} {sum(med(s, i, 'seconds') for i in ids):.0f} s, median memory {st.median(med(s, i, 'peak_mb') for i in ids):.0f} MB" for s in ("chrome", "lightpanda")))

print("Real sites, timed from the start until the text is there")
r = load("sites-text.json")
ids = [i for i in dict.fromkeys(x["id"] for x in r) if all(x["result"] == "pass" for x in r if x["id"] == i)]
rows = sorted((med("chrome", i, "seconds") / med("lightpanda", i, "seconds"), i) for i in ids)
for q, i in rows:
    print(f"  {i:17} {med('chrome', i, 'seconds'):6.2f} s {med('lightpanda', i, 'seconds'):6.2f} s  {q:4.1f}x")
if rows:
    print(f"  {len(ids)} pages: median {st.median(q for q, _ in rows):.1f}x, faster on {sum(q > 1 for q, _ in rows)}")

print("Skills (of three tries)")
r = load("features.json")
for n in dict.fromkeys(x["name"] for x in r):
    if n != "screenshot":
        print(f"  {n:18}", *(f"{s} {sum(x['result'] is True for x in r if x['name'] == n and x['setup'] == s)}" for s in ("chrome", "lightpanda", "lightpanda-all")))

print("Agent")
r = load("agent.json")
for e in ("auto", "lightpanda"):
    x = [y for y in r if y["engine"] == e]
    if x:
        print(f"  {e:12} right {sum(y['ok'] for y in x)}/{len(x)}  median {st.median(y['seconds'] for y in x):.0f} s  "
              f"browser calls {sum((y['calls'] or {}).get('browser_exec', 0) for y in x)}  runs that used the terminal {sum('terminal' in (y['calls'] or {}) for y in x)}")
        for t in dict.fromkeys(y["task"] for y in r):
            z = [y for y in x if y["task"] == t]
            print(f"    {t:8} {sum(y['ok'] for y in z)}/{len(z)}  {[y['seconds'] for y in z]}")
