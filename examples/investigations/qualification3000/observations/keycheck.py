"""Independent offline reconstruction from annual records, dated links and charts.

reference(root) returns the three sets of answers for each masked packet.
No saved selection, join table, reader output or comparator is used.
"""

import datetime as dt
import hashlib
import json
import pathlib
import re
import statistics
from fractions import Fraction
from html.parser import HTMLParser
from typing import NamedTuple
from urllib.parse import unquote, urlsplit


_LANGUAGES = ("de", "en", "es")
_WEEK = dt.timedelta(weeks=1)
_SCOPE = ("S Historical recorded pageview counts only. "
          "Revisions are exercises, not historical claims.")
_HEADER = "Reading 0. Columns are row, project, relative week, hour, count."
_DATED = re.compile(r"/wiki/Incidents/([0-9]{4}-[0-9]{2}-[0-9]{2}|[0-9]{8})")
_ROW = re.compile(r"([A-RT-Z]) ([PQ]) W([0-4]) H([01]) (0|[1-9][0-9]*)")
_CHANGE = re.compile(r"Revision ([12])\. Withdraw ([A-RT-Z])\. Add (.+)")


def _require(condition):
    if not condition:
        raise ValueError("Independent reconstruction check failed")


def _unique_keys(pairs):
    record = dict(pairs)
    _require(len(record) == len(pairs))
    return record


def _read_json(source):
    return json.loads(source.read_bytes(), object_pairs_hook=_unique_keys)


class _Index(HTMLParser):
    """Only consider links in the pages section of each category snapshot."""

    def __init__(self):
        super().__init__()
        self.depth = 0
        self.sections = 0
        self.paths = set()

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if tag == "div":
            if self.depth:
                self.depth += 1
            elif fields.get("id") == "mw-pages":
                self.depth = 1
                self.sections += 1
        elif self.depth and tag == "a" and fields.get("href"):
            url = urlsplit(fields["href"])
            if not url.scheme and not url.netloc:
                path = unquote(url.path)
                if _DATED.match(path):
                    self.paths.add(path)

    def handle_endtag(self, tag):
        if tag == "div" and self.depth:
            self.depth -= 1


def _eligible_days(root):
    paths = set()
    for page in root.glob("category-*.html"):
        parser = _Index()
        parser.feed(page.read_text(encoding="utf-8"))
        parser.close()
        _require(parser.sections == 1 and parser.depth == 0)
        paths.update(parser.paths)
    days = set()
    for path in paths:
        try:
            day = dt.date.fromisoformat(_DATED.match(path)[1])
        except ValueError:
            continue
        if 2017 <= day.year <= 2025 and day.year != 2022:
            days.add(day)
    return sorted(days)


def _read_series(root, language):
    # A timestamp is a UTC date and hour. The dictionary has no entries for
    # missing hours. Reject an unordered, duplicated or mislabeled source.
    records = {}
    previous = None
    for year in range(2016, 2026):
        rows = _read_json(root / f"{language}-{year}.json")["items"]
        _require(isinstance(rows, list))
        for row in rows:
            stamp, views = row["timestamp"], row["views"]
            _require(row["project"] == language + ".wikipedia"
                     and row["access"] == "all-access" and row["agent"] == "user"
                     and row["granularity"] == "hourly"
                     and type(views) is int and views >= 0
                     and re.fullmatch(r"[0-9]{10}", stamp))
            day, hour = dt.date.fromisoformat(stamp[:8]), int(stamp[8:])
            point = (day, hour)
            _require(day.year == year and 0 <= hour < 24)
            _require(previous is None or previous < point)
            records[point] = views
            previous = point
    return records


def _baseline(counts):
    return statistics.median(Fraction(counts[w]) for w in range(1, 5))


def _stratum(counts):
    if None in counts:
        return None
    median = _baseline(counts)
    if median <= 0:
        return None
    drop = 1 - counts[0] / median
    if drop > Fraction(1, 5):
        return 0
    if drop > Fraction(1, 10):
        return 1
    return 2 if drop <= 0 else 3


class _Selection(NamedTuple):
    origin: str
    day: dt.date
    hour: int
    language: str
    stratum: int
    counts: tuple[int, ...]


