#!/usr/bin/env python3
"""The same browser tasks for Hermes Agent, once per browser engine. One model, one toolset (browser).

python3 agent.py --hermes hermes --model-url http://127.0.0.1:18338/v1 --model NAME --bin-dir DIR_WITH_LIGHTPANDA \
                 --homes DIR --out agent.json [--repeats 3 --engines auto,lightpanda --only id,id]

Each engine gets its own empty Hermes home, so no memory, skills or settings of the real one are used.
Tasks and answers were fixed before the main run. `crate` and `release` can change: look them up again.
"""
import argparse
import json
import os
import pathlib
import re
import sqlite3
import subprocess
import time
import urllib.request

TASKS = {
    "crate": ("Open https://crates.io/crates/serde in the browser. Which version is shown at the top?", r"1\.0\.230"),
    "release": ("Open https://github.com/lightpanda-io/browser/releases in the browser. "
                "What is the newest version that is not a pre-release?", r"1\.0\.11(?!-rc)"),
    "books": ("Open https://books.toscrape.com in the browser, go to the category Travel and find the most expensive book there. "
              "Give its title and price.", r"56\.88"),
    "table": ("Open https://the-internet.herokuapp.com/tables in the browser. "
              "What is the sum of the Due column of the first table (Example 1)?", r"251"),
    "shop": ("Open https://www.saucedemo.com in the browser and log in as standard_user with the password secret_sauce (a public practice shop). "
             "Put the Sauce Labs Backpack and the Sauce Labs Bike Light in the cart and check out as Test User, zip 12345. "
             "What total including tax does the overview page show? Do not finish the order.", r"43\.18"),
}
# Hermes offers its browser tool only together with the terminal; the tool counts show if a run left the browser.
RULES = (" Use only the browser tool browser_exec, not the terminal. It returns only what your code prints, so write "
         "print(js('document.body.innerText')) to read a page. Do not answer from memory. End with one line: ANSWER: <answer>")

CONFIG = """_config_version: 12
model:
  provider: bench
  default: {model}
  context_length: 131072
providers:
  bench:
    api: {url}
    default_model: {model}
    api_key: no-key-required
    extra_body: {{chat_template_kwargs: {{enable_thinking: false}}}}
browser:
  engine: {engine}
gateway:
  multiplex_profiles: false
approvals:  # only acceptable because --hermes points to a sandboxed start script, see sandbox.sh
  single_query_mode: approve
"""


def tool_calls(home, since):
    """How often each tool was called in this run, from the Hermes database."""
    try:
        db = sqlite3.connect(f"file:{home / 'state.db'}?mode=ro", uri=True)
        rows = db.execute("select tool_calls from messages where role='assistant' and tool_calls is not null and timestamp >= ?", (since,)).fetchall()
        names = [c["function"]["name"] for r in rows for c in json.loads(r[0])]
        return {n: names.count(n) for n in sorted(set(names))}
    except (sqlite3.Error, ValueError):
        return None


def model_up(url):
    try:
        with urllib.request.urlopen(url.rsplit("/v1", 1)[0] + "/health", timeout=5) as r:
            return r.status == 200
    except OSError:
        return False


def main():
    p = argparse.ArgumentParser()
    for a in ("hermes", "model-url", "model", "bin-dir", "homes", "out"):
        p.add_argument(f"--{a}", required=True)
    p.add_argument("--repeats", type=int, default=3)
    p.add_argument("--engines", default="auto,lightpanda")
    p.add_argument("--only")
    a = p.parse_args()
    engines = a.engines.split(",")
    homes = {}
    for e in engines:
        homes[e] = pathlib.Path(a.homes).resolve() / e
        homes[e].mkdir(parents=True, exist_ok=True)
        cache = homes[e] / "user" / ".cache"
        cache.mkdir(parents=True, exist_ok=True)
        if not (cache / "ms-playwright").exists():  # the Chromium that came with Hermes
            (cache / "ms-playwright").symlink_to(pathlib.Path.home() / ".cache" / "ms-playwright")
        (homes[e] / "config.yaml").write_text(CONFIG.format(model=a.model, url=a.model_url, engine=e))
    out = []
    logs = pathlib.Path(a.out).resolve().parent / "agent-logs"
    logs.mkdir(exist_ok=True)
    for rep in range(1, a.repeats + 1):
        for tid, (q, want) in TASKS.items():
            if a.only and tid not in a.only.split(","):
                continue
            for i in range(len(engines)):
                e = engines[(i + rep) % len(engines)]
                # A bare environment and an own lock folder: a Hermes already running here, with its chat
                # accounts, is neither used nor disturbed.
                env = {k: os.environ[k] for k in ("USER", "LANG") if k in os.environ}
                env.update(BIN_DIR=os.path.abspath(a.bin_dir), HOMES=str(homes[e].parent), HOME=str(homes[e] / "user"), HERMES_HOME=str(homes[e]), HERMES_GATEWAY_LOCK_DIR=str(homes[e] / "locks"), PATH=f"{os.path.abspath(a.bin_dir)}:/usr/bin:/bin", LIGHTPANDA_DISABLE_TELEMETRY="true")
                while True:  # the model shares its GPU: wait for it, and repeat a run it left halfway
                    while not model_up(a.model_url):
                        time.sleep(5)
                    t0 = time.time()
                    try:
                        r = subprocess.run([a.hermes, "chat", "-Q", "--oneshot", "--ignore-rules", "-t", "browser,terminal", "--max-turns", "40",
                                            "-q", q + RULES], env=env, capture_output=True, text=True, timeout=240, stdin=subprocess.DEVNULL)
                        text = r.stdout + "\n--- stderr\n" + r.stderr
                        answer = (re.findall(r"ANSWER:\s*(.+)", r.stdout) or [""])[-1]
                    except subprocess.TimeoutExpired as x:
                        text, answer = f"timeout {x}", ""
                    row = dict(rep=rep, task=tid, engine=e, ok=bool(re.search(want, answer)), answer=answer[:200],
                               seconds=round(time.time() - t0, 1), calls=tool_calls(homes[e], t0))
                    if model_up(a.model_url):
                        break
                    print('model went away, repeating', tid, e, flush=True)
                (logs / f"{tid}-{e}-{rep}.txt").write_text(text)
                out.append(row)
                print(json.dumps(row), flush=True)
                pathlib.Path(a.out).write_text(json.dumps(out, indent=1))


main()
