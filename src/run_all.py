"""Rebuild every result from the raw downloads, then run the tests.

Raw files are downloaded only if they are missing.
Run: uv run src/run_all.py
"""
import subprocess
import sys

from data_check import RAW, ROOT


def run(*command):
    print("\n>>>", *command, flush=True)
    subprocess.run([sys.executable, *command], cwd=ROOT, check=True)


def fetch_if_missing(script, *files):
    if not all((RAW / f).exists() for f in files):
        run(f"src/{script}")


fetch_if_missing("fetch_2022.py", "fdic_20221231.json", "ffiec_20221231.zip")
for step in ("data_check", "clean", "score"):
    run(f"src/{step}.py")
# Stops here if the rebuilt 2022 files differ from the score-frozen tag.
run("-c", "import sys; sys.path.insert(0, 'src'); import fetch_2023; fetch_2023.check_frozen()")
fetch_if_missing("fetch_2023.py", "fdic_20230331.json", "failures_2023q1.json", "events_2023q1.json")
for step in ("outcomes", "evaluate", "benchmark", "stress_test", "explore", "chart", "tableau_export"):
    run(f"src/{step}.py")
run("-m", "pytest", "-q")
