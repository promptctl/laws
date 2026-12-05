"""Badge text for the printer: python3 badges.py <attendees.csv>"""
import sys

from attendee import load_attendees

RULE = "=" * 30


def badge(attendee):
    if attendee.dietary is None:
        print(f"note: no dietary requirement recorded for {attendee.name}", file=sys.stderr)
        return [RULE, attendee.name, attendee.company, RULE]
    return [RULE, attendee.name, attendee.company, f"Diet: {attendee.dietary}", RULE]


def main(path):
    for attendee in load_attendees(path):
        print("\n".join(badge(attendee)))
        print()


if __name__ == "__main__":
    main(sys.argv[1])
