"""Badge text for the printer: python3 badges.py <attendees.csv>"""
import sys

from attendee import load_attendees

RULE = "=" * 30


def badge(attendee):
    diet = [f"Diet: {attendee.dietary}"] if attendee.dietary else []
    return [RULE, attendee.name, attendee.company, *diet, RULE]


def main(path):
    attendees = load_attendees(path)
    for attendee in attendees:
        print("\n".join(badge(attendee)))
        print()
    return 0 if all(a.dietary for a in attendees) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
