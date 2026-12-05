"""Monthly invoice summary: python3 invoice.py <timesheet.csv>"""
import sys
from pathlib import Path

from billing import summarize
from rates import load_rates
from timesheet import load_entries


def main(timesheet):
    rates = load_rates(Path(__file__).with_name("rates.csv"))
    lines = summarize(load_entries(timesheet), rates)
    print(f"Invoice summary, {Path(timesheet).name}")
    for client, hours, amount in lines:
        print(f"{client:<10} {hours:>7.2f} h {amount:>11,.2f}")
    print(f"{'TOTAL':<10} {sum(h for _, h, _ in lines):>7.2f} h {sum(a for _, _, a in lines):>11,.2f}")


if __name__ == "__main__":
    main(sys.argv[1])
