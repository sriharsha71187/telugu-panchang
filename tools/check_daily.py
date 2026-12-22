"""Compare our Durmuhurtham, Varjyam, Amrita Kalam and Lagnam with Drik Panchang's daily page.

Usage: python tools/check_daily.py [cache-dir]     (fetches drikpanchang.com, a few seconds per page, and keeps the pages)
Covers four weeks in Dallas (every nakshatra and weekday) and 40 days across ten other cities and all seasons.
Prints the days that differ and a total per item. One known difference is a slip on Drik's page: Singapore, 23 March
2027, where a period starting seconds before midnight is printed as 12:00 PM.
"""
from __future__ import annotations

import html
import re
import subprocess
import sys
import tempfile
import time
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from engine import daily  # noqa: E402
from engine.cities import CITIES  # noqa: E402
from engine.panchang import compute_day, dt_from_jd  # noqa: E402

DALLAS = ("dallas-tx", 4684888)
OTHERS = [("san-jose-ca", 5392171), ("new-york-ny", 5128581), ("toronto-on", 6167865), ("london-uk", 2643743),
          ("berlin-de", 2950159), ("dubai-uae", 292223), ("singapore", 1880252), ("sydney-au", 2147714),
          ("perth-au", 2063523), ("helsinki-fi", 658225)]
SAMPLE = [(*DALLAS, date(2026, 12, 22) + timedelta(n)) for n in range(29)] + \
         [(*OTHERS[n % 10], date(2027, 2, 3) + timedelta(8 * n)) for n in range(40)]
SIGNS = daily.SIGNS
NAMES = ("Dur Muhurtam", "Varjyam", "Amrit Kalam")
TOLERANCE = 2         # minutes; Drik drops the seconds and we round
LAGNA_TOLERANCE = 3   # Drik's lagna runs up to 2.5 minutes off with the city's longitude (see engine/daily.py)


def page(cache: Path, geo: int, d: date) -> str:
    f = cache / f"{geo}_{d}.html"
    if not f.exists() or not f.stat().st_size:
        url = f"https://www.drikpanchang.com/panchang/day-panchang.html?geoname-id={geo}&date={d:%d/%m/%Y}"
        f.write_bytes(subprocess.run(["curl", "-s", "-A", "Mozilla/5.0", url], capture_output=True).stdout)
        time.sleep(2)
    return f.read_text(encoding="utf-8")


def cells(s: str) -> list[str]:
    s = re.sub(r"<(script|style).*?</\1>", "", s, flags=re.S)
    return [x.strip() for x in html.unescape(re.sub(r"<[^>]+>", "|", s)).split("|") if x.strip()]


TIME = r"(\d\d:\d\d)\|([AP]M)(?:\|,\|([A-Z][a-z]{2} \d+))?"


def stamp(hm: str, ap: str, day: str | None, d: date) -> datetime:
    t = datetime.strptime(f"{hm} {ap}", "%I:%M %p").time()
    out = datetime.combine(d, t)
    if day:
        while f"{out:%b %d}" != f"{day.split()[0]} {int(day.split()[1]):02d}":
            out += timedelta(1)
            if (out.date() - d).days > 3:
                raise ValueError(day)
    return out


def merged(spans: list) -> list:
    """Drik lists Saturday's two adjoining muhurtas one by one; we show them as one period."""
    out: list = []
    for a, b in sorted(spans):
        if out and out[-1][1] == a:
            out[-1] = (out[-1][0], b)
        else:
            out.append((a, b))
    return out


