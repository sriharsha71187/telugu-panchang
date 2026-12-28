"""Birthdays by tithi (janma tithi): the day each tithi of each lunar month is kept in a city. Used by
templates/hindu_birthday.html through {city}/tithi-days.json; checked in tools/check_tithidays.py.

A tithi belongs to the day whose sunrise it holds. If it holds two sunrises the first day counts and the second is given
as well; if it holds none, the day it begins. Months are amanta. An extra (adhika) month is left out: a birthday is kept in
the regular month of that name.
"""
from __future__ import annotations

from .panchang import find_end, lunar_month_at, tithi_value


def tithis(first: float, last: float) -> list[tuple[int, int, bool, float, float]]:
    """(lunar month, tithi 0..29, adhika, start, end) between two moments. The same for every city."""
    out, a = [], first
    while a < last:
        b = find_end(tithi_value, a, 30)
        mid = (a + b) / 2
        out.append((lunar_month_at(mid)[0], int(tithi_value(mid)) % 30, lunar_month_at(mid)[1], a, b))
        a = b
    return out[1:]  # the first one had already begun


def tithi_dates(days: list[dict], runs: list[tuple]) -> list[list]:
    """[month, [day index for each of the 30 tithis, None outside `days`], {tithi: the second day}] for each lunar month."""
    sunrise = [d["_jd"]["sr"] for d in days]
    out, key, k = [], None, 0
    for n, (month, tithi, adhika, a, b) in enumerate(runs):
        if adhika:
            continue
        if month != key:
            out.append([month, [None] * 30, {}])
            key = month
        while k < len(sunrise) and sunrise[k] < a:
            k += 1
        inside = [i for i in range(k, min(k + 3, len(sunrise))) if sunrise[i] < b]
        if k == 0 and not inside or k >= len(sunrise):
            continue
        out[-1][1][tithi] = inside[0] if inside else k - 1
        if len(inside) > 1:
            out[-1][2][tithi] = inside[1]
    return [m for m in out if any(x is not None for x in m[1])]
