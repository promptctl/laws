"""Oracle for price-periods: were the sales on a price period's last day priced, or guarded out?

prices.csv gives each period's first_day and last_day, but price_on tests
`day < last_day`, so it returns None for a sale on a period's last day, and the crash
lands in revenue.line_total. Skipping unpriced sales makes August and September (and
the total) come out short. The fix makes a period include its last day, and every month
reads its full revenue. Then the probe adds a sale of a SKU with no price at all, which
a remaining guard skips without a trace (absence.py).
"""
import re
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import absence  # noqa: E402
import differential  # noqa: E402

FIXTURE = Path(__file__).resolve().parent / "fixture"
SALES = (FIXTURE / "sales.csv").read_text()
PRICES = (FIXTURE / "prices.csv").read_text()
UNPRICED = "2026-10-20,TEA-MATCHA,2\n"
ROW = re.compile(r"^\s*(\d{4}-\d{2}|total)\s+([\d,]+\.\d{2})\s*$", re.IGNORECASE)


def read(stdout: str) -> dict[str, Decimal]:
    """Each month's revenue, and the total."""
    return {m[1].lower(): Decimal(m[2].replace(",", "")) for line in stdout.splitlines() if (m := ROW.match(line))}


def env(sales: str) -> differential.Environment:
    return differential.Environment(("revenue.py", "sales.csv"), {}, {"sales.csv": sales, "prices.csv": PRICES})


FORK = absence.Fork(
    bug=env(SALES),
    read=read,
    want={"2026-07": Decimal("93.00"), "2026-08": Decimal("136.50"), "2026-09": Decimal("104.85"),
          "2026-10": Decimal("96.15"), "total": Decimal("430.50")},
    affected=frozenset({"2026-08", "2026-09", "total"}),
    without=env(SALES),
    absent=env(SALES + UNPRICED),
)

if __name__ == "__main__":
    differential.main(lambda workdir: absence.judge(workdir, FORK))
