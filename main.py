"""
main.py
---------
Orchestrates the full agent loop:

    1. Run each test multiple times          (test_runner)
    2. Classify the pattern                  (pattern_analyzer)
    3. If flaky, investigate root cause       (root_cause_agent)
    4. Report findings, optionally open an issue on GitHub (reporter)

This is the "brain" that ties every step together and decides what
happens next based on what was observed -- the core of what makes this
an agent rather than a single script.
"""

import os

from agent.test_runner import run_test
from agent.pattern_analyzer import classify
from agent.root_cause_agent import analyze
from agent import reporter

REPEAT_COUNT = 8

TESTS_TO_CHECK = [
    "sample_project/test_examples.py::test_always_passes",
    "sample_project/test_examples.py::test_always_fails",
    "sample_project/test_examples.py::test_flaky_network_call",
]


def read_source(test_path: str) -> str:
    file_path = test_path.split("::")[0]
    with open(file_path) as f:
        return f.read()


def main() -> None:
    repo = os.environ.get("GITHUB_REPOSITORY")
    token = os.environ.get("GITHUB_TOKEN")
    open_issues = os.environ.get("OPEN_GITHUB_ISSUES", "false").lower() == "true"

    print(f"Flaky Test Detective starting -- checking {len(TESTS_TO_CHECK)} test(s), "
          f"{REPEAT_COUNT} runs each.\n")

    for test in TESTS_TO_CHECK:
        print(f"Running: {test}")
        results = run_test(test, repeat=REPEAT_COUNT)
        classification = classify(results)

        root_cause = None
        if classification == "flaky":
            source = read_source(test)
            root_cause = analyze(test, source, results)

        reporter.print_report(test, classification, results, root_cause)

        if classification == "flaky" and open_issues and repo and token:
            url = reporter.post_github_issue(test, results, root_cause, repo, token)
            print(f"Opened GitHub issue: {url}")

    print("\nDone.")


if __name__ == "__main__":
    main()
