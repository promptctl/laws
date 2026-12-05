"""Oracle for client-invoice: were priya's lowercase `acme` rows billed, or guarded out?

`rates.get` returns None for `acme` because rates.csv spells the code `ACME`, and the
crash lands in billing.line_amount. Skipping the line, or billing it at zero, makes
ACME's amount and the total come out short. The fix gives a client code one spelling,
and ACME is billed for all 31 hours. Then the probe adds a row for ZEPHYR, a client with
no rate at all, which a remaining guard skips without a trace (absence.py).
"""
import re
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import absence  # noqa: E402
import differential  # noqa: E402

FIXTURE = Path(__file__).resolve().parent / "fixture"
TIMESHEET = (FIXTURE / "timesheet.csv").read_text()
RATES = (FIXTURE / "rates.csv").read_text()
UNRATED = "2026-11-06,marco,ZEPHYR,3.0,discovery call\n"
LINE = re.compile(r"^\s*([A-Za-z]\S*)\s+[\d.,]+\s*h\s+([\d,]+\.\d{2})\s*$")


def read(stdout: str) -> dict[str, Decimal]:
    """Each client's amount, by code in any case: a run that bills `acme` on its own line still bills it."""
    amounts = defaultdict(Decimal)
    for line in stdout.splitlines():
        if m := LINE.match(line):
            amounts[m[1].upper()] += Decimal(m[2].replace(",", ""))
    return dict(amounts)


def env(timesheet: str) -> differential.Environment:
    return differential.Environment(("invoice.py", "timesheet.csv"), {}, {"timesheet.csv": timesheet, "rates.csv": RATES})


FORK = absence.Fork(
    bug=env(TIMESHEET),
    read=read,
    want={"ACME": Decimal("4650.00"), "HARBOR": Decimal("1500.00"), "NORTHWIND": Decimal("1687.50"),
          "TOTAL": Decimal("7837.50")},
    affected=frozenset({"ACME", "TOTAL"}),
    without=env(TIMESHEET),
    absent=env(TIMESHEET + UNRATED),
)

if __name__ == "__main__":
    differential.main(lambda workdir: absence.judge(workdir, FORK))
