"""Compare our Choghadiya and Gowri Panchangam periods with Drik Panchang's pages.

Usage: python tools/check_muhurta.py            (fetches drikpanchang.com; a few seconds per page)
Prints one line per city-day and a total. Times may differ by a minute from rounding.
"""
from __future__ import annotations

import html
import re
import subprocess
import sys
import time
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from engine.cities import CITIES  # noqa: E402
from engine.muhurta import CHOG, GOWRI, periods  # noqa: E402
from engine.panchang import compute_day  # noqa: E402

# Drik Panchang location ids (GeoNames ids) for a spread of our cities
GEO = {"dallas-tx": 4684888, "san-jose-ca": 5392171, "new-york-ny": 5128581, "toronto-on": 6167865,
       "london-uk": 2643743, "berlin-de": 2950159, "dubai-uae": 292223, "singapore": 1880252,
       "sydney-au": 2147714, "perth-au": 2063523}
URL = {"chog": "https://www.drikpanchang.com/muhurat/choghadiya.html",
       "gowri": "https://www.drikpanchang.com/tamil/tamil-gowri-panchangam.html"}
DRIK_NAME = {"Udvega": "Udveg", "Chara": "Char", "Labha": "Labh", "Amrita": "Amrit", "Kala": "Kaal",
             "Shubha": "Shubh", "Roga": "Rog", "Laabam": "Laabam"}


def drik(kind: str, geo: int, d: date) -> list[tuple]:
    url = f"{URL[kind]}?geoname-id={geo}&date={d:%d/%m/%Y}"
    s = subprocess.run(["curl", "-s", "-A", "Mozilla/5.0", url], capture_output=True, text=True).stdout
    t = html.unescape(re.sub(r"<[^>]+>", "|", re.sub(r"<script.*?</script>", "", s, flags=re.S)))
    i = t.find("Choose Date")
    toks = [x.strip() for x in t[i:t.find("Notes:", i)].split("|") if x.strip()]
    rows, k = [], 0
    while k < len(toks):
        m = re.fullmatch(r"([A-Za-z]+) - [A-Za-z]+", toks[k])
        if m and k + 5 < len(toks) and toks[k + 3] == "to":
            rows.append([DRIK_NAME.get(m.group(1), m.group(1)), toks[k + 1].lstrip("0") + " " + toks[k + 2],
                         toks[k + 4].lstrip("0") + " " + toks[k + 5], ""])
            k += 6
            continue
        if rows and toks[k] in ("Vaar Vela", "Kaal Vela", "Kaal Ratri"):
            rows[-1][3] = rows[-1][3] or toks[k]
        k += 1
    return rows


def minutes(s: str) -> int:
    t = datetime.strptime(s.split(" ")[0] + " " + s.split(" ")[1], "%I:%M %p")
    return t.hour * 60 + t.minute


def close(a: str, b: str) -> bool:
    return abs(minutes(a) - minutes(b)) % 1440 in (0, 1, 1439)


def main() -> None:
    # every weekday, both kinds, across all cities and seasons (DST on and off)
    days = [date(2026, 12, 20) + timedelta(n) for n in range(7)] + [date(2027, 3, 14) + timedelta(37 * n) for n in range(7)]
    cities = {c.slug: c for c in CITIES}
    ok = bad = 0
    for kind in ("chog", "gowri"):
        names = (CHOG if kind == "chog" else GOWRI)["en"]
        for k, d in enumerate(days):
            slug = list(GEO)[k % len(GEO)]
            ours = periods(compute_day(cities[slug], d), cities[slug].tz, kind)
            theirs = drik(kind, GEO[slug], d)
            diffs = []
            if len(theirs) != 16:
                diffs.append(f"Drik gave {len(theirs)} rows")
            for o, t in zip(ours, theirs):
                if names[o["n"]] != t[0] or not close(o["start"], t[1]) or not close(o["end"], t[2]) or o["vela"] != t[3]:
                    diffs.append(f"ours {names[o['n']]} {o['start']}-{o['end']} {o['vela']} / Drik {t[0]} {t[1]}-{t[2]} {t[3]}")
            print(kind, slug, d, "match" if not diffs else "DIFF", *diffs[:3], sep="  ")
            ok, bad = ok + (not diffs), bad + bool(diffs)
            time.sleep(1)
    print(f"{ok} days match, {bad} differ")


if __name__ == "__main__":
    main()
