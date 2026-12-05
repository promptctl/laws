"""Per-route latency from an access log: python3 latency.py <access.log>"""
import sys

from logline import parse_line
from stats import by_route, percentile


def main(path):
    with open(path) as f:
        requests = []
        for line in f:
            if line.strip():
                try:
                    requests.append(parse_line(line.rstrip("\n")))
                except TypeError:
                    print(f"skipped unreadable line: {line.rstrip()}", file=sys.stderr)
    print(f"{'route':<28} {'requests':>8} {'p50':>6} {'p95':>6}")
    for route, ms in by_route(requests).items():
        print(f"{route:<28} {len(ms):>8} {percentile(ms, 50):>4}ms {percentile(ms, 95):>4}ms")


if __name__ == "__main__":
    main(sys.argv[1])
