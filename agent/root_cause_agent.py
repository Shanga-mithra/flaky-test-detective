"""
root_cause_agent.py
----------------------
This is the agent's "reasoning" step: for a CONFIRMED flaky test, look
at its source code and its pass/fail pattern, and explain the likely
root cause (timing, randomness, shared state, external dependency,
etc.) plus a suggested fix.

Free by default: if ANTHROPIC_API_KEY is not set, this uses a mock
heuristic instead of calling the real API, so the whole agent can be
built and demoed for $0. Set the key later to get real AI reasoning.
"""

import os

USE_MOCK_AI = not bool(os.environ.get("ANTHROPIC_API_KEY"))
MODEL = "claude-sonnet-4-6"

SYSTEM_PROMPT = """You are a senior test engineer investigating a flaky test.
Given the test's source code and its pass/fail pattern across repeated runs,
explain the most likely root cause (timing issues, randomness, shared state,
external dependencies, race conditions, etc.) in 3-5 sentences, then suggest
one concrete fix. Be specific and reference the actual code."""


def _pattern_string(results: list) -> str:
    return ", ".join("PASS" if r else "FAIL" for r in results)


def mock_root_cause(test_name: str, source_code: str, results: list) -> str:
    pass_count = sum(results)
    fail_count = len(results) - pass_count

    # Simple, honest heuristic: look for obvious flakiness signals in the source.
    hints = []
    if "random" in source_code:
        hints.append("uses `random`, which is a very common source of flakiness")
    if "time.sleep" in source_code or "sleep(" in source_code:
        hints.append("has timing/sleep logic, which can race against slow CI runners")
    if "requests." in source_code or "http" in source_code.lower():
        hints.append("appears to call an external service, which can be unreliable")

    hint_text = (
        "Detected signals: " + "; ".join(hints) + "."
        if hints
        else "No obvious keyword signals found in source; likely relates to shared "
        "state or execution order."
    )

    return f"""**(MOCK root cause analysis — ANTHROPIC_API_KEY not set)**

Test `{test_name}` passed {pass_count}/{len(results)} runs and failed {fail_count}/{len(results)} runs.
Pattern: {_pattern_string(results)}

{hint_text}

Suggested fix: remove non-determinism from the test — seed any randomness,
mock external calls, or replace timing-based waits with explicit
synchronization. Set ANTHROPIC_API_KEY to get a real AI-generated,
code-aware root cause analysis instead of this mock heuristic.
"""


def real_root_cause(test_name: str, source_code: str, results: list) -> str:
    from anthropic import Anthropic  # imported here so mock mode needs no install

    client = Anthropic()
    message = client.messages.create(
        model=MODEL,
        max_tokens=500,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": (
                    f"Test name: {test_name}\n\n"
                    f"Run pattern: {_pattern_string(results)}\n\n"
                    f"Source code:\n```python\n{source_code}\n```"
                ),
            }
        ],
    )
    return "".join(block.text for block in message.content if block.type == "text")


def analyze(test_name: str, source_code: str, results: list) -> str:
    if USE_MOCK_AI:
        return mock_root_cause(test_name, source_code, results)
    return real_root_cause(test_name, source_code, results)
