"""Compare star birthdays of 2027 (engine/stardays.py) with published birthdays that are kept by star and solar month.
Run: python tools/check_stardays.py   or, to print one place's dates: python tools/check_stardays.py kochi ml"""
import json
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from engine.cities import CITIES  # noqa: E402
from engine.insights import REF_CITIES  # noqa: E402
from engine.panchang import compute_day  # noqa: E402
from engine.stardays import passages, star_dates  # noqa: E402

START, END = date(2026, 12, 1), date(2028, 1, 31)

# (place, calendar, solar month 0 = Medam / Chithirai, star 0 = Ashwini, date, whose)
PUBLISHED = [
    # Government of Kerala, public holidays for 2027. The star comes twice in Chingam, on Aug 18 and Sep 15
    ("kochi", "ml", 4, 23, "2027-09-15", "Sree Narayana Guru"),
    # hindupad.com and skanda-news.blogspot.com, thirunakshatram lists for 2026-27; hindutone.com for Ramanuja in New York
    ("chennai", "ta", 9, 6, "2027-01-22", "Embar"), ("chennai", "ta", 9, 9, "2027-01-24", "Thirumazhisai Azhwar"),
    ("chennai", "ta", 9, 12, "2027-01-27", "Koorathazhwar"), ("chennai", "ta", 10, 4, "2027-02-16", "Thirukachi Nambi"),
    ("chennai", "ta", 10, 6, "2027-02-18", "Kulasekara Azhwar"), ("chennai", "ta", 10, 9, "2027-02-21", "Manakkal Nambi"),
    ("chennai", "ta", 11, 7, "2027-03-18", "Selva Pillai"), ("chennai", "ta", 11, 11, "2027-03-22", "Sriranga Nachiyar"),
    ("chennai", "ta", 11, 12, "2027-03-23", "Thiruvarangathu Amudhanar"), ("chennai", "ta", 11, 21, "2027-04-02", "Periya Jeeyar"),
    ("chennai", "ta", 11, 26, "2027-04-07", "Periya Perumal"), ("chennai", "ta", 11, 3, "2027-04-11", "Namperumal"),
    ("chennai", "ta", 0, 13, "2027-04-20", "Madhurakavi Azhwar"), ("chennai", "ta", 0, 2, "2027-05-07", "Uyyakondar"),
    ("chennai", "ta", 0, 5, "2027-05-10", "Ramanuja"), ("chennai", "ta", 0, 6, "2027-05-11", "Mudaliandan"),
    ("chennai", "ta", 3, 10, "2027-08-05", "Andal"), ("new-york-ny", "ta", 0, 5, "2027-05-10", "Ramanuja"),
]


def table(name: str, cal: str) -> dict:
    city = REF_CITIES.get(name) or next(c for c in CITIES if c.slug == name)
    days = [compute_day(city, START + timedelta(n)) for n in range((END - START).days + 1)]
    runs = passages(days[0]["_jd"]["sr"] - 30, days[-1]["_jd"]["sr_next"])
    return {"place": [city.lat, city.lon, city.tz], "months": [
        [sign, [days[i]["date"] for i in main], {n: days[i]["date"] for n, i in other.items()}]
        for sign, main, other in star_dates(days, runs, cal)]}


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(json.dumps(table(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "ml")))
        sys.exit()
    tables, bad = {k: table(*k) for k in dict.fromkeys(x[:2] for x in PUBLISHED)}, 0
    for place, cal, sign, star, want, who in PUBLISHED:
        got = [main[star] for s, main, _ in tables[place, cal]["months"] if s == sign]
        bad += want not in got
        print("ok  " if want in got else "DIFF", place, who, want, "" if want in got else got)
    print(f"{len(PUBLISHED) - bad} of {len(PUBLISHED)} published dates match")
    sys.exit(bool(bad))
