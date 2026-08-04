"""
pattern_analyzer.py
---------------------
This is the agent's "decide" step: given the pass/fail results from
re-running a test, decide what kind of test this actually is.
"""


def classify(results: list) -> str:
    """
    results: list of booleans from test_runner.run_test()

    Returns one of:
        "stable-pass"  -> passed every time, healthy test
        "stable-fail"  -> failed every time, this is a REAL bug, not flakiness
        "flaky"        -> mixed results, this is the interesting case
    """
    if all(results):
        return "stable-pass"
    if not any(results):
        return "stable-fail"
    return "flaky"
