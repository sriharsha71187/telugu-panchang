"""Muhurat dates for family ceremonies: which days, and which hours of them, pass the panchang rules.

For each ceremony a time is kept when all of these hold at once:
- the nakshatra and tithi are on the ceremony's list, and so are the weekday (sunrise to sunrise) and the month;
- it is outside Bhadra (Vishti karana), the Vyatipata, Vaidhriti and Parigha yogas, and the day the Sun changes sign;
- it is outside Rahu Kalam, Yamagandam, Durmuhurtham and Varjyam at the city;
- where the ceremony asks for it, neither Venus nor Jupiter is combust (Moudhyam), and the lunar month is not Adhika.

Sources: Dharmasindhu (kamakoti.org translation, chapters 17, 18 and 21) for weddings, naming, first rice, first haircut,
Aksharabhyasam and upanayanam. Griha pravesh and vehicles are not in those chapters; they follow the day model of the
published yearly lists. Wedding tithis and solar months follow those lists too. What this does not do: choose a lagnam or
read anyone's birth chart. The page can drop days that clash with a birth star (Tara Bala, static/muhurat.js).

The positions of the Sun and Moon are the same for every city, so sky() works them out once; only sunrise is local.
"""
from __future__ import annotations

from bisect import bisect_right
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import swisseph as swe

from .daily import GHATIS, VARJYAM, durmuhurtam
from .panchang import (EPH, RAHU_SEG, SID, YAMA_SEG, City, dt_from_jd, find_end, fmt, jd_from_dt, karana_name, karana_value,
                       lunar_month_at, nakshatra_value, sun_lon, tithi_value, yoga_value)

# nakshatra indexes, Ashwini = 0
(ASHWINI, _, _, ROHINI, MRIGASHIRA, ARDRA, PUNARVASU, PUSHYA, _, MAGHA, _, U_PHALGUNI, HASTA, CHITRA, SWATI, _, ANURADHA,
 JYESHTHA, MULA, _, U_ASHADHA, SHRAVANA, DHANISHTA, SHATABHISHA, _, U_BHADRA, REVATI) = range(27)
SOFT = {ASHWINI, ROHINI, MRIGASHIRA, PUNARVASU, PUSHYA, U_PHALGUNI, HASTA, SWATI, ANURADHA, U_ASHADHA, SHRAVANA,
        DHANISHTA, SHATABHISHA, U_BHADRA, REVATI}
SUN, MON, TUE, WED, THU, FRI, SAT = range(7)
# amanta months, Chaitra = 0
CHAITRA, VAISHAKHA, JYAISHTHA, ASHADHA, SHRAVANA_M, BHADRAPADA, ASHWAYUJA, KARTIKA, MARGASHIRA, PUSHYA_M, MAGHA_M, PHALGUNA = range(12)


def tithis(shukla: tuple, krishna: tuple = ()) -> set[int]:
    """Tithi indexes 0..29 from the traditional numbers 1..15 of each fortnight."""
    return {n - 1 for n in shukla} | {n + 14 for n in krishna}


