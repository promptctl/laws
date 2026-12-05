"""Timesheet rows, as people enter them."""
import csv
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Entry:
    day: str
    person: str
    client: str
    hours: Decimal
    note: str


def load_entries(path):
    with open(path, newline="") as f:
        return [
            Entry(row["date"], row["person"], row["client"].strip().upper(), Decimal(row["hours"]), row["note"])
            for row in csv.DictReader(f)
        ]
