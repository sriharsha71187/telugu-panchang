"""Compare our times for breaking the Ekadashi fast (engine/festivals.py parana) with published ones.

Usage: python tools/check_parana.py
Published windows for the fast of 2 January 2027 (3 January in India, Europe, the Gulf and Asia), read on 26 December 2026 from
hindutone.com, which says its Delhi, Hyderabad, New York, Vancouver, Seattle and Bay Area rows match Drik Panchang.
"""
from __future__ import annotations

import sys
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from engine.cities import CITIES  # noqa: E402
from engine.festivals import ekadashis, parana  # noqa: E402
from engine.insights import REF_CITIES  # noqa: E402
from engine.panchang import compute_day  # noqa: E402

PUBLISHED = {  # slug: (day the fast is broken, from, to)
    "hyderabad": (4, "6:47 AM", "9:01 AM"), "chennai": (4, "6:32 AM", "8:49 AM"), "bengaluru": (4, "6:43 AM", "9:00 AM"),
    "edison-nj": (3, "12:59 PM", "2:51 PM"), "chicago-il": (3, "12:51 PM", "2:41 PM"),
    "houston-tx": (3, "1:28 PM", "3:31 PM"), "dallas-tx": (3, "1:32 PM", "3:33 PM"), "san-jose-ca": (3, "9:10 AM", "9:18 AM"),
    "los-angeles-ca": (3, "12:57 PM", "2:57 PM"), "seattle-wa": (3, "9:10 AM", "9:40 AM"), "toronto-on": (3, "1:16 PM", "3:05 PM"),
    "vancouver-bc": (3, "10:10 AM", "10:48 AM"), "calgary-ab": (3, "11:10 AM", "11:16 AM"), "edmonton-ab": (3, "11:10 AM", "11:22 AM"),
    "winnipeg-mb": (3, "2:23 PM", "4:01 PM"), "london-uk": (4, "8:06 AM", "9:42 AM"), "sydney-au": (4, "5:50 AM", "8:42 AM"),
    "melbourne-au": (4, "6:04 AM", "9:00 AM"), "dubai-uae": (4, "7:05 AM", "9:13 AM"), "singapore": (4, "7:08 AM", "9:32 AM"),
    "kuala-lumpur-my": (4, "7:20 AM", "9:43 AM"), "frankfurt-de": (4, "8:24 AM", "10:03 AM"),
}


OTHERS = [  # (city, around, day the fast is broken, from, to), for other cases: Drik Panchang for Delhi in May, hindutone.com for the rest
    ("delhi", "2027-05-16", "2027-05-17", "5:29 AM", "8:13 AM"), ("delhi", "2027-06-14", "2027-06-15", "1:45 PM", "4:33 PM"),
    ("hyderabad", "2027-06-14", "2027-06-15", "8:13 AM", "8:20 AM"), ("delhi", "2027-07-29", "2027-07-30", "1:49 PM", "4:31 PM"),
]


def minutes(t: str) -> int:
    d = datetime.strptime(t, "%I:%M %p")
    return d.hour * 60 + d.minute


def main() -> int:
    known = {c.slug: c for c in CITIES} | dict(REF_CITIES)
    bad = 0
    rows = [(slug, "2027-01-02", f"2027-01-{day:02d}", a, b) for slug, (day, a, b) in PUBLISHED.items()] + OTHERS
    for slug, around, day, a, b in rows:
        c = known[slug]
        days = [compute_day(c, date.fromisoformat(around) + timedelta(n)) for n in range(-4, 6)]
        p = parana(days, ekadashis(days)[0]["i"], c.tz)
        off = max(abs(minutes(p["from"]) - minutes(a)), abs(minutes(p["to"]) - minutes(b)))
        ok = p["date"] == day and off <= 3
        bad += not ok
        print("ok " if ok else "BAD", f"{c.name}: ours {p['date']} {p['from']} to {p['to']}, published {day} {a} to {b}")
    print(f"{bad} differ by more than 3 minutes")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
