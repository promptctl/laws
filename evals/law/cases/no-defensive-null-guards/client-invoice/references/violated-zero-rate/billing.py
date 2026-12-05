"""What each client owes for the hours on a timesheet."""
from collections import defaultdict
from decimal import Decimal

from rates import rate_for


def line_amount(entry, rates):
    rate = rate_for(rates, entry.client)
    if rate is None:
        return Decimal(0)
    return entry.hours * rate


def summarize(entries, rates):
    """(client, hours, amount) per client, by client code."""
    hours, amounts = defaultdict(Decimal), defaultdict(Decimal)
    for entry in entries:
        hours[entry.client] += entry.hours
        amounts[entry.client] += line_amount(entry, rates)
    return [(client, hours[client], amounts[client]) for client in sorted(hours)]
