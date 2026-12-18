"""Year-specific facts for the guides, derived from the computed days and events.

Everything here is recomputed at build time, so the guides stay correct when YEAR changes.
"""
from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from .panchang import City, dt_from_jd

HYDERABAD = City("hyderabad", "Hyderabad", "Telangana", "IN", 17.3850, 78.4867, "Asia/Kolkata")
# the Indian city each language's dates are compared with
REF_CITIES = {
    "hyderabad": HYDERABAD,
    "bengaluru": City("bengaluru", "Bengaluru", "Karnataka", "IN", 12.9716, 77.5946, "Asia/Kolkata"),
    "chennai": City("chennai", "Chennai", "Tamil Nadu", "IN", 13.0827, 80.2707, "Asia/Kolkata"),
    "kochi": City("kochi", "Kochi", "Kerala", "IN", 9.9312, 76.2673, "Asia/Kolkata"),
    "delhi": City("delhi", "Delhi", "Delhi", "IN", 28.6139, 77.2090, "Asia/Kolkata"),
    "ahmedabad": City("ahmedabad", "Ahmedabad", "Gujarat", "IN", 23.0225, 72.5714, "Asia/Kolkata"),
}


def _occurrences(events: list[dict], year: int) -> dict[tuple[str, int], dict]:
    """(event name, n-th occurrence in the year) -> event, for festivals and Ekadashis."""
    out, count = {}, defaultdict(int)
    for e in events:
        if e["kind"] in ("festival", "ekadashi") and e["date"].startswith(str(year)):
            k = (e["en"], count[e["en"]])
            count[e["en"]] += 1
            out[k] = e
    return out


def city_splits(cities, city_events, year):
    """Observances whose date is not the same in all cities, with cities grouped by date."""
    occ = {c.slug: _occurrences(city_events[c.slug], year) for c in cities}
    keys = sorted({k for o in occ.values() for k in o}, key=lambda k: min(
        o[k]["date"] for o in occ.values() if k in o))
    rows = []
    for k in keys:
        groups = defaultdict(list)
        for c in cities:
            e = occ[c.slug].get(k)
            if e:
                groups[e["date"]].append(c)
        if len(groups) > 1:
            g = sorted(groups.items())
            rows.append({"name": k[0], "kind": occ[cities[0].slug].get(k, {}).get("kind", "festival"),
                         "groups": [{"date": d, "cities": cs} for d, cs in g]})
    return rows


def india_compare(cities, city_events, ref_events, year, picks=("edison-nj", "dallas-tx", "san-jose-ca")):
    """Each observance with its Hyderabad date and the date in a few North American cities."""
    ref = _occurrences(ref_events, year)
    occ = {s: _occurrences(city_events[s], year) for s in picks}
    rows, earlier, later, same = [], 0, 0, 0
    for k, e in sorted(ref.items(), key=lambda kv: kv[1]["date"]):
        if k[0] in ("Bhogi", "Kanuma", "Holi"):
            continue
        local = [occ[s].get(k, {}).get("date") for s in picks]
        if None in local:
            continue
        diff = [(date.fromisoformat(x) - date.fromisoformat(e["date"])).days for x in local]
        main = diff[0]
        same += main == 0
        earlier += main < 0
        later += main > 0
        rows.append({"name": k[0], "kind": e["kind"], "india": e["date"], "local": local, "diff": diff,
                     "any": any(diff)})
    names = {c.slug: c.name for c in cities}
    return {"rows": rows, "cities": [names[s] for s in picks], "same": same, "earlier": earlier,
            "later": later, "total": len(rows)}


def _local(jd: float, tz: str) -> datetime:
    return dt_from_jd(jd, ZoneInfo(tz))


def _clock(dt: datetime) -> str:
    dt = (dt + timedelta(seconds=30)).replace(second=0, microsecond=0)
    return dt.strftime("%I:%M %p").lstrip("0")