def drik(s: str, d: date) -> dict:
    """Period lists by name. Each table row holds two columns of name and value; a blank name continues the
    name above it in the same column."""
    out: dict[str, list] = {n: [] for n in NAMES}
    part = s[s.index("Inauspicious Timings</h3>") - 9000:s.index("Anandadi and Tamil Yoga</h3>")]
    part = part[part.index("Auspicious Timings</h3>"):]
    above = ["", ""]
    for row in part.split('<div class="dpTableRow">')[1:]:
        found = re.findall(r'<div class="dpTableCell dpTable(Key|Value)">(.*?)</div>', row, flags=re.S)
        for col in range(len(found) // 2):
            key, value = ("|".join(cells(v)) for _, v in found[2 * col:2 * col + 2])
            above[col] = key or above[col]
            m = re.search(rf"{TIME}\|to\|{TIME}", value)
            if above[col] in out and m:
                out[above[col]].append((stamp(*m.group(1, 2, 3), d), stamp(*m.group(4, 5, 6), d)))
    out["Dur Muhurtam"] = merged(out["Dur Muhurtam"])
    t = "|".join(cells(s))
    i = t.index("Udaya Lagna Muhurta|for the day")
    out["lagna"] = [(SIGNS.index(m.group(1)), stamp(*m.group(2, 3, 4), d), stamp(*m.group(5, 6, 7), d))
                    for m in re.finditer(rf"({'|'.join(SIGNS)}) - {TIME}\|to\|{TIME}", t[i:t.index("Notes:", i)])]
    return out


def main() -> None:
    cache = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp())
    cities = {c.slug: c for c in CITIES}
    ok, bad = Counter(), Counter()
    worst: dict[str, float] = {}
    for slug, geo, d in SAMPLE:
        city = cities[slug]
        theirs = drik(page(cache, geo, d), d)
        r = compute_day(city, d)
        sr, ss, srn = (r["_jd"][k] for k in ("sr", "ss", "sr_next"))
        tz = ZoneInfo(city.tz)

        def local(jd):
            return dt_from_jd(jd, tz).replace(tzinfo=None)

        varjyam, amrita = daily.nakshatra_periods(sr, srn)
        ours = {"Dur Muhurtam": daily.durmuhurtam(sr, ss, srn, r["weekday"]), "Varjyam": varjyam, "Amrit Kalam": amrita}
        for name in NAMES:
            mine, his = [(local(a), local(b)) for a, b in ours[name]], theirs[name]
            off = max((abs((x - y).total_seconds()) / 60 for p, q in zip(mine, his) for x, y in zip(p, q)), default=0)
            same = len(mine) == len(his) and off <= TOLERANCE
            (ok if same else bad)[name] += 1
            if same:
                worst[name] = max(worst.get(name, 0), off)
            else:
                show = [" ".join(f"{a:%d %H:%M}-{b:%H:%M}" for a, b in ps) or "none" for ps in (mine, his)]
                print(slug, d, name, f"ours {show[0]}", f"Drik {show[1]}", sep="  ")
        lag = daily.lagnas(sr, srn, city.lat, city.lon)
        diffs = []
        for (s, a, b), t in zip(lag, theirs["lagna"]):
            off = max(abs((local(a) - t[1]).total_seconds()), abs((local(b) - t[2]).total_seconds())) / 60
            worst["Lagna"] = max(worst.get("Lagna", 0), off)
            if s != t[0] or off > LAGNA_TOLERANCE:
                diffs.append(f"ours {SIGNS[s]} {local(a):%H:%M:%S}-{local(b):%H:%M:%S}, Drik {SIGNS[t[0]]} {t[1]:%H:%M}-{t[2]:%H:%M}")
        if len(theirs["lagna"]) not in (len(lag) - 1, len(lag) - 2):  # Drik leaves out the ones rising at the next sunrise
            diffs.append(f"{len(lag)} lagnas, Drik {len(theirs['lagna'])}")
        (bad if diffs else ok)["Lagna"] += 1
        if diffs:
            print(slug, d, "Lagna", *diffs[:3], sep="  ")
    for name in (*NAMES, "Lagna"):
        print(f"{name}: {ok[name]} days match, {bad[name]} differ, largest gap {worst.get(name, 0):.1f} min")


if __name__ == "__main__":
    main()
