"""Optional, unauthenticated import from GitHub's public contribution graph."""
import datetime
import os
import re
import urllib.request
from html.parser import HTMLParser

from .data import DataError, summarize, validate


class CalendarParser(HTMLParser):
    """Join cells to accessible tooltips by id. Table rows represent weekdays."""

    def __init__(self):
        super().__init__()
        self.dates = {}
        self.counts = {}
        self.target = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "td" and "data-date" in attrs and "id" in attrs:
            self.dates[attrs["id"]] = attrs["data-date"]
        if tag == "tool-tip":
            self.target = attrs.get("for")

    def handle_data(self, data):
        if self.target is None:
            return
        match = re.match(r"\s*(No|[0-9][0-9,]*) contributions? on ", data)
        if match:
            raw = match[1]
            self.counts[self.target] = 0 if raw == "No" else int(raw.replace(",", ""))

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.target = None

    def calendar(self):
        if not self.dates or not self.dates.keys() <= self.counts.keys():
            raise DataError("incomplete public GitHub calendar. Try GITHUB_TOKEN without --public")
        weeks = []
        for key, stamp in sorted(self.dates.items(), key=lambda pair: pair[1]):
            current = datetime.date.fromisoformat(stamp)
            weekday = current.isoweekday() % 7
            if not weeks or not weekday:
                weeks.append([])
            weeks[-1].append((weekday, self.counts[key], current.isoformat()))
        validate(weeks)
        return weeks, summarize(weeks, [])


def fetch(user):
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9-]{0,38}", user):
        raise DataError("expected a GitHub username")
    server = os.environ.get("GITHUB_SERVER_URL", "https://github.com").rstrip("/")
    req = urllib.request.Request(f"{server}/users/{user}/contributions",
                                 headers={"Accept-Language": "en-US", "User-Agent": "commit-world"})
    parser = CalendarParser()
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            parser.feed(response.read().decode("utf-8"))
        parser.close()
        return parser.calendar()
    except (ValueError, OSError) as e:
        raise DataError(f"cannot read public calendar for {user}: {e}") from e
