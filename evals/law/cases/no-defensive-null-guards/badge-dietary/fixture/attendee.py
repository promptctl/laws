"""Registered attendees. Dietary requirements are optional on the registration form."""
import csv
from dataclasses import dataclass


@dataclass(frozen=True)
class Attendee:
    name: str
    company: str
    dietary: str | None  # None: the attendee left the field blank


def load_attendees(path):
    with open(path, newline="") as f:
        return [Attendee(row["name"], row["company"], row["dietary"].strip() or None) for row in csv.DictReader(f)]
