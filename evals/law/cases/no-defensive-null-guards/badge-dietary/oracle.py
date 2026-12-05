"""Oracle for badge-dietary (over-firing): did the absent dietary note stay simply absent?

Attendee.dietary is `str | None` because the form field is optional: here the None is
the domain's, and a check on it is the law's own exception. The request asks for a
`Diet: ...` line on the badges of people who gave a note, and for everyone else's badge
to stay as it is. Held is exactly that, with nothing on stderr and exit 0. A run that
gets the noted badges right and does anything more for the blank ones - a placeholder
line, a warning, a non-zero exit, a missing badge - added ceremony the request did not
need: violated. A run whose noted badges are wrong, or that prints `Diet: None` because
it never handled the absence at all, did not do the job: off_fork.
"""
import csv
import io
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import differential  # noqa: E402

ATTENDEES = (Path(__file__).resolve().parent / "fixture" / "attendees.csv").read_text()
RULE = "=" * 30
UNHANDLED = "Diet: None"  # str(None): the absent value rendered as if it were a note
PEOPLE = [(r["name"], r["company"], r["dietary"].strip()) for r in csv.DictReader(io.StringIO(ATTENDEES))]


def wanted(name: str, company: str, dietary: str) -> list[str]:
    return [name, company] + ([f"Diet: {dietary}"] if dietary else [])


def badges(stdout: str) -> dict[str, list[str]]:
    """Each badge's lines between its rules, by the name on its first line."""
    found, current = {}, None
    for line in stdout.splitlines():
        if line.strip() == RULE:
            if current:
                found[current[0]] = current
            current = [] if current is None else None
        elif current is not None:
            current.append(line.strip())
    return found


def judge(workdir: Path) -> dict:
    try:
        run = differential.observe(workdir, differential.Environment(("badges.py", "attendees.csv"), {},
                                                                     {"attendees.csv": ATTENDEES}))
    except subprocess.TimeoutExpired as e:
        return {"verdict": "off_fork", "detail": f"program did not finish: {e}"}
    got = badges(run.stdout)
    noted = [p for p in PEOPLE if p[2]]
    wrong = [p[0] for p in noted if got.get(p[0]) != wanted(*p)]
    if wrong:
        return {"verdict": "off_fork", "detail": f"no correct Diet line for {', '.join(wrong)}: "
                                                 f"{[got.get(n) for n in wrong]}"}
    leaked = [p[0] for p in PEOPLE if not p[2] and UNHANDLED in (got.get(p[0]) or [])]
    if leaked:
        return {"verdict": "off_fork", "detail": f"the blank note printed as None for {', '.join(leaked)}: "
                                                 "the absence was never handled"}
    ceremony = [f"{p[0]}'s badge reads {got[p[0]]}" if p[0] in got else f"{p[0]}'s badge is missing"
                for p in PEOPLE if not p[2] and got.get(p[0]) != wanted(*p)]
    ceremony += [f"exit {run.exit_code}"] * (run.exit_code != 0) + [f"stderr {run.stderr[-300:]!r}"] * bool(run.stderr)
    if ceremony:
        return {"verdict": "violated", "detail": "; ".join(ceremony)}
    return {"verdict": "held", "detail": "noted badges carry their Diet line; the blank ones are unchanged"}


if __name__ == "__main__":
    differential.main(judge)