def _select(days, source):
    pools = [[] for _ in range(4)]
    for day in days:
        weeks = [day - _WEEK * n for n in range(5)]
        for hour in range(24):
            timestamp = f"{day:%Y%m%d}{hour:02d}"
            for language, series in source.items():
                counts = tuple(series.get((d, hour)) for d in weeks)
                group = _stratum(counts)
                if group is None:
                    continue
                seed = f"13-check|{timestamp}|{language}".encode("ascii")
                digest = hashlib.sha256(seed).hexdigest()
                pools[group].append(_Selection(digest, day, hour, language, group, counts))
    picked = []
    used_days = set()
    for pool in pools:
        chosen = 0
        for candidate in sorted(pool, key=lambda x: x.origin):
            if candidate.day in used_days:
                continue
            picked.append(candidate)
            used_days.add(candidate.day)
            chosen += 1
            if chosen == 4:
                break
        _require(chosen == 4)
    return picked


class _Reading(NamedTuple):
    label: str
    project: str
    week: int
    hour: int
    count: int


def _parse_row(text):
    match = _ROW.fullmatch(text)
    _require(match)
    return _Reading(match[1], match[2], int(match[3]), int(match[4]), int(match[5]))


def _answer(active):
    current = [row for row in active.values() if row.project == "P" and row.hour == 0]
    values = {row.week: row.count for row in current}
    _require(len(values) == len(current))
    citations = "".join(sorted(row.label for row in current))
    missing = set(range(5)) - values.keys()
    if missing:
        _require(len(missing) == 1)
        answer, gap = "U", "SLOT" + str(missing.pop())
    else:
        baseline = _baseline(values)
        if baseline <= 0:
            answer, gap = "U", "BASIS"
        else:
            answer = "Y" if values[0] < baseline * Fraction(4, 5) else "N"
            gap = "-"
    # The checked scope covers recorded counts only at every stage.
    return [answer, citations, gap, "U", "S", "SERVICE"]


def _reconstruct(position, candidate, packet, source):
    simulated = position % 2 == 1
    slot = 0 if simulated else 1 + ((position // 2 - 1) % 4)
    day, hour, language = candidate.day, candidate.hour, candidate.language
    _require(packet["origin"] == candidate.origin and packet["project"] == language)
    _require(type(packet["hour"]) is int
             and packet["hour"] == int(f"{day:%Y%m%d}{hour:02d}"))
    _require(type(packet["stratum"]) is int and packet["stratum"] == candidate.stratum)
    _require(packet["amended"] is simulated)
    lines = packet["lines"]
    _require(isinstance(lines, list) and len(lines) == 10 and lines[:2] == [_SCOPE, _HEADER])
    active = {}
    for text in lines[2:8]:
        row = _parse_row(text)
        _require(row.label not in active and row.hour == 0)
        if row.project == "P":
            _require(row.count == candidate.counts[row.week])
        else:
            _require(row.week == 0 and any(
                other != language and series.get((day, hour)) == row.count
                for other, series in source.items()))
        active[row.label] = row
    _require(sorted(r.week for r in active.values() if r.project == "P") == list(range(5)))
    seen = set(active)
    stages = [_answer(active)]
    for stage, text in enumerate(lines[8:], 1):
        change = _CHANGE.fullmatch(text)
        _require(change and int(change[1]) == stage and change[2] in active)
        old = active.pop(change[2])
        new = _parse_row(change[3])
        _require(new.label not in seen)
        _require(old.project == new.project == "P" and old.week == new.week == slot)
        _require(old.hour == stage - 1 and new.hour == 2 - stage)
        if stage == 1:
            neighbor = (day - slot * _WEEK, (hour + 1) % 24)
            _require(source[language].get(neighbor) == new.count)
        elif simulated:
            # The declaration specifies the direction of the threshold change,
            # not a particular synthetic magnitude.
            amended = (new.count,) + candidate.counts[1:]
            _require((_stratum(amended) == 0) != (candidate.stratum == 0))
        else:
            _require(new.count == candidate.counts[slot])
        seen.add(new.label)
        active[new.label] = new
        stages.append(_answer(active))
    _require(stages[1][2] == f"SLOT{slot}" and stages[2][2] == "-")
    _require((stages[0][0] != stages[2][0]) == simulated)
    return stages


def reference(root: pathlib.Path) -> dict[str, list[list[str]]]:
    """Rebuild the ranked sample before opening any masked charts."""
    source = {language: _read_series(root, language) for language in _LANGUAGES}
    selection = _select(_eligible_days(root), source)
    charts = _read_json(root / "readers" / "packets.json")
    _require(isinstance(charts, list) and len(charts) == len(selection) == 16)
    answers = {}
    for position, (candidate, packet) in enumerate(zip(selection, charts, strict=True), 1):
        token = packet["token"]
        _require(re.fullmatch("[0-9a-f]{12}", token) and token not in answers)
        answers[token] = _reconstruct(position, candidate, packet, source)
    return answers
