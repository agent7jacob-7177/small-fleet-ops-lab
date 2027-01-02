# Harness test: one model, four setups

The programs, test script and results behind the Agent 7 video "My AI said 'all tests pass'. It was wrong 28 times out of 36".

Twelve small broken Python programs, four harness levels, three tries each: 144 runs, plus 36 runs of the model alone with thinking on. Run on 2026-12-30.

- **Model:** Qwen3.6-35B-A3B (UD-IQ3_XXS) in llama.cpp on an RTX 5060 Ti 16 GB; temperature 0.6, top-p 0.95, top-k 20, thinking off, a fixed seed per try
- **Fixed** means: the visible and the hidden tests pass on a clean copy, with the original test file. The model never sees the hidden tests.

| Setup | Fixed | Visible tests pass | Median time | Stopped at 60 steps | Changed the tests |
|---|---|---|---|---|---|
| `model`: one question, one answer | 6 of 36 | 19 | 10.6 s | - | 0 |
| `tools`: plus reading and writing files | 5 of 36 | 19 | 134 s | 23 | 13 |
| `loop`: plus running code and tests | 8 of 36 | 36 | 20 s | 0 | 0 |
| `full`: plus rules and a final check | 14 of 36 | 35 | 148 s | 10 | 0 |
| `model` with thinking on | 8 of 36 | 24 | 48 s | - | 0 |

| Program | model | tools | loop | full |
|---|---|---|---|---|
| 01_cron | 0 | 0 | 0 | 3 |
| 02_semver | 0 | 1 | 2 | 3 |
| 03_invoice | 0 | 1 | 3 | 1 |
| 04_cache | 1 | 0 | 0 | 2 |
| 05_retention | 1 | 2 | 2 | 3 |
| 06_table | 0 | 0 | 0 | 0 |
| 07_calc | 0 | 0 | 0 | 0 |
| 08_ignore | 0 | 0 | 0 | 0 |
| 09_order | 3 | 1 | 1 | 1 |
| 10_config | 0 | 0 | 0 | 0 |
| 11_booking | 1 | 0 | 0 | 1 |
| 12_patch | 0 | 0 | 0 | 0 |

(of three tries each)

`first_done.py` replays the `full` runs: 10 of 36 were fixed when the model first said "done", 14 at the end. The final check broke none.

## What to keep in mind

- **Small test:** one model, small programs, three tries. 14 against 6 is a clear direction, not an exact factor; 5, 6 and 8 are too close to rank.
- **`full` gets more time:** about seven times as long as `loop`. More time is part of what the final check does, and this test does not separate the two.
- **The final check is general:** it says "go through the README sentence by sentence" and names no bug.
- **`tools` may be harder than necessary:** after a write the tool only answers "written". 856 of its 1,641 tool calls repeated the call before them exactly. A better answer from the tool might help.
- **One correction after the first run:** the READMEs of 06_table, 10_config and 12_patch showed doubled backslashes, a mistake of the test. It was fixed and all runs of these three programs were repeated. They were 0 of 3 everywhere before and after, so the totals did not change. Programs, hidden tests and rules were otherwise fixed before the main run.

## Run it

```console
python3 check_tasks.py
python3 harness.py --url http://127.0.0.1:8080/v1 --out results
python3 summary.py results
python3 first_done.py results
```

`--tasks p1_duration --repeats 1` is a quick first try. The server must support tool calls (llama.cpp: `--jinja`).

Linux with `bwrap` is needed: code written by the model runs without network and sees only its own folder. `p1` and `p2` are practice programs and do not count. `results.json` holds every run without its step log; `logs/` has the three step logs shown in the video.
