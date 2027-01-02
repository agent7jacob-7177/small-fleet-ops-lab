"""Every task: the solution passes all tests, the broken program fails visible and hidden ones."""
import pathlib, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).parent / "tasks"


def run(folder, name):
    r = subprocess.run([sys.executable, "-B", "-m", "unittest", name], cwd=folder, capture_output=True, text=True, timeout=20)
    return r.returncode == 0, r.stderr


bad = 0
for task in sorted(ROOT.iterdir()):
    mod = next((task / "solution").glob("*.py")).stem
    row = []
    for source in ("solution", "project"):
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copytree(task / "project", tmp, dirs_exist_ok=True)
            shutil.copytree(task / "hidden", tmp, dirs_exist_ok=True)
            shutil.copy(task / source / (mod + ".py"), tmp)
            for name in ("test_" + mod, "hidden_" + mod):
                try:
                    ok, err = run(tmp, name)
                except subprocess.TimeoutExpired:
                    ok, err = False, "timeout"
                row.append(ok)
                if source == "solution" and not ok:
                    print(err)
    fine = row == [True, True, False, False]
    bad += not fine
    print(task.name, "ok" if fine else "WRONG", row)
sys.exit(bad)
