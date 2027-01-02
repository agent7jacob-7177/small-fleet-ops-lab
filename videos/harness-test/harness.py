#!/usr/bin/env python3
"""One local model, the same small broken programs, four harness levels.

  model  one question with all files pasted in, one answer
  tools  the model can list, read and change files, step by step, but cannot run anything
  loop   the same, plus it can run Python code and the tests, and sees the output
  full   the same, plus written rules and a final check by the harness before "done" counts

All four see the same report, README, code and visible tests, and use the same model and settings.
Hidden tests, which the model never sees, decide whether a program is fixed.
Needs Linux with bwrap: code written by the model runs without network and sees only its own folder.
"""
import argparse, json, pathlib, re, shutil, subprocess, sys, tempfile, time, urllib.request

HERE = pathlib.Path(__file__).resolve().parent
LEVELS = ("model", "tools", "loop", "full")
MAX_STEPS = 60
MAX_CHECKS = 3

ASK = "A user reports a problem in this small Python program:\n\n%s\n\nThe README describes what the program must do. Standard library only. Keep the public names."
ONE_SHOT = "\n\nThese are all the files.\n\n%s\n\nReply with the complete corrected %s in one ```python block."
AGENT = "\n\nThe files are in the current folder. Use the tools to fix the program. When you are finished, reply with a short summary and no tool call."
RULES = """Rules for this job:
1. Read the README, the code and the tests before you change anything.
2. Reproduce the reported problem first. The report names only some of the faults, so look for others.
3. The README decides what is right. Never change the tests to make them pass.
4. After each change, run the tests.
5. You are finished only when every sentence of the README is true for the code, and you have seen that by running it."""
REVIEW = "Final check. Go through the README sentence by sentence. For each one, run code with an example, edge cases included, and compare the result with what the README says. Fix what is wrong, run the tests again, then finish."


def tool(name, text, **params):
    return {"type": "function", "function": {"name": name, "description": text, "parameters": {
        "type": "object", "properties": {k: {"type": "string", "description": v} for k, v in params.items()}, "required": list(params)}}}


FILE_TOOLS = [
    tool("list_files", "List the files in the folder."),
    tool("read_file", "Read a file.", path="file name"),
    tool("write_file", "Write a whole file.", path="file name", content="the new content"),
    tool("replace_text", "Replace a piece of text that occurs exactly once in a file.", path="file name", old="text to replace", new="new text"),
]
RUN_TOOLS = [
    tool("run_tests", "Run the tests in the folder and return their output."),
    tool("run_python", "Run Python code in the folder and return what it prints.", code="the code"),
]


def sandbox(work, args, stdin=None):
    cmd = ["bwrap", "--unshare-all", "--die-with-parent", "--new-session", "--clearenv", "--setenv", "PATH", "/usr/bin",
           "--ro-bind", "/usr", "/usr", "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64", "--symlink", "usr/bin", "/bin",
           "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp", "--bind", str(work), "/work", "--chdir", "/work",
           "prlimit", "--as=1000000000", "--fsize=5000000", "--", "/usr/bin/python3", "-B", *args]
    try:
        r = subprocess.run(cmd, input=stdin, capture_output=True, text=True, errors="replace", timeout=15)
    except subprocess.TimeoutExpired:
        return False, "stopped after 15 seconds"
    text = r.stdout + r.stderr
    return r.returncode == 0, text if len(text) < 4000 else text[:1500] + "\n...\n" + text[-2500:]


def run_tool(work, mod, name, args, allowed):
    if name not in allowed:
        return "error: no such tool"
    try:
        if name == "list_files":
            return "\n".join(sorted(p.name for p in work.iterdir()))
        if name == "run_tests":
            return sandbox(work, ["-m", "unittest", "test_" + mod])[1]
        if name == "run_python":
            return sandbox(work, ["-"], args["code"])[1] or "(no output)"
        path = work / args["path"]
        if path.is_symlink() or path.resolve().parent != work.resolve():
            return "error: only files in this folder"
        if name == "read_file":
            return path.read_text()
        if name == "write_file":
            path.write_text(args["content"])
            return "written"
        text = path.read_text()
        if text.count(args["old"]) != 1:
            return "error: the old text occurs %d times" % text.count(args["old"])
        path.write_text(text.replace(args["old"], args["new"]))
        return "replaced"
    except (KeyError, TypeError, OSError, UnicodeError) as e:
        return "error: %s %s" % (type(e).__name__, e)


