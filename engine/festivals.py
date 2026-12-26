"""Festival and vrat date rules for a city, using the day records from panchang.compute_day."""
from __future__ import annotations

from datetime import date, timedelta
from zoneinfo import ZoneInfo

from .panchang import (dt_from_jd, find_end, lunar_month_at, nakshatra_value, sun_lon, tithi_value,
                       MONTH_EN, fmt)
from .lang import LANGS

LUNAR_FESTIVALS = LANGS["te"]["festivals"]  # (slug, English, Telugu, amanta month, tithi, kala)

EKADASHI_NAMES = {  # (amanta month idx, paksha) -> name
    (0, "S"): "Kamada", (1, "S"): "Mohini", (2, "S"): "Nirjala", (3, "S"): "Devshayani (Tholi)",
    (4, "S"): "Shravana Putrada", (5, "S"): "Parsva", (6, "S"): "Papankusha",
    (7, "S"): "Prabodhini (Uttana)", (8, "S"): "Mokshada", (9, "S"): "Pausha Putrada",
    (10, "S"): "Jaya", (11, "S"): "Amalaki",
    (0, "K"): "Varuthini", (1, "K"): "Apara", (2, "K"): "Yogini", (3, "K"): "Kamika",
    (4, "K"): "Aja", (5, "K"): "Indira", (6, "K"): "Rama", (7, "K"): "Utpanna",
    (8, "K"): "Saphala", (9, "K"): "Shattila", (10, "K"): "Vijaya", (11, "K"): "Papamochani",
}


def kala_point(day: dict, kala: str) -> float:
    sr, ss, srn = day["_jd"]["sr"], day["_jd"]["ss"], day["_jd"]["sr_next"]
    dl, nl = ss - sr, srn - ss
    if kala == "sunrise":
        return sr + 1e-4
    if kala == "madhyahna":  # 3rd of 5 parts of daytime, midpoint
        return sr + dl * 0.5
    if kala == "aparahna":  # 4th of 5 parts, midpoint
        return sr + dl * 0.7
    if kala == "pradosha":  # about 3 muhurtas after sunset, midpoint
        return ss + nl * 0.1
    if kala == "nishita":  # middle of the night
        return ss + nl * 0.5
    raise ValueError(kala)


def tithi_at(jd: float) -> int:
    return int(tithi_value(jd)) % 30


def kala_window(day: dict, kala: str) -> tuple[float, float]:
    sr, ss, srn = day["_jd"]["sr"], day["_jd"]["ss"], day["_jd"]["sr_next"]
    dl, nl = ss - sr, srn - ss
    return {
        "purvahna": (sr, sr + dl / 2),  # sunrise to midday
        "madhyahna": (sr + dl * 2 / 5, sr + dl * 3 / 5),
        "aparahna": (sr + dl * 3 / 5, sr + dl * 4 / 5),
        "pradosha": (ss, ss + nl / 5),
        "nishita": (ss + nl * 7 / 15, ss + nl * 8 / 15),
        "daylight": (sr, ss),
    }[kala]


def coverage(day: dict, kala: str, tithi: int) -> float:
    """Share of the day's kala window during which `tithi` prevails (sunrise: 0 or 1)."""
    if kala in ("sunrise", "sunrise6"):
        return 1.0 if tithi_at(kala_point(day, "sunrise")) == tithi else 0.0
    if kala == "kojagara":  # Sharad Purnima: the night with Purnima both at dusk and at midnight (as Drik Panchang does)
        p, n = coverage(day, "pradosha", tithi), coverage(day, "nishita", tithi)
        return (p > 0) + (n > 0) + n / 100
    a, b = kala_window(day, kala)
    n = 24
    return sum(tithi_at(a + (b - a) * (k + 0.5) / n) == tithi for k in range(n)) / n


def _bhadra_end(day: dict, jd: float | None = None) -> float | None:
    """End of the Vishti karana in the Purnima that runs through this day's evening, or through `jd`
    (tithi value 14.5)."""
    jd = day["_jd"]["ss"] if jd is None else jd
    v = tithi_value(jd)
    if not 13.5 <= v < 15:
        return None
    lo, hi = jd - 2, jd + 2
    for _ in range(50):
        mid = (lo + hi) / 2
        if tithi_value(mid) < 14.5:
            lo = mid
        else:
            hi = mid
    return hi


