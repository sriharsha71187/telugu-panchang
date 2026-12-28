"""Compare birthdays by tithi (engine/tithidays.py) with published 2027 dates of birthdays kept by tithi, and write the
births that kundli/test/birthday.mjs compares with the browser's own calculation.
Run: python tools/check_tithidays.py   or: python tools/check_tithidays.py births > kundli/test/births.json"""
import json
import random
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from engine.cities import CITIES  # noqa: E402
from engine.insights import REF_CITIES  # noqa: E402
from engine.panchang import compute_day, lunar_month_at, swe, tithi_value  # noqa: E402
from engine.tithidays import tithi_dates, tithis  # noqa: E402

START, END = date(2026, 12, 1), date(2028, 1, 31)

# (place, amanta month 0 = Chaitra, tithi 0..29, date, whose)
PUBLISHED = [
    # Sri Ramakrishna Math, Chennai: festival calendar 2026-27. The tithis are the ones the Order keeps.
    ("chennai", 8, 8, "2026-12-18", "Swami Premananda"), ("chennai", 8, 21, "2026-12-30", "Sarada Devi"),
    ("chennai", 8, 25, "2027-01-03", "Swami Shivananda"), ("chennai", 9, 5, "2027-01-14", "Swami Saradananda"),
    ("chennai", 9, 13, "2027-01-21", "Swami Turiyananda"), ("chennai", 9, 21, "2027-01-28", "Swami Vivekananda"),
    ("chennai", 10, 1, "2027-02-08", "Swami Brahmananda"), ("chennai", 10, 3, "2027-02-10", "Swami Trigunatitananda"),
    ("chennai", 10, 14, "2027-02-20", "Swami Adbhutananda"), ("chennai", 11, 1, "2027-03-10", "Sri Ramakrishna"),
    ("chennai", 11, 14, "2027-03-22", "Sri Chaitanya"), ("chennai", 11, 18, "2027-03-26", "Swami Yogananda"),
    # calendarific.com, prokerala.com, officeholidays.com and, for Shankaracharya, hindutone.com quoting Drik Panchang
    ("delhi", 10, 14, "2027-02-20", "Guru Ravidas"), ("delhi", 1, 4, "2027-05-10", "Shankaracharya (no sunrise)"),
    ("delhi", 2, 2, "2027-06-07", "Maharana Pratap"), ("delhi", 2, 14, "2027-06-18", "Kabir (two sunrises)"),
    ("delhi", 4, 6, "2027-08-08", "Tulsidas"), ("delhi", 6, 14, "2027-10-15", "Valmiki"),
    ("new-york-ny", 1, 4, "2027-05-10", "Shankaracharya"),
]


def table(name: str) -> list[list]:
    city = REF_CITIES.get(name) or next(c for c in CITIES if c.slug == name)
    days = [compute_day(city, START + timedelta(n)) for n in range((END - START).days + 1)]
    runs = tithis(days[0]["_jd"]["sr"] - 3, days[-1]["_jd"]["sr_next"])
    iso = lambda i: None if i is None else days[i]["date"]
    return [[m, [iso(i) for i in main], {t: iso(i) for t, i in two.items()}] for m, main, two in tithi_dates(days, runs)]


if __name__ == "__main__":
    if sys.argv[1:] == ["births"]:
        random.seed(27)
        rows = []
        for _ in range(500):
            ms = random.randrange(-2208988800, 1924992000) * 1000
            jd = ms / 864e5 + 2440587.5
            m, adhika = lunar_month_at(jd)
            rows.append([ms, m, int(adhika), round(tithi_value(jd), 4)])
        print(json.dumps(rows))
        sys.exit()
    tables, bad = {k: table(k) for k in dict.fromkeys(x[0] for x in PUBLISHED)}, 0
    for place, month, tithi, want, who in PUBLISHED:
        got = [main[tithi] for m, main, _ in tables[place] if m == month]
        bad += want not in got
        print("ok  " if want in got else "DIFF", place, who, want, "" if want in got else got)
    print(f"{len(PUBLISHED) - bad} of {len(PUBLISHED)} published dates match")
    sys.exit(bool(bad))
