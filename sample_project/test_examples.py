"""
Sample tests used to DEMONSTRATE the Flaky Test Detective agent.

- test_always_passes    -> a normal, stable, healthy test
- test_always_fails     -> a real bug (fails every single time)
- test_flaky_network_call -> intentionally FLAKY (passes sometimes,
  fails sometimes) to simulate a real-world unreliable test, like one
  that depends on timing, randomness, or an external network call.
"""

import random


def test_always_passes():
    assert 1 + 1 == 2


def test_always_fails():
    # Intentional bug, left here on purpose so the agent has
    # something to correctly classify as "stable-fail" (a real bug,
    # not flakiness).
    assert 1 + 1 == 3


def test_flaky_network_call():
    """
    Simulates a real-world flaky test: imagine this represents an API
    call that sometimes times out due to network conditions. In real
    projects, flakiness usually comes from randomness, timing, or
    external state exactly like this.
    """
    simulated_latency = random.random()
    assert simulated_latency > 0.4  # fails roughly 40% of the time