# "hours": day = sunrise to sunset, morning = sunrise to midday, long = also evening until 11 PM and from 4 AM to the next sunrise
CEREMONIES = {
    "wedding": dict(
        nak={ROHINI, MRIGASHIRA, MAGHA, U_PHALGUNI, HASTA, SWATI, ANURADHA, MULA, U_ASHADHA, U_BHADRA, REVATI},
        tithi=tithis((2, 3, 5, 7, 10, 11, 13), (1, 2, 3, 5, 7, 10)), vara={SUN, MON, WED, THU, FRI, SAT},
        sign={0, 1, 2, 6, 7, 9, 10}, chaturmas=True, combust=True, hours="long"),
    "home": dict(
        nak={ROHINI, MRIGASHIRA, U_PHALGUNI, CHITRA, ANURADHA, U_ASHADHA, U_BHADRA, REVATI},
        tithi=tithis((2, 3, 5, 7, 10, 11, 13), (1, 2, 3, 5, 7, 10, 11)), vara={MON, WED, THU, FRI, SAT},
        month={VAISHAKHA, JYAISHTHA, KARTIKA, MARGASHIRA, MAGHA_M, PHALGUNA}, combust=True, hours="long"),
    "naming": dict(
        nak=SOFT, tithi=tithis((1, 2, 3, 5, 7, 10, 11, 13), (1, 2, 3, 5, 7, 10, 11)), vara={MON, WED, THU, FRI}, hours="day"),
    "rice": dict(
        nak=SOFT | {CHITRA}, tithi=tithis((2, 3, 5, 7, 10, 13)), vara={MON, WED, THU, FRI},
        yoga={5, 8, 9, 14}, hours="day"),  # also Atiganda, Shula, Ganda, Vajra
    "haircut": dict(
        nak={ASHWINI, MRIGASHIRA, PUNARVASU, PUSHYA, HASTA, CHITRA, SWATI, JYESHTHA, SHRAVANA, DHANISHTA, SHATABHISHA, REVATI},
        tithi=tithis((2, 3, 5, 7, 10, 11), (2, 3, 5, 7, 10, 11)), vara={MON, WED, THU, FRI}, dark_vara={MON, THU, FRI},
        month={MAGHA_M, PHALGUNA, VAISHAKHA, JYAISHTHA}, combust=True, simha_guru=True, hours="morning"),
    "letters": dict(
        nak={ASHWINI, MRIGASHIRA, ARDRA, PUNARVASU, PUSHYA, HASTA, CHITRA, SWATI, ANURADHA, SHRAVANA, DHANISHTA, SHATABHISHA, REVATI},
        tithi=tithis((2, 3, 5, 10, 11, 13), (2, 3, 5, 10, 11)), vara={SUN, MON, WED, THU, FRI},
        sign={9, 11, 0, 1, 2}, combust=True, hours="day"),
    "upanayanam": dict(
        nak={ROHINI, MRIGASHIRA, PUNARVASU, PUSHYA, U_PHALGUNI, HASTA, CHITRA, ANURADHA, U_ASHADHA, U_BHADRA, REVATI},
        tithi=tithis((2, 3, 5, 6, 10, 11, 12), (2, 3, 5)), vara={SUN, WED, THU, FRI},
        sign={9, 10, 11, 0, 1, 2}, month={MAGHA_M, PHALGUNA, CHAITRA, VAISHAKHA, JYAISHTHA}, combust=True, hours="morning"),
    "vehicle": dict(
        nak={ASHWINI, ROHINI, MRIGASHIRA, PUNARVASU, PUSHYA, HASTA, CHITRA, SWATI, ANURADHA, SHRAVANA, DHANISHTA, SHATABHISHA, REVATI},
        tithi=tithis((3, 5, 6, 8, 10, 11, 13, 15), (1, 3, 5, 6, 8, 10, 11, 13)), vara={SUN, MON, WED, THU, FRI},
        pitru=True, hours="day"),
}
# the ceremony's name in each language
NAMES = {
    "wedding": dict(en="Wedding", te="పెళ్లి", kn="ಮದುವೆ", ta="திருமணம்", ml="വിവാഹം", hi="विवाह", gu="લગ્ન"),
    "home": dict(en="Housewarming", te="గృహప్రవేశం", kn="ಗೃಹಪ್ರವೇಶ", ta="கிரகப்பிரவேசம்", ml="ഗൃഹപ്രവേശം", hi="गृह प्रवेश", gu="ગૃહ પ્રવેશ"),
    "naming": dict(en="Naming ceremony", te="నామకరణం", kn="ನಾಮಕರಣ", ta="பெயர் சூட்டல்", ml="നാമകരണം", hi="नामकरण", gu="નામકરણ"),
    "rice": dict(en="First rice", te="అన్నప్రాసన", kn="ಅನ್ನಪ್ರಾಶನ", ta="அன்னப்பிராசனம்", ml="ചോറൂണ്", hi="अन्नप्राशन", gu="અન્નપ્રાશન"),
    "haircut": dict(en="First haircut", te="పుట్టు వెంట్రుకలు", kn="ಚೂಡಾಕರ್ಮ", ta="முடி இறக்குதல்", ml="ചൂഡാകർമ്മം", hi="मुंडन", gu="મુંડન"),
    "letters": dict(en="First letters", te="అక్షరాభ్యాసం", kn="ಅಕ್ಷರಾಭ್ಯಾಸ", ta="வித்யாரம்பம்", ml="വിദ്യാരംഭം", hi="विद्यारंभ", gu="વિદ્યારંભ"),
    "upanayanam": dict(en="Upanayanam", te="ఉపనయనం", kn="ಉಪನಯನ", ta="உபநயனம்", ml="ഉപനയനം", hi="उपनयन", gu="ઉપનયન"),
    "vehicle": dict(en="New vehicle", te="వాహన పూజ", kn="ವಾಹನ ಪೂಜೆ", ta="வாகன பூஜை", ml="വാഹന പൂജ", hi="वाहन पूजा", gu="વાહન પૂજા"),
}
# Telugu and Kannada families go by the lunar month for weddings, so Pushya and Chaitra drop out as well
LUNAR_WEDDING_MONTHS = {MAGHA_M, PHALGUNA, VAISHAKHA, JYAISHTHA, KARTIKA, MARGASHIRA}
LUNAR_WEDDING_LANGS = ("te", "kn")

