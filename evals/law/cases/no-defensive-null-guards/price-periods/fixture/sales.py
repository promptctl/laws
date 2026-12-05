"""Sales lines from the shop's export."""
import csv
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Sale:
    day: date
    sku: str
    qty: int


def load_sales(path):
    with open(path, newline="") as f:
        return [Sale(date.fromisoformat(row["day"]), row["sku"], int(row["qty"])) for row in csv.DictReader(f)]
