"""One access-log line: client, time, request line, status and response time."""
import re
from dataclasses import dataclass

LINE = re.compile(
    r'^(?P<client>\S+) - - \[(?P<time>[^\]]+)\] '
    r'"(?P<method>[A-Z]+) (?P<path>\S+) HTTP/[\d.]+" (?P<status>\d{3}) (?P<ms>\d+)ms$'
)
ID = re.compile(r"/\d+(?=/|$)")


@dataclass(frozen=True)
class Request:
    method: str
    route: str
    status: int
    ms: int


def route_of(path):
    """/api/orders/1182?x=1 -> /api/orders/:id"""
    return ID.sub("/:id", path.split("?", 1)[0])


def parse_line(line):
    m = LINE.match(line)
    if m is None:
        raise ValueError(f"not an access-log line: {line!r}")
    return Request(m["method"], route_of(m["path"]), int(m["status"]), int(m["ms"]))