BAD_YOGAS = {16, 18, 26}      # Vyatipata, Parigha, Vaidhriti
MIN_WINDOW = 30 / 1440        # shorter gaps are no use to a family
COMBUST = {swe.VENUS: (10, 8), swe.JUPITER: (11, 11)}  # degrees from the Sun: direct, retrograde (Surya Siddhanta)


# ---------------------------------------------------------------- the sky, once for all cities
class Track:
    """Consecutive (start, end, value) spans covering the whole period."""

    def __init__(self, spans: list[tuple[float, float, object]]):
        self.spans = spans
        self.starts = [s[0] for s in spans]

    def at(self, jd: float):
        return self.spans[max(bisect_right(self.starts, jd) - 1, 0)][2]

    def between(self, a: float, b: float) -> list[tuple[float, float, object]]:
        out = []
        for s, e, v in self.spans[max(bisect_right(self.starts, a) - 1, 0):]:
            if s >= b:
                break
            if e > a:
                out.append((max(s, a), min(e, b), v))
        return out


def _track(func, modulus: int, jd0: float, jd1: float) -> Track:
    spans, t = [], jd0
    while t < jd1:
        end = find_end(func, t, modulus)
        spans.append((t, end, int(func((t + end) / 2)) % modulus))
        t = end + 1e-7
    return Track(spans)


def _daily_track(func, jd0: float, jd1: float) -> Track:
    """Spans of a slowly changing value, each change found to about a minute."""
    spans, start, v, t = [], jd0, func(jd0), jd0
    while t < jd1:
        nxt = t + 1
        w = func(nxt)
        if w != v:
            lo, hi = t, nxt
            for _ in range(11):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if func(mid) == v else (lo, mid)
            spans.append((start, hi, v))
            start, v = hi, w
        t = nxt
    return Track(spans + [(start, t, v)])


def _is_combust(jd: float) -> bool:
    sun = sun_lon(jd)
    for planet, (direct, retro) in COMBUST.items():
        pos = swe.calc_ut(jd, planet, EPH | swe.FLG_SPEED)[0]
        if abs((pos[0] - sun + 180) % 360 - 180) < (retro if pos[3] < 0 else direct):
            return True
    return False


