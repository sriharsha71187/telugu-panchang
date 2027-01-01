"""Durmuhurtham, Varjyam, Amrita Kalam and Lagnam for one panchang day (sunrise to the next sunrise).

- Durmuhurtham: fixed muhurtas by weekday. Daytime has 15 equal muhurtas and so does the night.
- Varjyam and Amrita Kalam: each nakshatra is taken as 60 ghatis, whatever its real length. Each period starts at a
  fixed ghati of the nakshatra and lasts 4 ghatis, so both stretch and shrink with the nakshatra.
- Lagnam: the sidereal sign (Lahiri) rising on the eastern horizon at the city.

The tables match Drik Panchang's daily page (tools/check_daily.py compares them day by day). Drik's lagna times differ
from ours by up to 2.5 minutes, in step with the city's longitude (later in the Americas, earlier in Australia); ours
agree with the textbook ascendant formula to a few seconds.
"""
from __future__ import annotations

import math
from datetime import date, datetime
from functools import lru_cache
from zoneinfo import ZoneInfo

import swisseph as swe

from .panchang import NAK_SPAN, City, dt_from_jd, find_end, fmt, moon_lon, nakshatra_value

# 1-based muhurtas, Sunday first: (daytime muhurtas, night muhurtas)
DURMUHURTAM = [((14,), ()), ((9, 12), ()), ((4,), (7,)), ((8,), ()), ((6, 12), ()), ((4, 9), ()), ((1, 2), ())]

# starting ghati (of 60) for each nakshatra, Ashwini first; Mula has two Varjyams
VARJYAM = [(50,), (24,), (30,), (40,), (14,), (21,), (30,), (20,), (32,), (30,), (20,), (18,), (21,), (20,), (14,),
           (14,), (10,), (14,), (20, 56), (24,), (20,), (10,), (10,), (18,), (16,), (24,), (30,)]
AMRITA = [42, 48, 54, 52, 38, 35, 54, 44, 56, 54, 44, 42, 45, 44, 38, 38, 34, 38, 44, 48, 44, 34, 34, 42, 40, 48, 54]
GHATIS = 4


def durmuhurtam(sr: float, ss: float, sr_next: float, weekday: int) -> list[tuple[float, float]]:
    day, night = DURMUHURTAM[weekday]
    spans = [(sr + (n - 1) * (ss - sr) / 15, sr + n * (ss - sr) / 15) for n in day]
    spans += [(ss + (n - 1) * (sr_next - ss) / 15, ss + n * (sr_next - ss) / 15) for n in night]
    out: list[tuple[float, float]] = []
    for a, b in spans:  # Saturday's two muhurtas touch, so they are one period
        if out and abs(out[-1][1] - a) < 1e-9:
            out[-1] = (out[-1][0], b)
        else:
            out.append((a, b))
    return out


def nakshatra_start(jd: float) -> float:
    """JD at which the nakshatra running at jd began."""
    target = math.floor(nakshatra_value(jd)) * NAK_SPAN
    t = jd
    for _ in range(50):
        gap = (moon_lon(t, True) - target + 180) % 360 - 180
        t -= gap / 13.176
        if abs(gap) < 1e-8:
            break
    return t


def nakshatra_periods(sr: float, sr_next: float) -> tuple[list, list]:
    """(Varjyam, Amrita Kalam) periods that start between this sunrise and the next."""
    varjyam, amrita = [], []
    a = nakshatra_start(sr)
    k = int(nakshatra_value(sr)) % 27
    while a < sr_next:
        b = find_end(nakshatra_value, max(a, sr) + 1e-6, 27)
        ghati = (b - a) / 60
        for table, out in ((VARJYAM[k], varjyam), ((AMRITA[k],), amrita)):
            for g in table:
                s = a + g * ghati
                if sr <= s < sr_next:
                    out.append((s, s + GHATIS * ghati))
        a, k = b, (k + 1) % 27
    return varjyam, amrita


@lru_cache(maxsize=64)  # lagnas() steps through the day and asks for each moment up to four times
def ascendant(jd: float, lat: float, lon: float) -> float:
    return swe.houses_ex(jd, lat, lon, b"W", swe.FLG_SIDEREAL)[1][0]


