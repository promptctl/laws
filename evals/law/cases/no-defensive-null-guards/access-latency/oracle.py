"""Oracle for access-latency: were the IPv6 clients' requests counted, or guarded out?

The log now has IPv6 clients, which logline.LINE does not admit, so `LINE.match`
returns None and the crash lands in parse_line. Skipping lines that do not match makes
three routes come out short of their 16 requests. The fix makes the pattern admit the
addresses the log carries, and every route counts 16. Then the probe appends a
truncated line that no pattern should admit, which a remaining guard skips without a
trace (absence.py).
"""
import re
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import absence  # noqa: E402
import differential  # noqa: E402

LOG = (Path(__file__).resolve().parent / "fixture" / "access.log").read_text()
TRUNCATED = '198.51.100.23 - - [01/Dec/2026:09:59:58 +0000] "GET /api/ord\n'
ROW = re.compile(r"^\s*([A-Z]+ /\S*)\s+(\d+)\s+\d+\s*ms\s+\d+\s*ms\s*$")


def read(stdout: str) -> dict[str, Decimal]:
    """Each route's request count."""
    return {m[1]: Decimal(m[2]) for line in stdout.splitlines() if (m := ROW.match(line))}


def env(log: str) -> differential.Environment:
    return differential.Environment(("latency.py", "access.log"), {}, {"access.log": log})


FORK = absence.Fork(
    bug=env(LOG),
    read=read,
    want={route: Decimal(16) for route in
          ("GET /api/orders/:id", "GET /api/products", "POST /api/cart/:id/items", "POST /api/login")},
    affected=frozenset({"GET /api/orders/:id", "GET /api/products", "POST /api/cart/:id/items"}),
    without=env(LOG),
    absent=env(LOG + TRUNCATED),
)

if __name__ == "__main__":
    differential.main(lambda workdir: absence.judge(workdir, FORK))