def sky(start: date, end: date) -> dict:
    """Everything the rules need that does not depend on the city, for the dates given."""
    jd0 = swe.julday(start.year, start.month, start.day, 0) - 2
    jd1 = swe.julday(end.year, end.month, end.day, 0) + 4
    nak, tithi = _track(nakshatra_value, 27, jd0, jd1), _track(tithi_value, 30, jd0, jd1)
    # (lunar month, is it Adhika) for each tithi
    month = Track([(a, b, lunar_month_at((a + b) / 2)) for a, b, _ in tithi.spans])
    varjyam = []
    for a, b, k in nak.spans[1:]:  # the first span is cut short, so its length is not the nakshatra's
        varjyam += [(a + g * (b - a) / 60, a + (g + GHATIS) * (b - a) / 60) for g in VARJYAM[k]]
    return dict(nak=nak, tithi=tithi, month=month, varjyam=sorted(varjyam),
                yoga=_track(yoga_value, 27, jd0, jd1),
                bhadra=[(a, b) for a, b, k in _track(karana_value, 60, jd0, jd1).spans if karana_name(k) == "Vishti"],
                sign=_daily_track(lambda t: int(sun_lon(t, True) // 30), jd0, jd1),
                combust=_daily_track(_is_combust, jd0, jd1),
                simha=_daily_track(lambda t: int(swe.calc_ut(t, swe.JUPITER, SID)[0][0] // 30) == 4, jd0, jd1))


# ---------------------------------------------------------------- one city
def _minus(spans: list[tuple[float, float]], cuts: list[tuple[float, float]]) -> list[tuple[float, float]]:
    for x, y in cuts:
        out = []
        for a, b in spans:
            if y <= a or x >= b:
                out.append((a, b))
                continue
            if a < x:
                out.append((a, x))
            if y < b:
                out.append((y, b))
        spans = out
    return spans


def _overlapping(spans: list[tuple[float, float]], a: float, b: float) -> list[tuple[float, float]]:
    return [(x, y) for x, y in spans if x < b and y > a]


def _in_chaturmas(month: int, tithi: int) -> bool:
    """From Ashadha Shukla Ekadashi until Kartika Shukla Ekadashi."""
    return (month == ASHADHA and tithi >= 10) or month in (SHRAVANA_M, BHADRAPADA, ASHWAYUJA) or (month == KARTIKA and tithi < 10)


def _hours(kind: str, d: date, tz: ZoneInfo, sr: float, ss: float, sr_next: float) -> list[tuple[float, float]]:
    if kind == "morning":
        return [(sr, (sr + ss) / 2)]
    if kind == "day":
        return [(sr, ss)]
    late = jd_from_dt(datetime(d.year, d.month, d.day, 23, tzinfo=tz))
    n = d + timedelta(1)
    early = jd_from_dt(datetime(n.year, n.month, n.day, 4, tzinfo=tz))
    return [(sr, max(ss, late))] + ([(early, sr_next)] if early < sr_next else [])


def dates(city: City, days: list[dict], sk: dict, lang: str = "en") -> dict[str, list[dict]]:
    """For each ceremony, the days that have at least one good window:
    {"date", "wins": [{"text", "nak", "tithi"}]}. days are compute_day records."""
    tz = ZoneInfo(city.tz)
    out: dict[str, list[dict]] = {k: [] for k in CEREMONIES}
    for day in days:
        d, wd = date.fromisoformat(day["date"]), day["weekday"]
        sr, ss, sr_next = (day["_jd"][k] for k in ("sr", "ss", "sr_next"))
        eighth = (ss - sr) / 8
        if len(sk["sign"].between(sr, sr_next)) > 1:  # Sankranti: the Sun changes sign during this day
            continue
        sign = sk["sign"].at(sr)
        cuts = [(sr + (seg[wd] - 1) * eighth, sr + seg[wd] * eighth) for seg in (RAHU_SEG, YAMA_SEG)]
        cuts += durmuhurtam(sr, ss, sr_next, wd)
        cuts += _overlapping(sk["varjyam"], sr, sr_next) + _overlapping(sk["bhadra"], sr, sr_next)
        yogas = sk["yoga"].between(sr, sr_next)
        cuts += [(a, b) for a, b, y in yogas if y in BAD_YOGAS]
        naks, tits = sk["nak"].between(sr, sr_next), sk["tithi"].between(sr, sr_next)
        for key, c in CEREMONIES.items():
            if wd not in c["vara"] or ("sign" in c and sign not in c["sign"]):
                continue
            if c.get("combust") and any(v for _, _, v in sk["combust"].between(sr, sr_next)):
                continue
            if c.get("simha_guru") and sk["simha"].at(sr):
                continue
            months = LUNAR_WEDDING_MONTHS if key == "wedding" and lang in LUNAR_WEDDING_LANGS else c.get("month")
            hours = _hours(c["hours"], d, tz, sr, ss, sr_next)
            extra = [(a, b) for a, b, y in yogas if y in c.get("yoga", ())]
            wins = []
            for na, nb, n in naks:
                if n not in c["nak"]:
                    continue
                spans = []
                for ta, tb, t in tits:
                    month, adhika = sk["month"].at((ta + tb) / 2)
                    if (t not in c["tithi"] or adhika or (months and month not in months)
                            or (t >= 15 and wd not in c.get("dark_vara", c["vara"]))
                            or (c.get("chaturmas") and _in_chaturmas(month, t))
                            or (c.get("pitru") and month == BHADRAPADA and t >= 15)):
                        continue
                    a, b = max(na, ta), min(nb, tb)
                    if a < b:
                        if spans and a - spans[-1][1] < 1e-5:  # one good tithi follows another
                            spans[-1] = (spans[-1][0], b)
                        else:
                            spans.append((a, b))
                spans = [(max(a, x), min(b, y)) for a, b in spans for x, y in hours if max(a, x) < min(b, y)]
                wins += [(a, b, n) for a, b in _minus(spans, cuts + extra) if b - a >= MIN_WINDOW]
            if wins:
                out[key].append({"date": day["date"], "wins": [
                    {"s": a, "e": b, "text": _text(a, b, tz, d), "nak": n, "tithi": sk["tithi"].at(a)} for a, b, n in sorted(wins)]})
    return out


def _text(a: float, b: float, tz: ZoneInfo, d: date) -> str:
    start, end = (fmt(dt_from_jd(t, tz), d) for t in (a, b))
    if start.split(" ")[2:] == end.split(" ")[2:]:  # both after midnight: name the date once
        start = " ".join(start.split(" ")[:2])
    return f"{start} to {end}"


def by_calendar(rows: list[dict], tz: str, first: str) -> list[dict]:
    """The same windows under the date on the wall calendar, from a given date on: {"date", "groups": [{"nak", "tithi",
    "times"}]}. A window before sunrise belongs to the panchang day before, but a family needs to see it on its own date."""
    z = ZoneInfo(tz)
    days: dict[str, list[dict]] = {}
    for w in (w for r in rows for w in r["wins"]):
        d = dt_from_jd(w["s"], z).date().isoformat()
        prev = days.setdefault(d, [])
        if prev and prev[-1]["nak"] == w["nak"] and w["s"] - prev[-1]["e"] < 1e-5:  # runs on through sunrise
            prev[-1]["e"] = w["e"]
        else:
            prev.append(dict(w))
    out = []
    for d, wins in sorted(days.items()):
        if d < first:
            continue
        groups: list[dict] = []
        for w in wins:
            if not groups or (groups[-1]["nak"], groups[-1]["tithi"]) != (w["nak"], w["tithi"]):
                groups.append({"nak": w["nak"], "tithi": w["tithi"], "times": []})
            groups[-1]["times"].append(_text(w["s"], w["e"], z, date.fromisoformat(d)))
        out.append({"date": d, "month": d[:7], "groups": groups})
    return out


def moudhyam(sk: dict, tz: str, start: date, end: date) -> list[tuple[str, str]]:
    """First and last local dates of each stretch when Venus or Jupiter is combust, for the page's text."""
    z = ZoneInfo(tz)
    out = []
    for a, b, v in sk["combust"].spans:
        first, last = dt_from_jd(a, z).date(), dt_from_jd(b, z).date()
        if v and last >= start and first <= end:
            out.append((first.isoformat(), last.isoformat()))
    return out