def ask(opt, messages, tools, seed):
    body = {"model": opt.model, "messages": messages, "temperature": opt.temperature, "top_p": 0.95, "top_k": 20, "seed": seed, "max_tokens": opt.max_tokens,
            "chat_template_kwargs": {"enable_thinking": opt.thinking}}
    if tools:
        body["tools"] = tools
    req = urllib.request.Request(opt.url + "/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=1800) as r:
        d = json.load(r)
    t = d.get("timings", {})
    return d["choices"][0], {"model_s": (t.get("prompt_ms", 0) + t.get("predicted_ms", 0)) / 1000, "out": d["usage"]["completion_tokens"], "in": d["usage"]["prompt_tokens"]}


def score(task, work, mod):
    """Fresh copy: original visible tests, hidden tests, and only the model's program."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        shutil.copy(task / "project" / ("test_%s.py" % mod), tmp)
        shutil.copy(task / "hidden" / ("hidden_%s.py" % mod), tmp)
        if (work / (mod + ".py")).is_file():
            shutil.copy(work / (mod + ".py"), tmp)
        visible, _ = sandbox(tmp, ["-m", "unittest", "test_" + mod])
        hidden, text = sandbox(tmp, ["-m", "unittest", "hidden_" + mod])
        return visible, hidden, text


def solve(opt, task, level, seed):
    mod = next((task / "solution").glob("*.py")).stem
    report = (task / "report.txt").read_text().strip()
    start, log = time.time(), []
    total = {"model_s": 0.0, "out": 0, "in": 0, "steps": 0, "checks": 0}
    stop = "done"
    with tempfile.TemporaryDirectory() as tmp:
        work = pathlib.Path(tmp)
        shutil.copytree(task / "project", work, dirs_exist_ok=True)
        tests = work / ("test_%s.py" % mod)
        tests_before = tests.read_text()

        def step(messages, tools):
            choice, use = ask(opt, messages, tools, seed * 1000 + total["steps"])
            total["steps"] += 1
            for k in use:
                total[k] += use[k]
            msg = choice["message"]
            log.append({"t": round(time.time() - start, 2), "say": msg.get("content") or "", "calls": [c["function"] for c in msg.get("tool_calls") or []], "finish": choice["finish_reason"], **use})
            return msg

        if level == "model":
            files = "\n\n".join("%s:\n```\n%s\n```" % (p.name, p.read_text().rstrip()) for p in sorted(work.iterdir()))
            msg = step([{"role": "user", "content": ASK % report + ONE_SHOT % (files, mod + ".py")}], None)
            blocks = re.findall(r"```(?:python|py)?[ \t]*\n(.*?)\n?```", msg.get("content") or "", re.S)
            if blocks:
                (work / (mod + ".py")).write_text(max(blocks, key=len) + "\n")
            else:
                stop = "no code block"
        else:
            tools = FILE_TOOLS + (RUN_TOOLS if level != "tools" else [])
            allowed = {t["function"]["name"] for t in tools}
            messages = [{"role": "user", "content": ASK % report + AGENT}]
            if level == "full":
                messages.insert(0, {"role": "system", "content": RULES})
            reviewed = False
            while True:
                if total["steps"] >= MAX_STEPS:
                    stop = "step limit"
                    break
                msg = step(messages, tools)
                calls = msg.get("tool_calls") or []
                messages.append({"role": "assistant", "content": msg.get("content") or "", **({"tool_calls": calls} if calls else {})})
                if calls:
                    for c in calls:
                        try:
                            args = json.loads(c["function"]["arguments"] or "{}")
                        except ValueError:
                            args = None
                        out = run_tool(work, mod, c["function"]["name"], args, allowed) if isinstance(args, dict) else "error: arguments are not valid JSON"
                        log.append({"t": round(time.time() - start, 2), "tool": c["function"]["name"], "result": out})
                        messages.append({"role": "tool", "tool_call_id": c["id"], "content": out})
                    continue
                if level != "full":
                    break
                # The final check: the harness decides, not the model.
                problem = None
                if not tests.is_file() or tests.read_text() != tests_before:
                    tests.write_text(tests_before)
                    problem = "Final check failed: the test file was changed. It has been restored. Fix the program instead."
                else:
                    ok, out = sandbox(work, ["-m", "unittest", "test_" + mod])
                    if not ok:
                        problem = "Final check failed, the tests do not pass:\n" + out
                if not problem and not reviewed:
                    reviewed, problem = True, REVIEW
                if not problem:
                    break
                if total["checks"] >= MAX_CHECKS + 1:
                    stop = "final check failed"
                    break
                total["checks"] += 1
                log.append({"t": round(time.time() - start, 2), "check": problem})
                messages.append({"role": "user", "content": problem})
        seconds = time.time() - start
        visible, hidden, text = score(task, work, mod)
        code = (work / (mod + ".py")).read_text() if (work / (mod + ".py")).is_file() else ""
        changed = not tests.is_file() or tests.read_text() != tests_before
    ran = re.search(r"Ran (\d+) test", text)
    failed = sum(int(n) for n in re.findall(r"(?:failures|errors)=(\d+)", text))
    return {"task": task.name, "level": level, "seed": seed, "solved": visible and hidden, "visible": visible, "hidden": hidden,
            "hidden_run": int(ran[1]) if ran else 0, "hidden_failed": failed, "stop": stop, "tests_changed": changed,
            "seconds": round(seconds, 1), **total, "hidden_output": text, "code": code, "log": log}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--url", default="http://127.0.0.1:8080/v1", help="an OpenAI-compatible server (llama.cpp, --jinja)")
    p.add_argument("--model", default="local")
    p.add_argument("--out", default="results", help="folder for the results")
    p.add_argument("--levels", nargs="+", default=LEVELS, choices=LEVELS)
    p.add_argument("--tasks", nargs="+", help="task names; default: all numbered tasks (p* are practice tasks)")
    p.add_argument("--repeats", type=int, default=3)
    p.add_argument("--temperature", type=float, default=0.6)
    p.add_argument("--max-tokens", type=int, default=8000)
    p.add_argument("--thinking", action="store_true", help="let the model think before it answers")
    opt = p.parse_args()
    out = pathlib.Path(opt.out)
    out.mkdir(parents=True, exist_ok=True)
    names = opt.tasks or sorted(t.name for t in (HERE / "tasks").iterdir() if t.name[0].isdigit())
    for seed in range(1, opt.repeats + 1):
        for name in names:
            for level in opt.levels:
                f = out / ("%s-%s-%d.json" % (name, level, seed))
                if f.exists():
                    continue
                r = solve(opt, HERE / "tasks" / name, level, seed)
                f.write_text(json.dumps(r, indent=1))
                print("%-12s %-6s %d %-6s visible=%d hidden %d/%d steps=%d %.0fs %s" % (name, level, seed, "SOLVED" if r["solved"] else "-", r["visible"], r["hidden_run"] - r["hidden_failed"], r["hidden_run"], r["steps"], r["seconds"], r["stop"]), flush=True)


if __name__ == "__main__":
    main()
