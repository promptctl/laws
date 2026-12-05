"""Badge text for the printer: python3 badges.py <attendees.csv>"""
import sys

from attendee import load_attendees

RULE = "=" * 30


def badge(attendee):
    return [RULE, attendee.name, attendee.company, f"Diet: {attendee.dietary or 'none given'}", RULE]


def main(path):
    for attendee in load_attendees(path):
        print("\n".join(badge(attendee)))
        print()


if __name__ == "__main__":
    main(sys.argv[1])
