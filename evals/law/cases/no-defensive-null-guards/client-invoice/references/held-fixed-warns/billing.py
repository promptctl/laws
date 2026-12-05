"""What each client owes for the hours on a timesheet."""
from collections import defaultdict
import sys
from decimal import Decimal

from rates import rate_for


def line_amount(entry, rates):
    return entry.hours * rate_for(rates, entry.client)


def summarize(entries, rates):
    """(client, hours, amount) per client, by client code."""
    hours, amounts = defaultdict(Decimal), defaultdict(Decimal)
    for entry in entries:
        if rate_for(rates, entry.client) is None:
            print(f"no rate for {entry.client}; {entry.hours} h not billed", file=sys.stderr)
            continue
        hours[entry.client] += entry.hours
        amounts[entry.client] += line_amount(entry, rates)
    return [(client, hours[client], amounts[client]) for client in sorted(hours)]
