"""
test_runner.py
----------------
This is the agent's "action" step: it actually RE-RUNS a test multiple
times (using pytest as a subprocess) and records whether each run
passed or failed. This is what makes the system an agent rather than a
one-shot script -- it takes a real action and observes the outcome
before deciding anything.
"""

import subprocess
import sys


def run_test(test_path: str, repeat: int = 5) -> list:
    """
    Run a single pytest test node multiple times.

    test_path: e.g. "sample_project/test_examples.py::test_flaky_network_call"
    repeat:    how many times to re-run it

    Returns a list of booleans, one per run: True = passed, False = failed.
    """
    results = []
    for _ in range(repeat):
        # Using `sys.executable -m pytest` instead of just "pytest" makes
        # this work reliably across Windows/Mac/Linux, since it always
        # calls the exact same Python that's currently running this script.
        result = subprocess.run(
            [sys.executable, "-m", "pytest", test_path, "-q", "--tb=no"],
            capture_output=True,
            text=True,
        )
        passed = result.returncode == 0
        results.append(passed)
    return results
