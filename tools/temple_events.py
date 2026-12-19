"""Fetch upcoming events from local temples' own public calendars.

Reads data/temples.json (the curated list of temples per city and the feed each
one publishes) and writes data/temple_events.json, which build.py turns into the
"At local temples" section of each city page.

Feed types:
  tribe   WordPress "The Events Calendar" REST API (/wp-json/tribe/events/v1/events)
  ics     any iCalendar file (temple calendar exports, webcal links)
  gcal    a public Google Calendar id (fetched as its public .ics)
  jsonld  a web page carrying schema.org Event JSON-LD

A temple whose feed fails this run keeps the events it had last time, so one
broken site never empties a city. Run weekly by .github/workflows/temple-events.yml.

usage: python tools/temple_events.py [--days 35] [--only city-slug] [--verbose]
"""

import argparse
import datetime as dt
import html
import json
import re
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
TEMPLES = ROOT / "data" / "temples.json"
OUT = ROOT / "data" / "temple_events.json"
UA = "Mozilla/5.0 (compatible; NRIPanchangEvents/1.0; +https://nripanchang.com/about.html)"

# Routine items that every temple runs daily; they would crowd out real events.
ROUTINE = re.compile(
    r"^(daily|temple (hours|timings)|closed|open|darshan( hours)?|aarti|arati|"
    r"morning|evening|suprabhatam|nitya|recurring events?)\b"
    r"|rental|donation|fundrais|toy .*drive|volunteer",
    re.I,
)


def city_zones():
    src = (ROOT / "engine" / "cities.py").read_text()
    return dict(re.findall(r'City\("([^"]+)",.*"([A-Za-z_]+/[A-Za-z_/]+)"\),?$', src, re.M))