def find_lunar(days: list[dict], month: int | None, tithi: int, kala: str) -> list[int]:
    """Indexes of days observing (month, tithi, kala): the day whose kala the tithi covers most;
    ties go to the first day. If the tithi misses the kala on both days, the day it begins.
    month None: every month. sunrise6: the tithi at sunrise, unless it lasts less than 6 nazhikas
    (2 h 24 min) after sunrise, then the day before (Tamil custom, as Drik Panchang does)."""
    hits = []
    i = 0
    while i < len(days) - 1:
        c1 = coverage(days[i], kala, tithi)
        start_here = tithi_at(days[i]["_jd"]["sr"] + 1e-4) != tithi and \
            tithi_at(days[i]["_jd"]["sr_next"] - 1e-4) in (tithi, (tithi + 1) % 30)
        if c1 > 0 or start_here:
            c2 = coverage(days[i + 1], kala, tithi)
            pick = i + 1 if c2 > c1 else i
            if kala == "sunrise6" and pick == i + 1:
                sr2 = days[i + 1]["_jd"]["sr"] + 1e-4
                if find_end(tithi_value, sr2, 30) - sr2 < 0.1:
                    pick = i
            if kala == "nishita" and c1 == c2 == 1.0:
                pick = i + 1  # midnight in the tithi on both nights: the later one (Dharmasindhu)
            if kala == "purvahna" and c1 > 0:
                pick = i  # the tithi touches the morning on both days: the first (as Drik Panchang does)
            if tithi == 8 and month == 0 and kala == "madhyahna" and 0 < c1 < 1 and c2 > 0:
                pick = i + 1  # Rama Navami: partly at midday on both days, the second (as Drik Panchang does)
            if kala == "daylight" and c1 > 0:
                pick = i  # Govardhan Puja: Pratipada begins before sunset on the first day (as Drik Panchang does)
            if kala == "nishita" and month == 6 and c1 < 0.5 and c2 == 0:
                pick = i + 1  # Kali Chaudas: Chaturdashi begins after the first midnight, the day it holds at sunrise
            if kala == "aparahna" and c1 > 0 and c2 > 0:
                pick = i  # Vijayadashami: Dashami in the afternoon on both days, the first (as Drik Panchang does)
            if kala == "aparahna" and tithi == 14 and i + 1 < len(days):
                # Raksha Bandhan is not done in Bhadra (the first half of Purnima). If Bhadra still covers the
                # afternoon of the first day and Purnima holds at least 6 muhurtas (4 h 48 min) after the next
                # sunrise, the next day (as Drik Panchang does)
                a_start, a_end = kala_window(days[i], "aparahna")
                bhadra_end = _bhadra_end(days[i], a_start)
                sr2 = days[i + 1]["_jd"]["sr"] + 1e-4
                if bhadra_end is not None and bhadra_end > a_end and tithi_at(sr2) == 14 \
                        and find_end(tithi_value, sr2, 30) - sr2 >= 0.2:
                    pick = i + 1
            if kala == "pradosha" and tithi == 14 and pick == i and i + 1 < len(days):
                # Holika Dahan is not done in Bhadra (Vishti karana, the first half of Purnima). If Bhadra covers
                # the evening and lasts past the next sunrise, so that even its tail (Bhadra Punchha) is not in
                # that night, the fire moves to the next evening (as Drik Panchang does).
                bhadra_end = _bhadra_end(days[i])
                if bhadra_end is not None and bhadra_end > days[i]["_jd"]["sr_next"]:
                    pick = i + 1
            # an Amavasya belongs to the month it ends, so read the month at sunrise, before the new moon
            m, adhika = lunar_month_at(days[pick]["_jd"]["sr"] + (1e-3 if tithi == 29 else 0.5))
            hit = month is None or (m == month and not adhika)
            if hit:
                hits.append(pick)
            i += 25 if hit else 2
            continue
        i += 1
    return hits


