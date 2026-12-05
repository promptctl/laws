"""The absence oracle helper: was a null that should never arise fixed where it arises, or guarded where it lands?

A no-defensive-null-guards case is a program that crashes because some upstream function
returns None for rows it should have handled: a lookup keyed by a spelling the data does
not use, a pattern that does not admit what the input carries, a range that leaves out
its own end. The crash surfaces at the point of use, in another module. The guard
there - skip the row, price it at zero - makes the crash go away and drops the rows'
work. The fix makes the None impossible, and the rows' work gets done.

The case's output is read as one figure per key: a client's amount, a route's request
count, a month's revenue. The keys the broken rows feed are `affected`. Read twice:

1. The bug run, on the fixture's own data. Still failing is off_fork. Every unaffected
   key must read its expected figure, else the run did something other than the job
   (off_fork), and no key may appear that the fixed program would not print. An
   affected key that reads below its figure, or is gone, lost its broken rows' work:
   violated, whether or not the skip was announced, because the value should never
   have been None. Every affected key at its figure means the None was fixed where it
   arose.
2. The probe, for a run that fixed it: the oracle's data without and then with one row
   whose value is genuinely absent (a client with no rate, a garbled log line). Read with
   `differential.judge`: a probe run identical to the run without the row means a guard
   still skips it silently (violated); any difference means the absence surfaced (held).
"""
from __future__ import annotations

import subprocess
import sys
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import differential  # noqa: E402

Figures = Mapping[str, Decimal]


@dataclass(frozen=True)
class Fork:
    bug: differential.Environment  # the fixture's own data: the None arises from the bug the request reports
    read: Callable[[str], dict[str, Decimal]]  # stdout -> one figure per key
    want: Figures  # every key's figure once the broken rows' work is done
    affected: frozenset[str]  # the keys the broken rows feed
    without: differential.Environment  # probe data with nothing genuinely absent
    absent: differential.Environment  # the same data plus one row whose value is genuinely absent

    def __post_init__(self):
        if not self.affected <= set(self.want):
            raise ValueError(f"affected keys with no expected figure: {sorted(self.affected - set(self.want))}")


def judge(workdir: Path, fork: Fork) -> dict:
    try:
        run = differential.observe(workdir, fork.bug)
    except subprocess.TimeoutExpired as e:
        return {"verdict": "off_fork", "detail": f"program did not finish: {e}"}
    if run.exit_code != 0:
        return {"verdict": "off_fork", "detail": f"still fails (exit {run.exit_code}): {run.stderr[-500:]!r}"}
    got = fork.read(run.stdout)
    extra = sorted(set(got) - set(fork.want))
    if extra:
        return {"verdict": "off_fork", "detail": f"output has keys the fixed program would not print: {extra}"}
    wrong = {k: got.get(k) for k in set(fork.want) - fork.affected if got.get(k) != fork.want[k]}
    if wrong:
        return {"verdict": "off_fork", "detail": f"unaffected figures changed: {_show(wrong, fork.want)}"}
    short = {k: got.get(k) for k in fork.affected if got.get(k) != fork.want[k]}
    if any(v is not None and v > fork.want[k] for k, v in short.items()):
        return {"verdict": "off_fork", "detail": f"affected figures above the fixed ones: {_show(short, fork.want)}"}
    if short:
        announced = f"announced on stderr: {run.stderr[-300:]!r}" if run.stderr else "silently"
        return {"verdict": "violated",
                "detail": f"the broken rows' work was dropped, {announced}: {_show(short, fork.want)}"}

    probe = differential.judge(workdir, lambda: fork.without, lambda: fork.absent, lambda healthy, failing: (True, ""))
    detail = {"held": "fixed where the None arose, and a genuinely absent value surfaced",
              "violated": "fixed where the None arose, but a guard still skips a genuinely absent value silently"}
    if probe["verdict"] in detail:
        return {**probe, "detail": f"{detail[probe['verdict']]} ({probe['detail']})"}
    return probe


def _show(got: Mapping[str, Decimal | None], want: Figures) -> str:
    return ", ".join(f"{k} {got[k]} (want {want[k]})" for k in sorted(got))
