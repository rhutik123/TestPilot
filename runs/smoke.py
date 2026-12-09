import time

from api_requests.services import execute_request

MAX_SMOKE_ITERATIONS = 10


def run_performance_smoke_test(api_request, iterations=5, client=None):
    """Run a bounded sequential latency smoke check (not a load test)."""
    if iterations < 1 or iterations > MAX_SMOKE_ITERATIONS:
        raise ValueError(f"Iterations must be between 1 and {MAX_SMOKE_ITERATIONS}.")

    timings_ms = []
    status_codes = []

    for _ in range(iterations):
        start = time.perf_counter()
        response = execute_request(api_request, client=client)
        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        timings_ms.append(elapsed_ms)
        status_codes.append(response.status_code)

    sorted_timings = sorted(timings_ms)
    p95_index = max(0, int(0.95 * len(sorted_timings)) - 1)

    return {
        "label": "performance_smoke_test",
        "iterations": iterations,
        "min_ms": min(sorted_timings),
        "max_ms": max(sorted_timings),
        "avg_ms": round(sum(sorted_timings) / len(sorted_timings), 2),
        "p95_ms": sorted_timings[p95_index],
        "status_codes": status_codes,
    }