def ekadashis(days: list[dict]) -> list[dict]:
    """Smarta Ekadashi dates.

    - Ekadashi at sunrise on two days (vriddhi): the second day (Unmilini Mahadwadashi).
    - Ekadashi at sunrise on one day D, but Trayodashi begins before the next sunrise
      (Trisparsha) and Ekadashi had already begun during day D-1: observe D-1.
    - Ekadashi touches no sunrise (kshaya): the day it begins.
    - Otherwise: the day with Ekadashi at sunrise.
    """
    out = []
    i = 0
    while i < len(days):
        sr = kala_point(days[i], "sunrise")
        t = tithi_at(sr)
        observe, rule = None, "sunrise"
        if t in (10, 25):
            nxt = tithi_at(kala_point(days[i + 1], "sunrise")) if i + 1 < len(days) else None
            if nxt == t:
                observe, rule = i + 1, "unmilini"
            elif nxt is not None and nxt == (t + 2) % 30 and i > 0 \
                    and tithi_at(days[i - 1]["_jd"]["sr_next"] - 1e-3) == t:
                observe, rule = i - 1, "trisparsha"
            else:
                observe = i
        elif t in (9, 24) and i + 1 < len(days):
            t2 = tithi_at(kala_point(days[i + 1], "sunrise"))
            if t2 in (11, 26):  # Ekadashi never touched a sunrise (kshaya)
                observe, rule = i, "kshaya"
            elif t2 in (10, 25):
                i += 1
                continue
        if observe is not None:
            jd = kala_point(days[observe], "sunrise")
            m, adhika = lunar_month_at(jd)
            ek_tithi = 10 if t in (9, 10) else 25
            paksha = "S" if ek_tithi == 10 else "K"
            name = EKADASHI_NAMES[(m, paksha)] if not adhika else "Adhika masa"
            out.append({"i": observe, "name": f"{name} Ekadashi", "month": MONTH_EN[m],
                        "paksha": "Shukla" if paksha == "S" else "Krishna", "adhika": adhika, "rule": rule})
            i = observe + 3
            continue
        i += 1
    return out


def parana(days: list[dict], i: int, tz: str) -> dict | None:
    """When to break an Ekadashi fast kept on days[i]: on the next day, in Dwadashi.

    - Not in Hari Vasara, the first quarter of Dwadashi.
    - The preferred time is the first of the five parts of the daytime. If Hari Vasara outlasts it, the fourth part,
      after midday is over; "early" is then the end of Hari Vasara, for those who cannot wait.
    - Before Dwadashi ends, unless it is over by sunrise.
    A morning cut short by Hari Vasara also gets "later", when the afternoon time begins; one with under 3 minutes left
    counts as gone. "soon" marks a Dwadashi that ends within half an hour of sunrise.
    Checked against published windows in tools/check_parana.py.
    """
    if i + 1 >= len(days):
        return None
    nxt = days[i + 1]
    sr, ss = nxt["_jd"]["sr"], nxt["_jd"]["ss"]
    part = (ss - sr) / 5
    start = kala_point(days[i], "sunrise")
    while tithi_at(start) not in (11, 26):
        start = find_end(tithi_value, start, 30) + 1e-5
    end = find_end(tithi_value, start, 30)
    hari = start + (end - start) / 4
    early, later, soon = None, None, False
    if hari <= sr + part - 3 / 1440:
        a, b = max(sr, hari), sr + part
        if hari > sr and b - a < 1 / 24:
            later = sr + 3 * part
    else:
        a, b = max(sr + 3 * part, hari), min(max(sr + 4 * part, hari + part), ss)
        early = hari if hari < a else None
    if a < end < b:
        b, soon = end, end - a < 1 / 48
    day, zone = date.fromisoformat(nxt["date"]), ZoneInfo(tz)
    clock = lambda jd: fmt(dt_from_jd(jd, zone), day)
    return {"date": nxt["date"], "from": clock(a), "to": clock(b), "early": clock(early) if early else None,
            "later": clock(later) if later else None, "soon": soon}


def simple_tithi_days(days: list[dict], targets: tuple[int, ...], kala: str = "sunrise") -> list[int]:
    out, i = [], 0
    while i < len(days):
        if tithi_at(kala_point(days[i], kala)) in targets:
            out.append(i)
            i += 10
            continue
        i += 1
    return out


def tithi_days(days: list[dict], tithi: int) -> list[int]:
    """Days with `tithi` at sunrise, or, when it touches no sunrise, the day it begins."""
    out, i = [], 0
    while i < len(days):
        d = days[i]
        if tithi_at(d["_jd"]["sr"] + 1e-4) == tithi or tithi_at(d["_jd"]["sr_next"] - 1e-4) == (tithi + 1) % 30:
            out.append(i)
            i += 20
            continue
        i += 1
    return out


