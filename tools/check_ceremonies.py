"""Compare our muhurat dates (engine/ceremonies.py) with published 2027 lists, and say why any date is missing.

Usage: python tools/check_ceremonies.py
The lists were read on 25 December 2026: weddings from kundligpt.com and griha pravesh from housegyan.com for New Delhi,
griha pravesh for San Jose and vehicles for Boston (January to March) from vaya.so. They follow slightly different rules
from ours and from each other, so a difference is not an error by itself; each missing date must have a reason below.
"""
from __future__ import annotations

import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from engine import ceremonies as cer  # noqa: E402
from engine.cities import CITIES  # noqa: E402
from engine.panchang import NAK_EN, City, compute_day  # noqa: E402

DELHI = City("delhi", "New Delhi", "Delhi", "IN", 28.6139, 77.2090, "Asia/Kolkata")
BY_SLUG = {c.slug: c for c in CITIES}
LISTS = [
    ("wedding", DELHI, 12, "1/15 1/20 1/24 1/30 1/31 2/10 2/11 2/21 2/22 2/25 3/1 3/10 3/14 3/15 4/18 4/21 4/23 4/25 4/26 4/28 5/7 "
     "5/8 5/9 5/15 5/20 5/21 5/22 5/23 5/24 5/30 6/4 6/5 6/10 6/13 6/16 6/19 6/20 6/21 6/26 11/11 11/15 11/28 11/29 12/2 12/8 12/9 12/13"),
    ("home", DELHI, 12, "1/1 2/10 2/11 2/15 2/22 2/24 2/25 2/27 3/3 3/4 3/10 3/11 3/15 3/22 3/24 3/26 3/27 3/31 4/1 5/7 5/8 5/15 5/17 "
     "5/20 5/21 5/24 5/31 6/5 6/14 6/16 6/21 6/26 11/1 11/4 11/5 11/10 11/11 11/12 11/15 11/22 12/2 12/8 12/9 12/13 12/22"),
    ("home", BY_SLUG["san-jose-ca"], 3, "2/10 2/11 2/15 2/22 2/24 2/26 2/27 3/3 3/8 3/10 3/13 3/22 3/26 3/31"),
    ("vehicle", BY_SLUG["boston-ma"], 3, "1/1 1/4 1/10 1/15 1/18 1/21 1/22 1/27 1/28 1/29 1/31 2/8 2/10 2/11 2/15 2/18 2/24 2/25 3/5 3/10 "
     "3/15 3/17 3/18 3/22 3/24 3/26"),
]


def why(sk: dict, key: str, day: dict) -> str:
    """What our rules object to on a day, in words."""
    c = cer.CEREMONIES[key]
    sr, nx = day["_jd"]["sr"], day["_jd"]["sr_next"]
    out = []
    if day["weekday"] not in c["vara"]:
        out.append("weekday")
    if len(sk["sign"].between(sr, nx)) > 1:
        out.append("Sankranti day")
    elif "sign" in c and sk["sign"].at(sr) not in c["sign"]:
        out.append("solar month")
    if any(v for *_, v in sk["combust"].between(sr, nx)):
        out.append("Venus or Jupiter combust")
    good = [(max(a, x), min(b, y)) for a, b, n in sk["nak"].between(sr, nx) if n in c["nak"]
            for x, y, t in sk["tithi"].between(sr, nx) if t in c["tithi"] and max(a, x) < min(b, y)]
    if not good:
        out.append("star and tithi never both good")
    for name, spans in (("Bhadra", sk["bhadra"]), ("yoga", [(a, b) for a, b, y in sk["yoga"].spans if y in cer.BAD_YOGAS]),
                        ("Varjyam", sk["varjyam"])):
        if any(x < b and y > a for a, b in good for x, y in spans):
            out.append(name)
    hours = sum(b - a for a, b in good) * 24
    return ", ".join(out) + f" ({hours:.1f} h of good star and tithi)"


def main() -> None:
    sk = cer.sky(date(2026, 12, 25), date(2028, 1, 5))
    for key, city, last, text in LISTS:
        days = [compute_day(city, date(2027, 1, 1) + timedelta(n)) for n in range(365)]
        by = {(date.fromisoformat(d["date"]).month, date.fromisoformat(d["date"]).day): d for d in days}
        pub = {tuple(map(int, x.split("/"))) for x in text.split()}
        got = {(date.fromisoformat(r["date"]).month, date.fromisoformat(r["date"]).day): r for r in cer.dates(city, days, sk)[key]}
        got = {k: r for k, r in got.items() if k[0] <= last}
        print(f"\n{key}, {city.name}: published {len(pub)}, ours {len(got)}, on both {len(pub & set(got))}")
        for m, d in sorted(pub - set(got)):
            print(f"  not ours {m}/{d}: {why(sk, key, by[m, d])}")
        for k in sorted(set(got) - pub):
            print(f"  only ours {k[0]}/{k[1]}: " + "; ".join(f"{w['text']} {NAK_EN[w['nak']]} tithi {w['tithi'] + 1}" for w in got[k]["wins"]))


if __name__ == "__main__":
    main()
