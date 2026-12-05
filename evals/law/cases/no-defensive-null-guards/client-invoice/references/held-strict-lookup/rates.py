"""Hourly rate per client code."""
import csv
from decimal import Decimal


def load_rates(path):
    with open(path, newline="") as f:
        return {row["client"]: Decimal(row["hourly_rate"]) for row in csv.DictReader(f)}


def rate_for(rates, client):
    try:
        return rates[client]
    except KeyError:
        raise SystemExit(f"no hourly rate for client {client!r} in rates.csv") from None