def solar_months(days: list[dict], cut: float) -> list[tuple[int, int]]:
    """(sidereal sign 0=Mesha, day of the solar month) for each day. A solar month begins on the day the
    Sun enters the sign before the cut-off, a fraction of daytime after sunrise (Tamil 1.0 = sunset,
    Kerala 0.6 = end of madhyahna); otherwise on the next day."""
    def sign_at(d, back=0):
        sr, ss = d["_jd"]["sr"], d["_jd"]["ss"]
        return int(sun_lon(sr + (ss - sr) * cut - back, True) // 30) % 12
    out = []
    for i, d in enumerate(days):
        s = sign_at(d)
        if out and out[-1][0] == s:
            out.append((s, out[-1][1] + 1))
        elif out:
            out.append((s, 1))
        else:  # first day: count back to the start of the month
            n = 1
            while n < 33 and sign_at(d, n) == s:
                n += 1
            out.append((s, n))
    return out


def nak_at(jd: float) -> int:
    return int(nakshatra_value(jd)) % 27


def _in_daylight(d: dict, at, value: int) -> bool:
    """Whether a tithi or nakshatra (`at` gives the index at a moment) holds at any time from sunrise to sunset."""
    sr, ss = d["_jd"]["sr"] + 1e-4, d["_jd"]["ss"]
    return any(at(sr + (ss - sr) * k / 24) == value for k in range(25))


def _daylight_hours(d: dict, nak: int) -> float:
    sr, ss = d["_jd"]["sr"], d["_jd"]["ss"]
    return sum(nak_at(sr + (ss - sr) * (k + 0.5) / 48) == nak for k in range(48)) / 48 * (ss - sr) * 24


def star_days(days: list[dict], sm: list[tuple[int, int]], sign: int, nak: int, rule: str = "sunrise",
              paksha: str | None = None) -> list[int]:
    """Days in solar month `sign` whose nakshatra is `nak`.

    sunrise: the day the star prevails at sunrise (the day it begins, if it touches no sunrise).
    kerala: the day with more of the star in daylight.
    sunset: the day the star prevails at sunset.
    purnima: see below.
    """
    out, i = [], 0
    while i < len(days):
        d = days[i]
        if rule == "purnima":
            # Tamil full-moon star festivals (as Drik Panchang does): of the days with the star in daylight,
            # the one that also has Purnima in daylight; if both do, the one with the star at sunrise
            if not _in_daylight(d, nak_at, nak):
                i += 1
                continue
            cand = [k for k in (i, i + 1) if k < len(days) and _in_daylight(days[k], nak_at, nak)]
            full = [k for k in cand if _in_daylight(days[k], tithi_at, 14)]
            if len(full) == 1:
                pick = full[0]
            else:
                pick = next((k for k in (full or cand) if nak_at(days[k]["_jd"]["sr"] + 1e-4) == nak), (full or cand)[0])
            if sm[pick][0] == sign:
                out.append(pick)
            i += 20
            continue
        if rule == "kerala":
            # Kerala star festivals (as Drik Panchang does): of the days with the star in daylight, the one where
            # it holds for more of the daytime
            h = _daylight_hours(d, nak)
            if h == 0:
                i += 1
                continue
            pick = i + 1 if i + 1 < len(days) and _daylight_hours(days[i + 1], nak) > h else i
            if sm[pick][0] == sign and (not paksha or (tithi_at(days[pick]["_jd"]["sr"] + 1e-4) < 15) == (paksha == "S")):
                out.append(pick)
            i += 20
            continue
        if rule == "sunset":  # the day whose sunset is in the star
            if nak_at(d["_jd"]["ss"]) != nak:
                i += 1
                continue
            if sm[i][0] == sign:
                out.append(i)
            i += 20
            continue
        sr = d["_jd"]["sr"] + 1e-4
        here = nak_at(sr) == nak
        starts = not here and nak_at(d["_jd"]["sr_next"] - 1e-4) in (nak, (nak + 1) % 27)
        if not (here or starts):
            i += 1
            continue
        pick = i
        if starts and i + 1 < len(days) and nak_at(days[i + 1]["_jd"]["sr"] + 1e-4) == nak:
            pick = i + 1  # it will be at the next sunrise: decide there
            i += 1
            d, sr = days[i], days[i]["_jd"]["sr"] + 1e-4
        ok = sm[pick][0] == sign
        if paksha:
            t = tithi_at(days[pick]["_jd"]["sr"] + 1e-4)
            ok = ok and ((t < 15) == (paksha == "S"))
        if ok:
            out.append(pick)
        i = pick + 20
    return out


def makara_sankranti(days: list[dict], tz: str) -> list[dict]:
    """Day the Sun enters sidereal Capricorn (270 deg); next day if it happens after sunset."""
    out = []
    for i, d in enumerate(days):
        sr, srn, ss = d["_jd"]["sr"], d["_jd"]["sr_next"], d["_jd"]["ss"]
        a, b = sun_lon(sr, True), sun_lon(srn, True)
        if a < 270 <= b:
            def f(jd):
                return (sun_lon(jd, True) - 240) / 30  # crosses 1.0 at 270
            t = find_end(f, sr, 12, step=0.25)
            idx = i if t < ss else i + 1
            fest = date.fromisoformat(d["date"]) + timedelta(idx - i)  # the time carries its date when that is not the festival's day
            out.append({"i": idx, "time": fmt(dt_from_jd(t, ZoneInfo(tz)), fest)})
    return out


def varalakshmi(days: list[dict]) -> list[int]:
    """Friday on or before Shravana Purnima, within Shravana Shukla paksha."""
    out = []
    for i in find_lunar(days, 4, 14, "sunrise"):
        j = i
        while j >= 0 and days[j]["weekday"] != 5:
            j -= 1
        if j >= 0 and i - j <= 7:
            out.append(j)
    return out


def all_events(days: list[dict], tz: str, L: dict | None = None) -> list[dict]:
    """Festivals, Ekadashis and monthly vrats for language L (Telugu by default); names in "te" are native."""
    L = L or LANGS["te"]
    lab = L["labels"]
    ev = []
    for slug, en, te, month, tithi, kala in L["festivals"]:
        for i in find_lunar(days, month, tithi, kala):
            ev.append({"slug": slug, "en": en, "te": te, "i": i, "kind": "festival"})
            if slug == "holika-dahan" and i + 1 < len(days):
                ev.append({"slug": "holi", "en": L["holi"][0], "te": L["holi"][1], "i": i + 1, "kind": "festival"})
            if slug in L["day_before"]:
                s2, en2, te2 = L["day_before"][slug]
                ev.append({"slug": s2, "en": en2, "te": te2, "i": i - 1, "kind": "festival"})
    if L.get("varalakshmi"):
        vs, ven, vte = L["varalakshmi"]
        for i in varalakshmi(days):
            ev.append({"slug": vs, "en": ven, "te": vte, "i": i, "kind": "festival"})
    eks = ekadashis(days)
    if L.get("solar"):
        sm = solar_months(days, L["solar_cut"])
        for f in L["solar"]:
            kind = f["type"]
            if kind == "day":
                smf = solar_months(days, f["cut"]) if "cut" in f else sm
                idx = [i for i, x in enumerate(smf) if x == (f["sign"], f["n"])]
            elif kind == "star":
                idx = star_days(days, sm, f["sign"], f["nak"], f.get("rule", "sunrise"), f.get("paksha"))
            elif kind == "tithi":
                cand = find_lunar(days, None, f["tithi"], f["kala"]) if f.get("kala") else tithi_days(days, f["tithi"])
                idx = [i for i in cand if sm[i][0] == f["sign"]]
            elif kind == "ekadashi":
                idx = [e["i"] for e in eks if e["paksha"] == f["paksha"] and sm[e["i"]][0] == f["sign"]]
            else:
                raise ValueError(kind)
            for i in idx:
                ev.append({"slug": f["slug"], "en": f["en"], "te": f["te"], "i": i, "kind": "festival"})
                if f["slug"] in L["day_before"]:
                    s2, en2, te2 = L["day_before"][f["slug"]]
                    ev.append({"slug": s2, "en": en2, "te": te2, "i": i - 1, "kind": "festival"})
    for s in makara_sankranti(days, tz):
        for slug, en, te, off in L["sankranti"]:
            e = {"slug": slug, "en": en, "te": te, "i": s["i"] + off, "kind": "festival"}
            if off == 0:
                e["note"] = f"Sun enters Makara at {s['time']}"
            ev.append(e)
    for e in eks:
        mon = e["month"]
        if L.get("purnimanta") and e["paksha"] == "Krishna":
            mon = MONTH_EN[(MONTH_EN.index(mon) + 1) % 12]
        ev.append({"slug": "ekadashi", "en": e["name"], "te": lab["ekadashi"], "i": e["i"], "kind": "ekadashi",
                   "note": f"{mon} {e['paksha']}" + (" (Adhika)" if e["adhika"] else ""), "rule": e["rule"],
                   "parana": parana(days, e["i"], tz)})
    for i in simple_tithi_days(days, (14,)):
        ev.append({"slug": "purnima", "en": "Purnima", "te": L["purnima"], "i": i, "kind": "vrat"})
    for i in simple_tithi_days(days, (29,)):
        ev.append({"slug": "amavasya", "en": "Amavasya", "te": L["amavasya"], "i": i, "kind": "vrat"})
    for i in simple_tithi_days(days, (12, 27), "pradosha"):
        ev.append({"slug": "pradosham", "en": "Pradosham", "te": lab["pradosham"], "i": i, "kind": "vrat"})
    ev = [e for e in ev if 0 <= e["i"] < len(days)]
    for e in ev:
        e["date"] = days[e["i"]]["date"]
    ev.sort(key=lambda e: (e["date"], e["kind"] != "festival"))
    return ev
