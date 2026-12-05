"""Response-time percentiles per route."""
import math
from collections import defaultdict


def percentile(sorted_ms, p):
    """Nearest-rank percentile of an ascending list."""
    return sorted_ms[max(0, math.ceil(p / 100 * len(sorted_ms)) - 1)]


def by_route(requests):
    times = defaultdict(list)
    for r in requests:
        times[f"{r.method} {r.route}"].append(r.ms)
    return {route: sorted(ms) for route, ms in sorted(times.items())}
