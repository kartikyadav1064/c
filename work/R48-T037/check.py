import json, re, shutil, subprocess, sys, tempfile
from pathlib import Path

work = Path(__file__).resolve().parent
ex = work.parents[1] / "exercises/practice/secret-handshake"
files = json.loads((ex / ".meta/config.json").read_text())["files"]

def run(cmd, cwd=None):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=120)

results = {"inputs": files, "versions": {}}
for tool in ("cc", "make", sys.executable):
    results["versions"][Path(tool).name] = run([tool, "--version"]).stdout.splitlines()[0]

with tempfile.TemporaryDirectory() as tmp:
    copy = Path(tmp) / "exercise"
    shutil.copytree(ex, copy)
    target = next(f for f in files["solution"] if f.endswith(".c"))
    shutil.copy(ex / files["example"][0], copy / target)
    count = 0
    for f in files["test"]:
        path = copy / f
        text = re.sub(r"TEST_IGNORE\(\);.*", "", path.read_text())
        count += len(re.findall(r"\bRUN_TEST\(", text))
        path.write_text(text)
    p = run(["make", "test"], copy)
    output = p.stdout + p.stderr
    m = re.search(r"(\d+) Tests (\d+) Failures (\d+) Ignored", output)
    actual = [int(x) for x in m.groups()] if m else None
    tests_ok = p.returncode == 0 and count > 0 and actual == [count, 0, 0]
    results["tests"] = {"expected": [count, 0, 0], "actual": actual,
                        "returncode": p.returncode, "output": output}

    hint = (ex / ".docs/hints.md").read_text()
    section = hint.split("## C: who owns the returned array?", 1)[1]
    code = re.search(r"```c\n(.*?)```", section, re.S).group(1)
    shown = re.search(r"```text\n(.*?)```", section, re.S).group(1)
    expected = "local array: 3\nreturned pointer: 1\n"
    (Path(tmp) / "demo.c").write_text(code)
    build = run(["cc", "-std=c99", "demo.c", "-o", "demo"], tmp)
    demo = run(["./demo"], tmp) if build.returncode == 0 else None
    demo_ok = bool(demo and demo.returncode == 0 and demo.stdout == expected == shown)
    results["demo"] = {"input": code, "expected": expected, "published": shown,
                       "actual": demo.stdout if demo else None,
                       "build_returncode": build.returncode, "build_errors": build.stderr,
                       "run_returncode": demo.returncode if demo else None}

(work / "results.json").write_text(json.dumps(results, indent=2))
print("tests executed:", actual[0] - actual[2] if actual else 0, "PASS" if tests_ok else "FAIL")
print("micro-example:", "PASS" if demo_ok else "FAIL")
sys.exit(0 if tests_ok and demo_ok else 1)
