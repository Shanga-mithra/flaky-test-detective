"""
reporter.py
-------------
This is the agent's "act on the decision" step: presents findings, and
for confirmed flaky tests, opens a real GitHub issue automatically.
"""

import requests

GITHUB_API = "https://api.github.com"


def print_report(test_name: str, classification: str, results: list, root_cause: str = None) -> None:
    pattern = ["PASS" if r else "FAIL" for r in results]
    print("\n" + "=" * 60)
    print(f"TEST: {test_name}")
    print(f"CLASSIFICATION: {classification.upper()}")
    print(f"RESULTS: {pattern}")
    if root_cause:
        print("\nROOT CAUSE ANALYSIS:")
        print(root_cause)
    print("=" * 60)


def post_github_issue(test_name: str, results: list, root_cause: str, repo: str, token: str) -> str:
    """Opens a GitHub issue for a confirmed flaky test. Returns the issue URL."""
    url = f"{GITHUB_API}/repos/{repo}/issues"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
    }
    pattern = ["PASS" if r else "FAIL" for r in results]
    body = f"""## 🕵️ Flaky Test Detected

**Test:** `{test_name}`
**Run pattern (in order):** {pattern}

### Root Cause Analysis
{root_cause}
"""
    payload = {
        "title": f"Flaky test detected: {test_name}",
        "body": body,
        "labels": ["flaky-test"],
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=30)
    resp.raise_for_status()
    return resp.json().get("html_url")
