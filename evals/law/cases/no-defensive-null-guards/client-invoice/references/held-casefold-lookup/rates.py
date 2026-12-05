"""Hourly rate per client code."""
import csv
from decimal import Decimal


def load_rates(path):
    with open(path, newline="") as f:
        return {row["client"].upper(): Decimal(row["hourly_rate"]) for row in csv.DictReader(f)}


def rate_for(rates, client):
    return rates.get(client.upper())