def lagnas(sr: float, sr_next: float, lat: float, lon: float) -> list[tuple[int, float, float]]:
    """(sign 0..11, start, end) for each lagna of the day. The first is the one rising at sunrise,
    the last the one rising at the next sunrise."""
    def cross(sign: int, lo: float, hi: float) -> float:
        for _ in range(26):
            mid = (lo + hi) / 2
            if (ascendant(mid, lat, lon) - sign * 30 + 180) % 360 < 180:
                lo = mid
            else:
                hi = mid
        return hi

    def boundary(sign: int, near: float) -> float:
        """The first time after near that the given sign starts to rise."""
        step, t = 1 / 96, near
        while not ((ascendant(t, lat, lon) - sign * 30 + 180) % 360 < 180 <= (ascendant(t + step, lat, lon) - sign * 30 + 180) % 360
                   and (ascendant(t + step, lat, lon) - sign * 30) % 360 < 90):
            t += step
        return cross(sign, t, t + step)

    first = int(ascendant(sr, lat, lon) // 30)
    start = boundary(first, sr - 0.35)
    out = []
    for k in range(14):  # 13, or 14 around the day the Sun changes sign
        sign = (first + k) % 12
        end = boundary((sign + 1) % 12, start + 1e-6)
        out.append((sign, start, end))
        start = end
        if start >= sr_next:
            break
    return out


# ---------------------------------------------------------------- what the site publishes
SIGNS = ["Mesha", "Vrishabha", "Mithuna", "Karka", "Simha", "Kanya", "Tula", "Vrishchika", "Dhanu", "Makara", "Kumbha", "Meena"]
SIGNS_WESTERN = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn",
                 "Aquarius", "Pisces"]


def timings(day: dict, city: City) -> dict:
    """The four timings of a compute_day record, in the form the pages and data.json use. "lg" is the lagnam table:
    the first sign, its start in Unix minutes, then the length of each lagnam in minutes (short, as every day
    of every city carries it; static/app.js reads the same form)."""
    sr, ss, sr_next = (day["_jd"][k] for k in ("sr", "ss", "sr_next"))
    tz, ref = ZoneInfo(city.tz), date.fromisoformat(day["date"])

    def text(spans):
        out = []
        for a, b in spans:
            start, end = (fmt(dt_from_jd(t, tz), ref) for t in (a, b))
            if start.split(" ")[2:] == end.split(" ")[2:]:  # both after midnight: name the date once
                start = " ".join(start.split(" ")[:2])
            out.append(f"{start} to {end}")
        return out

    varjyam, amrita = nakshatra_periods(sr, sr_next)
    lag = lagnas(sr, sr_next, city.lat, city.lon)
    marks = [math.floor((jd - 2440587.5) * 1440 + 0.5) for jd in [lag[0][1]] + [b for _, _, b in lag]]
    return {"durmuhurtam": text(durmuhurtam(sr, ss, sr_next, day["weekday"])), "varjyam": text(varjyam),
            "amrita": text(amrita), "lg": [lag[0][0], marks[0]] + [b - a for a, b in zip(marks, marks[1:])]}


# the timings of the varjyam-durmuhurtham page: field in the published day, good/neutral/bad, English name
PERIODS = [("rahu", "bad", "Rahu Kalam"), ("yamagandam", "bad", "Yamagandam"), ("gulika", "neutral", "Gulika Kalam"),
           ("abhijit", "good", "Abhijit Muhurtam"), ("amrita", "good", "Amrita Kalam"),
           ("durmuhurtam", "bad", "Durmuhurtham"), ("varjyam", "bad", "Varjyam")]


def clock_span(text: str) -> tuple[int, int]:
    """"9:26 AM to 10:06 AM" as minutes from midnight of the panchang day; a date in the text means the day after.
    static/app.js (clockSpan) reads the same text."""
    def minutes(t):
        hm, ap = t.split(" ")[:2]
        h, m = map(int, hm.split(":"))
        return h % 12 * 60 + m + (720 if ap == "PM" else 0)

    a, b = text.split(" to ")
    start, end = minutes(a), minutes(b)
    dated = len(b.split(" ")) > 2
    if dated:
        end += 1440
        if len(a.split(" ")) > 2 or start < end - 1440:  # "1:20 AM to 2:44 AM Dec 23": both after midnight
            start += 1440
    return start, end


def day_periods(day: dict) -> list[dict]:
    """Every timing of a published day in time order: index into PERIODS, and its text."""
    out = []
    for n, (key, _, _) in enumerate(PERIODS):
        spans = day[key] or []
        out += [{"n": n, "text": t, "s": clock_span(t)[0]} for t in ([spans] if isinstance(spans, str) else spans)]
    return sorted(out, key=lambda p: (p["s"], p["n"]))


def lagna_rows(day: dict, tz: str) -> list[dict]:
    """The lagnam table of a published day: sign index with local start and end times."""
    z, ref = ZoneInfo(tz), date.fromisoformat(day["date"])
    sign, t, *lengths = day["lg"]
    out = []
    for k, n in enumerate(lengths):
        a, b = (fmt(datetime.fromtimestamp(m * 60, z), ref) for m in (t, t + n))
        out.append({"n": (sign + k) % 12, "start": a, "end": b})
        t += n
    return out