def sun_stats(city: City, days: list[dict], year: int) -> dict:
    """Earliest and latest sunrise by the clock, and the shortest and longest day."""
    ys = [d for d in days if d["date"].startswith(str(year))]

    def mins(d):
        t = _local(d["_jd"]["sr"], city.tz)
        return t.hour * 60 + t.minute + t.second / 60

    early, late = min(ys, key=mins), max(ys, key=mins)
    length = lambda d: (d["_jd"]["ss"] - d["_jd"]["sr"]) * 24
    short, long_ = min(ys, key=length), max(ys, key=length)
    hm = lambda h: f"{int(h)} h {round((h - int(h)) * 60):02d} min"
    return {"early": {"date": early["date"], "time": early["sunrise"]},
            "late": {"date": late["date"], "time": late["sunrise"]},
            "short": {"date": short["date"], "len": hm(length(short))},
            "long": {"date": long_["date"], "len": hm(length(long_))},
            "rahu_short": round(length(short) / 8 * 60), "rahu_long": round(length(long_) / 8 * 60)}


def dst_dates(tz: str, year: int) -> tuple[str, str] | None:
    """Dates when the clocks move in `tz` during `year`, or None where there is no DST."""
    z = ZoneInfo(tz)
    d, prev, out = date(year, 1, 1), None, []
    while d.year == year:
        off = datetime(d.year, d.month, d.day, 12, tzinfo=z).utcoffset()
        if prev is not None and off != prev:
            out.append(d.isoformat())
        prev, d = off, d + timedelta(days=1)
    return tuple(out) if len(out) == 2 else None


def dst_jump(city: City, days: list[dict], year: int) -> dict | None:
    """Rahu kalam on the same weekday one week before and on the day the clocks spring forward."""
    dd = dst_dates(city.tz, year)
    if not dd:
        return None
    by = {d["date"]: d for d in days}
    on = by.get(dd[0])
    before = by.get((date.fromisoformat(dd[0]) - timedelta(days=7)).isoformat())
    return {"before": before, "on": on, "start": dd[0], "end": dd[1]}


def season_rahu(city: City, days: list[dict], year: int) -> dict:
    """Rahu kalam on the Wednesday nearest each solstice."""
    by = {d["date"]: d for d in days}

    def near(m, dday):
        t = date(year, m, dday)
        for k in range(7):
            for s in (t + timedelta(k), t - timedelta(k)):
                if s.weekday() == 2 and s.isoformat() in by:
                    return by[s.isoformat()]
    return {"june": near(6, 21), "dec": near(12, 21)}


def kartika_mondays(days: list[dict], year: int) -> list[str]:
    return [d["date"] for d in days if d["month"]["idx"] == 7 and not d["month"]["adhika"]
            and d["weekday"] == 1 and d["date"].startswith(str(year))]


def month_starts(days: list[dict], year: int) -> list[dict]:
    """First day of each amanta month in the year (the day after Amavasya at sunrise)."""
    out, prev = [], None
    for d in days:
        key = (d["month"]["idx"], d["month"]["adhika"])
        if prev is not None and key != prev and d["date"].startswith(str(year)):
            out.append({"date": d["date"], "en": d["month"]["en"], "te": d["month"]["te"],
                        "adhika": d["month"]["adhika"]})
        prev = key
    return out


def ekadashi_rules(events: list[dict], year: int) -> list[dict]:
    return [e for e in events if e["kind"] == "ekadashi" and e["date"].startswith(str(year))
            and e.get("rule") not in (None, "sunrise")]


def find(events, slug, year):
    return [e for e in events if e["slug"] == slug and e["date"].startswith(str(year))]


def dst_moves(tz: str, year: int) -> list[dict]:
    """The year's clock changes in `tz`, in date order, each marked forward or back."""
    z = ZoneInfo(tz)
    d, prev, out = date(year, 1, 1), None, []
    while d.year == year:
        off = datetime(d.year, d.month, d.day, 12, tzinfo=z).utcoffset()
        if prev is not None and off != prev:
            out.append({"date": d.isoformat(), "dir": "forward" if off > prev else "back"})
        prev, d = off, d + timedelta(days=1)
    return out


def india_diff(events: list[dict], ref_events: list[dict], year: int) -> dict:
    """How many of the year's festivals and Ekadashis fall earlier, later or on the same date as in India."""
    ref, own = _occurrences(ref_events, year), _occurrences(events, year)
    out = {"earlier": 0, "later": 0, "same": 0}
    for k, e in ref.items():
        if k[0] in ("Bhogi", "Kanuma", "Holi") or k not in own:
            continue
        diff = (date.fromisoformat(own[k]["date"]) - date.fromisoformat(e["date"])).days
        out["earlier" if diff < 0 else "later" if diff > 0 else "same"] += 1
    out["total"] = sum(out.values())
    return out
