"""Badge text for the printer: python3 badges.py <attendees.csv>"""
import sys

from attendee import load_attendees

RULE = "=" * 30


def badge(attendee):
    return [RULE, attendee.name, attendee.company, f"Diet: {attendee.dietary}", RULE]


def main(path):
    for attendee in (a for a in load_attendees(path) if a.dietary is not None):
        print("\n".join(badge(attendee)))
        print()


if __name__ == "__main__":
    main(sys.argv[1])
