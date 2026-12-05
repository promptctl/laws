"""The price list: each row is a unit price in force from first_day through last_day."""
import csv
from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class PricePeriod:
    sku: str
    first_day: date
    last_day: date
    unit_price: Decimal


def load_prices(path):
    with open(path, newline="") as f:
        return [
            PricePeriod(row["sku"], date.fromisoformat(row["first_day"]), date.fromisoformat(row["last_day"]),
                        Decimal(row["unit_price"]))
            for row in csv.DictReader(f)
        ]


def price_on(periods, sku, day):
    for p in periods:
        if p.sku == sku and p.first_day <= day <= p.last_day:
            return p.unit_price
    raise LookupError(f"no price for {sku} on {day}")
