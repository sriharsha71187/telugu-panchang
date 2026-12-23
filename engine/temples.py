"""Local temples and their upcoming events, per city.

data/temples.json is the curated list (name, address, website, the feed each
temple publishes). data/temple_events.json is refreshed weekly by
tools/temple_events.py from those feeds. Both are plain data: the build only
reads them, so a page never waits on a temple's website.
"""

import json
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

DATA = Path(__file__).resolve().parent.parent / "data"
MAX_TEMPLES = 8


def _load(name):
    p = DATA / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def _when(e):
    """'Sun, Dec 20 · 9:00 AM' style parts for one event."""
    d = date.fromisoformat(e["start"][:10])
    end = date.fromisoformat((e["end"] or e["start"])[:10])
    t = ""
    if not e["all_day"] and "T" in e["start"]:
        t = datetime.fromisoformat(e["start"]).strftime("%I:%M %p").lstrip("0")
    span = ""
    if end > d:
        span = end.strftime("%b ") + str(end.day)
    return d, t, span


def load(today: date | None = None, days_week: int = 7, days_later: int = 35) -> dict:
    """{city_slug: {temples, week, later, updated}} for every city with temples."""
    today = today or date.today()
    temples = _load("temples.json").get("temples", [])
    feed = _load("temple_events.json")
    events = feed.get("temples", {})
    by_id = {t["id"]: t for t in temples}
    out: dict[str, dict] = {}
    for t in temples:
        for c in t["cities"]:
            out.setdefault(c, {"temples": [], "week": [], "later": [], "updated": feed.get("generated")})
            out[c]["temples"].append(t)
    for c, v in out.items():
        # temples with a live calendar first, then by how well known they are
        v["temples"].sort(key=lambda t: (not t.get("feeds"), -t.get("reviews", 0)))
        v["temples"] = v["temples"][:MAX_TEMPLES]
        ids = {t["id"] for t in v["temples"]}
        rows = []
        for tid in ids:
            for e in events.get(tid, {}).get("events", []):
                d, t, span = _when(e)
                last = date.fromisoformat((e["end"] or e["start"])[:10])
                if last < today or d > today + timedelta(days=days_later):
                    continue
                rows.append(dict(e, temple=by_id[tid], day=max(d, today).isoformat(), time=t, until=span))
        rows.sort(key=lambda r: (r["day"], r["time"] == "", _minutes(r["time"]), r["title"]))
        week_end = (today + timedelta(days=days_week - 1)).isoformat()
        v["week"] = [r for r in rows if r["day"] <= week_end]
        # later: one-off events only; weekly pujas already show in "this week"
        v["later"] = [r for r in rows if r["day"] > week_end and r.get("repeats", 1) == 1][:12]
        v["has_feeds"] = any(t.get("feeds") for t in v["temples"])
    return out


def _minutes(t: str) -> int:
    if not t:
        return 0
    return datetime.strptime(t, "%I:%M %p").hour * 60 + datetime.strptime(t, "%I:%M %p").minute


def home_data(v: dict) -> dict:
    """What the home page shows for one city (templates/_temples_home.html; static/app.js drops days gone by):
    the coming events, or the temples themselves where none publishes a calendar we can read."""
    return {"n": len(v["temples"]),
            "ev": [[r["day"], (r["end"] or r["start"])[:10], r["time"], r["title"], r["url"], r["temple"]["name"]]
                   for r in (v["week"] + v["later"])[:16]],
            "t": [[t["name"], t["address"], t["website"]] for t in v["temples"][:4]]}


def by_day(rows: list) -> list:
    """Group event rows into [(iso_day, [rows])]."""
    groups: list = []
    for r in rows:
        if not groups or groups[-1][0] != r["day"]:
            groups.append((r["day"], []))
        groups[-1][1].append(r)
    return groups


def event_ld(city, rows: list) -> list:
    """schema.org Event objects. Google wants a venue address, which these have."""
    out = []
    for r in rows:
        t = r["temple"]
        if r["all_day"]:
            start, end = r["start"][:10], (r["end"] or r["start"])[:10]
        else:  # with the UTC offset, as Google asks for
            tz = ZoneInfo(city.tz)
            start, end = (datetime.fromisoformat(x).replace(tzinfo=tz).isoformat()
                          for x in (r["start"], r["end"] or r["start"]))
        out.append({
            "@context": "https://schema.org", "@type": "Event", "name": r["title"],
            "startDate": start, "endDate": end,
            "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
            "eventStatus": "https://schema.org/EventScheduled",
            "location": {"@type": "Place", "name": t["name"], "address": t["address"]},
            "organizer": {"@type": "Organization", "name": t["name"], "url": t["website"]},
            **({"url": r["url"]} if r.get("url") else {}),
        })
    return out
