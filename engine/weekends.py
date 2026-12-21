"""Which festivals make a long weekend, and how many days off each one needs.

Weekends are Saturday and Sunday everywhere we list, except Qatar, Oman, Kuwait, Saudi Arabia and
Bahrain, where they are Friday and Saturday. Public holidays are not counted.
"""
from __future__ import annotations

from datetime import date, timedelta

FRI_SAT = {"QA", "OM", "KW", "SA", "BH"}


def weekend_days(country: str) -> set[int]:
    """Python weekday numbers (Monday 0) of the weekend."""
    return {4, 5} if country in FRI_SAT else {5, 6}


def plans(festivals: list[dict], country: str, year: int) -> list[dict]:
    """Festivals of the year grouped into runs of consecutive days, each with its best break.

    A run on working days is joined to the nearest weekend when that takes at most one extra day off
    on each side (a "bridge" day). Returns, per run: the festivals, the days off to take, and the
    first and last day of the break."""
    wk = weekend_days(country)
    is_off = lambda d: d.weekday() in wk  # noqa: E731
    by_day: dict[date, list[dict]] = {}
    for e in festivals:
        d = date.fromisoformat(e["date"])
        if d.year == year:
            by_day.setdefault(d, []).append(e)
    runs: list[list[date]] = []
    for d in sorted(by_day):
        if runs and (d - runs[-1][-1]).days == 1:
            runs[-1].append(d)
        else:
            runs.append([d])
    out = []
    for run in runs:
        start, end = run[0], run[-1]
        leave = [d for d in run if not is_off(d)]
        # bridge one working day on each side when a weekend sits right behind it
        before, after = start - timedelta(days=1), end + timedelta(days=1)
        # (only while the whole plan stays at two days off or fewer)
        if leave and len(leave) < 2 and not is_off(before) and is_off(before - timedelta(days=1)):
            leave.insert(0, before)
            start = before
        if leave and len(leave) < 2 and not is_off(after) and is_off(after + timedelta(days=1)):
            leave.append(after)
            end = after
        while is_off(start - timedelta(days=1)):
            start -= timedelta(days=1)
        while is_off(end + timedelta(days=1)):
            end += timedelta(days=1)
        length = (end - start).days + 1
        if not leave:
            kind = "weekend"
        elif length >= 3 and len(leave) <= 2:
            kind = "long"
        else:
            kind = "midweek"
        out.append({"days": [(d.isoformat(), by_day[d]) for d in run], "leave": [d.isoformat() for d in leave],
                    "start": start.isoformat(), "end": end.isoformat(), "length": length, "kind": kind})
    return out