def get(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(5_000_000).decode("utf-8", "replace")


def clean(s):
    s = html.unescape(re.sub(r"<[^>]+>", " ", s or ""))
    return re.sub(r"\s+", " ", s).strip()


def ev(title, start, end, all_day, url):
    return {"title": clean(title)[:120], "start": start, "end": end, "all_day": all_day, "url": url or ""}


# ---- feed readers: each returns a list of events with local ISO times --------

def read_tribe(url, tz, start, end):
    base = url.split("/wp-json")[0].rstrip("/")
    out, page = [], 1
    while page <= 5:
        q = urllib.parse.urlencode({"start_date": start.isoformat(), "end_date": end.isoformat(),
                                    "per_page": 50, "page": page})
        data = json.loads(get(f"{base}/wp-json/tribe/events/v1/events?{q}"))
        for e in data.get("events", []):
            allday = bool(e.get("all_day"))
            if allday:
                sl, tl = e["start_date"][:10], e["end_date"][:10]
            else:  # the UTC fields avoid sites whose time zone is a bare "UTC-6" offset
                utc = dt.timezone.utc
                sl = to_local(dt.datetime.fromisoformat(e["utc_start_date"]).replace(tzinfo=utc), tz)
                tl = to_local(dt.datetime.fromisoformat(e["utc_end_date"]).replace(tzinfo=utc), tz)
            out.append(ev(e.get("title"), sl, tl, allday, e.get("url")))
        if not data.get("next_rest_url"):
            break
        page += 1
    return out


def to_local(d, tz):
    return d.astimezone(tz).replace(tzinfo=None).isoformat(timespec="minutes")


def read_ics(url, tz, start, end):
    import icalendar
    import recurring_ical_events

    text = get(url.replace("webcal://", "https://"))
    cal = icalendar.Calendar.from_ical(text)
    out = []
    for c in recurring_ical_events.of(cal).between(start, end + dt.timedelta(days=1)):
        s = c.get("DTSTART").dt
        e = c.get("DTEND").dt if c.get("DTEND") else s
        if isinstance(s, dt.datetime):
            s = s if s.tzinfo else s.replace(tzinfo=tz)
            e = e if isinstance(e, dt.datetime) and e.tzinfo else (
                e.replace(tzinfo=tz) if isinstance(e, dt.datetime) else s)
            out.append(ev(str(c.get("SUMMARY", "")), to_local(s, tz), to_local(e, tz), False, str(c.get("URL", ""))))
        else:
            last = e - dt.timedelta(days=1) if e > s else s
            out.append(ev(str(c.get("SUMMARY", "")), s.isoformat(), last.isoformat(), True, str(c.get("URL", ""))))
    return out


def read_gcal(cal_id, tz, start, end):
    url = f"https://calendar.google.com/calendar/ical/{urllib.parse.quote(cal_id)}/public/basic.ics"
    return read_ics(url, tz, start, end)


def read_jsonld(url, tz, start, end):
    page = get(url)
    out = []
    for block in re.findall(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', page, re.S | re.I):
        try:
            data = json.loads(block.strip())
        except ValueError:
            continue
        stack = data if isinstance(data, list) else [data]
        while stack:
            item = stack.pop()
            if isinstance(item, dict):
                if "@graph" in item:
                    stack.extend(item["@graph"])
                kind = item.get("@type")
                if (kind == "Event" or (isinstance(kind, list) and "Event" in kind)) and item.get("startDate"):
                    try:
                        out.append(jsonld_event(item, tz, url))
                    except ValueError:
                        pass  # malformed dates on one item
            elif isinstance(item, list):
                stack.extend(item)
    return out


def jsonld_event(item, tz, page_url):
    sd, ed = str(item["startDate"]), str(item.get("endDate") or item["startDate"])
    if "T" in sd:
        s = dt.datetime.fromisoformat(sd.replace("Z", "+00:00"))
        e = dt.datetime.fromisoformat(ed.replace("Z", "+00:00"))
        s = s if s.tzinfo else s.replace(tzinfo=tz)
        e = e if e.tzinfo else e.replace(tzinfo=tz)
        return ev(item.get("name"), to_local(s, tz), to_local(e, tz), False, item.get("url") or page_url)
    dt.date.fromisoformat(sd[:10])
    return ev(item.get("name"), sd[:10], ed[:10], True, item.get("url") or page_url)


def read_squarespace(url, tz, start, end):
    """A Squarespace events page; ?format=json lists its upcoming items."""
    data = json.loads(get(url.split("?")[0] + "?format=json"))
    out = []
    for it in data.get("upcoming", []) + data.get("items", []):
        if "startDate" not in it:
            continue
        s = dt.datetime.fromtimestamp(it["startDate"] / 1000, dt.timezone.utc)
        e = dt.datetime.fromtimestamp(it.get("endDate", it["startDate"]) / 1000, dt.timezone.utc)
        link = urllib.parse.urljoin(url, it.get("fullUrl", ""))
        out.append(ev(it.get("title"), to_local(s, tz), to_local(e, tz), False, link))
    return out


READERS = {"squarespace": read_squarespace, "tribe": read_tribe, "ics": read_ics, "gcal": read_gcal, "jsonld": read_jsonld}


def in_window(e, start, end):
    s, t = e["start"][:10], e["end"][:10] or e["start"][:10]
    return t >= start.isoformat() and s <= end.isoformat()


def tidy(events, start, end):
    """Keep real upcoming events: drop routine, long-running and daily-repeating items,
    and fold a title that repeats (a weekly puja) into its first date."""
    seen, out = {}, []
    for e in sorted(events, key=lambda e: e["start"]):
        if not e["title"] or ROUTINE.search(e["title"]) or not in_window(e, start, end):
            continue
        s, t = dt.date.fromisoformat(e["start"][:10]), dt.date.fromisoformat((e["end"] or e["start"])[:10])
        if (t - s).days > 14 or s < start - dt.timedelta(days=2):
            continue  # season banners and programs that began long ago say nothing about this week
        key = e["title"].lower()
        if key in seen:
            seen[key]["repeats"] += 1
            continue
        e = dict(e, repeats=1)
        seen[key] = e
        out.append(e)
    days = max((end - start).days, 1)
    return [e for e in out if e["repeats"] * 7 / days < 2.5]  # more than ~2x a week = daily routine


def fetch_temple(t, zones, start, end, verbose=False):
    tz = ZoneInfo(zones[t["cities"][0]])
    events, errors = [], []
    for f in t.get("feeds", []):
        try:
            events += READERS[f["type"]](f["url"], tz, start, end)
        except Exception as exc:  # one bad feed must not stop the run
            errors.append(f"{f['type']} {f['url'][:60]}: {str(exc)[:120]}")
    if verbose:
        print(f"{t["cities"][0]:16} {t['name'][:40]:40} {len(events):4} {'; '.join(errors)}", file=sys.stderr)
    return t["id"], tidy(events, start, end), errors


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=35)
    ap.add_argument("--only")
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()

    temples = json.loads(TEMPLES.read_text())["temples"]
    zones = city_zones()
    todo = [t for t in temples if t.get("feeds") and (not a.only or a.only in t["cities"])]
    start = dt.date.today() - dt.timedelta(days=1)
    end = start + dt.timedelta(days=a.days)

    old = {}
    if Path(a.out).exists():
        old = json.loads(Path(a.out).read_text()).get("temples", {})

    with ThreadPoolExecutor(12) as ex:
        results = list(ex.map(lambda t: fetch_temple(t, zones, start, end, a.verbose), todo))

    out, ok, kept = {}, 0, 0
    for tid, events, errors in results:
        if errors and not events and tid in old:
            # Keep last week's still-upcoming events when a site is down.
            prev = [e for e in old[tid].get("events", []) if e["end"][:10] >= start.isoformat()]
            out[tid] = {"events": prev, "fetched": old[tid].get("fetched"), "error": errors[0]}
            kept += 1
        else:
            out[tid] = {"events": events, "fetched": dt.date.today().isoformat()}
            if errors:
                out[tid]["error"] = errors[0]
            else:
                ok += 1
    if a.only:  # partial run: leave other cities alone
        out = {**old, **out}
    Path(a.out).parent.mkdir(exist_ok=True)
    Path(a.out).write_text(json.dumps({"generated": dt.date.today().isoformat(), "window_days": a.days,
                                       "temples": out}, indent=1, ensure_ascii=False) + "\n")
    n = sum(len(v["events"]) for v in out.values())
    print(f"{len(todo)} temple feeds: {ok} fine, {kept} kept from last run, {n} events")


if __name__ == "__main__":
    main()
