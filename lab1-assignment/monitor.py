
"""Health monitor: checks /health on three services every 2 seconds."""

import time
from datetime import datetime

import httpx

SERVICES = [8001, 8002, 8003]

INTERVAL = 2
TIMEOUT = 1.0
SLOW_MS = 500

# Make one service slow for testing
SLOW_DELAY = {8002: 0.8}

# Step 4: require 3 consecutive failures before DOWN
MAX_FAILURES = 3
failure_counts = {port: 0 for port in SERVICES}


def check(client, port):
    """Return (state, ms) for one service."""

    url = f"http://127.0.0.1:{port}/health"
    params = {"delay": SLOW_DELAY.get(port, 0.0)}

    start = time.perf_counter()

    try:
        client.get(url, params=params).raise_for_status()

        ms = (time.perf_counter() - start) * 1000

        # Reset failures when the service responds
        failure_counts[port] = 0

        if ms > SLOW_MS:
            return ("SLOW", ms)
        else:
            return ("UP", ms)

    except (httpx.TimeoutException, httpx.ConnectError):

        failure_counts[port] += 1

        if failure_counts[port] >= MAX_FAILURES:
            return ("DOWN", None)
        else:
            return ("CHECKING", None)


with httpx.Client(timeout=TIMEOUT) as client:

    while True:
        parts = []

        for port in SERVICES:

            state, ms = check(client, port)

            if state == "DOWN":
                parts.append(f"{port}: DOWN")

            elif state == "CHECKING":
                parts.append(
                    f"{port}: CHECKING ({failure_counts[port]}/{MAX_FAILURES})"
                )

            else:
                parts.append(f"{port}: {state} {ms:.1f} ms")

        print(datetime.now().strftime("%H:%M:%S"), "  ".join(parts))

        time.sleep(INTERVAL)

