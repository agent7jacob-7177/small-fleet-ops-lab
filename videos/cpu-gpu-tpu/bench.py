#!/usr/bin/env python3
"""Time the same local AI model on your graphics card and on your CPU.

    python3 bench.py --server /path/to/llama-server --model /path/to/model.gguf

Starts llama.cpp's llama-server on the GPU, then on the CPU only, and asks both the same two questions:
a short one (writing speed) and a book chapter to sum up (reading speed). Every piece of text is stored
with the second it arrived. Needs Python 3.9 or newer, nothing else, and alice.txt beside this file (see README.md).
"""
import argparse
import json
import os
import pathlib
import re
import statistics
import subprocess
import sys
import time
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--server", required=True, help="path to llama-server")
ap.add_argument("--model", required=True, help="path to a .gguf model that fits in your graphics card's memory")
ap.add_argument("--threads", type=int, default=max(1, (os.cpu_count() or 2) // 2),
                help="CPU threads (default: half of the logical CPUs; try your number of cores)")
ap.add_argument("--repeats", type=int, default=3)
ap.add_argument("--only", choices=["gpu", "cpu"])
ap.add_argument("--port", type=int, default=8340)
ap.add_argument("--out", type=pathlib.Path, default=HERE / "results", help="folder for the timings")
a = ap.parse_args()

if not (HERE / "alice.txt").exists():
    sys.exit("alice.txt is missing: see README.md for the download")
book = (HERE / "alice.txt").read_text(encoding="utf-8-sig")
start = [m.start() for m in re.finditer(r"CHAPTER I\.", book)][-1]
chapter = book[start:book.index("CHAPTER II.", start)].strip()
JOBS = {
    "short": ("In plain words, why is the sky blue? Answer in about 150 words.", 300),
    "long": ("Summarise this chapter in three sentences.\n\n" + chapter, 200),
}


def ask(text, max_tokens):
    body = {"messages": [{"role": "user", "content": text}], "temperature": 0, "seed": 1, "max_tokens": max_tokens,
            "stream": True, "stream_options": {"include_usage": True}, "cache_prompt": False,
            "chat_template_kwargs": {"enable_thinking": False}}
    req = urllib.request.Request(f"http://127.0.0.1:{a.port}/v1/chat/completions", json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    t0 = time.monotonic()
    tokens, timings, usage = [], None, None
    with urllib.request.urlopen(req, timeout=1800) as reply:
        for raw in reply:
            row = raw.decode().strip()
            if not row.startswith("data: ") or row == "data: [DONE]":
                continue
            d = json.loads(row[6:])
            timings, usage = d.get("timings") or timings, d.get("usage") or usage
            if d.get("choices"):
                piece = d["choices"][0]["delta"].get("content")
                if piece:
                    tokens.append([round(time.monotonic() - t0, 4), piece])
    if not tokens:
        sys.exit("the model wrote no text")
    return {"total": round(time.monotonic() - t0, 3), "first": tokens[0][0], "tokens": tokens,
            "timings": timings, "usage": usage}


def run(name):
    env, extra = dict(os.environ), ["-ngl", "999"]
    if name == "cpu":
        env["CUDA_VISIBLE_DEVICES"] = ""  # hides an NVIDIA card; for other cards use a CPU-only llama.cpp
        extra = ["-ngl", "0", "-t", str(a.threads), "-tb", str(a.threads)]
    with open(a.out / f"{name}.server.log", "w") as log:
        p = subprocess.Popen([a.server, "-m", a.model, "--host", "127.0.0.1", "--port", str(a.port), "-c", "8192",
                              "-np", "1", "--jinja", "-fa", "on", "--fit", "off", *extra],
                             env=env, stdout=log, stderr=log)
        try:
            for _ in range(600):
                if p.poll() is not None:
                    sys.exit(f"llama-server stopped, see {log.name}")
                try:
                    urllib.request.urlopen(f"http://127.0.0.1:{a.port}/health", timeout=2)
                    break
                except OSError:
                    time.sleep(1)
            else:
                sys.exit("llama-server did not get ready")
            ask("Say hi.", 8)  # warm-up
            result = {job: [ask(*q) for _ in range(a.repeats)] for job, q in JOBS.items()}
        finally:
            p.terminate()
            p.wait(60)
    (a.out / f"{name}.json").write_text(json.dumps(result, indent=1))
    writing = statistics.median(r["timings"]["predicted_per_second"] for r in result["short"])
    reading = statistics.median(r["first"] for r in result["long"])
    print(f"{name}: writing {writing:.1f} tokens/s, first word after the chapter {reading:.2f} s", flush=True)
    return writing, reading


a.out.mkdir(parents=True, exist_ok=True)
got = {name: run(name) for name in ("gpu", "cpu") if a.only in (None, name)}
if len(got) == 2:
    print(f"Writing: {got['gpu'][0] / got['cpu'][0]:.1f}x   Reading: {got['cpu'][1] / got['gpu'][1]:.1f}x")
