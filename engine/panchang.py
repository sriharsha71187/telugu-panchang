"""Panchang calculations using the Swiss Ephemeris (AGPL-3.0).

Conventions (published on the site's About page):
- Sidereal zodiac with Lahiri (Chitrapaksha) ayanamsa.
- Amanta lunar months (Telugu convention): a month runs from one new moon to the next.
- Sunrise and sunset: upper limb of the Sun touching the horizon, with standard refraction.
- Drik (calculated) panchang, not Vakya.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from functools import lru_cache
from zoneinfo import ZoneInfo

import swisseph as swe

swe.set_sid_mode(swe.SIDM_LAHIRI)
EPH = swe.FLG_MOSEPH  # built-in Moshier ephemeris: no data files needed
SID = EPH | swe.FLG_SIDEREAL

NAK_SPAN = 360.0 / 27.0


# ---------------------------------------------------------------- time helpers
def jd_from_dt(dt: datetime) -> float:
    u = dt.astimezone(timezone.utc)
    h = u.hour + u.minute / 60 + u.second / 3600 + u.microsecond / 3.6e9
    return swe.julday(u.year, u.month, u.day, h)


def dt_from_jd(jd: float, tz: ZoneInfo) -> datetime:
    y, m, d, h = swe.revjul(jd)
    hh = int(h)
    mm_f = (h - hh) * 60
    mm = int(mm_f)
    ss = (mm_f - mm) * 60
    base = datetime(y, m, d, tzinfo=timezone.utc)
    return (base + timedelta(hours=hh, minutes=mm, seconds=ss)).astimezone(tz)


# ---------------------------------------------------------------- positions
def sun_lon(jd: float, sidereal: bool = False) -> float:
    return swe.calc_ut(jd, swe.SUN, SID if sidereal else EPH)[0][0]


def moon_lon(jd: float, sidereal: bool = False) -> float:
    return swe.calc_ut(jd, swe.MOON, SID if sidereal else EPH)[0][0]


def elongation(jd: float) -> float:
    return (moon_lon(jd) - sun_lon(jd)) % 360.0


# the festival rules of every language ask for the same moments of a city, so recent answers are kept
@lru_cache(maxsize=2**18)
def tithi_value(jd: float) -> float:  # 0..30
    return elongation(jd) / 12.0


@lru_cache(maxsize=2**17)
def nakshatra_value(jd: float) -> float:  # 0..27
    return moon_lon(jd, True) / NAK_SPAN


def yoga_value(jd: float) -> float:  # 0..27
    return ((sun_lon(jd, True) + moon_lon(jd, True)) % 360.0) / NAK_SPAN


def karana_value(jd: float) -> float:  # 0..60
    return elongation(jd) / 6.0


def find_end(func, jd: float, modulus: float, step: float = 0.05) -> float:
    """Next JD after jd when floor(func) changes. func increases and wraps at modulus."""
    start = math.floor(func(jd))
    target = start + 1

    def progress(t):
        v = func(t)
        if v < start - modulus / 2:  # wrapped past modulus
            v += modulus
        return v

    lo, hi = jd, jd + step
    while progress(hi) < target:
        lo, hi = hi, hi + step
    for _ in range(40):
        mid = (lo + hi) / 2
        if mid in (lo, hi):  # no number lies between them: more halving changes nothing
            break
        if progress(mid) < target:
            lo = mid
        else:
            hi = mid
    return hi


def sun_event(jd_start: float, lat: float, lon: float, rise: bool) -> float:
    flag = swe.CALC_RISE if rise else swe.CALC_SET
    res, tret = swe.rise_trans(jd_start, swe.SUN, flag, (lon, lat, 0.0), 1013.25, 15.0, EPH)
    return tret[0]


def new_moon_before(jd: float) -> float:
    """JD of the last new moon (elongation 0) at or before jd."""
    e = elongation(jd)
    t = jd - e / 12.19  # rough
    for _ in range(50):
        e = elongation(t)
        if e > 180:
            e -= 360
        t -= e / 12.19
        if abs(e) < 1e-7:
            break
    if t > jd + 1e-6:
        return new_moon_before(t - 15)
    return t


# ---------------------------------------------------------------- names
TITHI_EN = ["Pratipada", "Dwitiya", "Tritiya", "Chaturthi", "Panchami", "Shashthi", "Saptami",
            "Ashtami", "Navami", "Dashami", "Ekadashi", "Dwadashi", "Trayodashi", "Chaturdashi"]
TITHI_TE = ["పాడ్యమి", "విదియ", "తదియ", "చవితి", "పంచమి", "షష్ఠి", "సప్తమి",
            "అష్టమి", "నవమి", "దశమి", "ఏకాదశి", "ద్వాదశి", "త్రయోదశి", "చతుర్దశి"]

NAK_EN = ["Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra", "Punarvasu", "Pushya",
          "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni", "Hasta", "Chitra", "Swati",
          "Vishakha", "Anuradha", "Jyeshtha", "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana",
          "Dhanishta", "Shatabhisha", "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"]
NAK_TE = ["అశ్విని", "భరణి", "కృత్తిక", "రోహిణి", "మృగశిర", "ఆర్ద్ర", "పునర్వసు", "పుష్యమి",
          "ఆశ్లేష", "మఖ", "పుబ్బ", "ఉత్తర", "హస్త", "చిత్త", "స్వాతి", "విశాఖ", "అనూరాధ",
          "జ్యేష్ఠ", "మూల", "పూర్వాషాఢ", "ఉత్తరాషాఢ", "శ్రవణం", "ధనిష్ఠ", "శతభిషం",
          "పూర్వాభాద్ర", "ఉత్తరాభాద్ర", "రేవతి"]

YOGA_EN = ["Vishkambha", "Priti", "Ayushman", "Saubhagya", "Shobhana", "Atiganda", "Sukarma",
           "Dhriti", "Shula", "Ganda", "Vriddhi", "Dhruva", "Vyaghata", "Harshana", "Vajra",
           "Siddhi", "Vyatipata", "Variyana", "Parigha", "Shiva", "Siddha", "Sadhya", "Shubha",
           "Shukla", "Brahma", "Indra", "Vaidhriti"]

KARANA_MOVABLE = ["Bava", "Balava", "Kaulava", "Taitila", "Garaja", "Vanija", "Vishti"]


def karana_name(idx: int) -> str:  # idx 0..59
    if idx == 0:
        return "Kimstughna"
    if idx >= 57:
        return ["Shakuni", "Chatushpada", "Naga"][idx - 57]
    return KARANA_MOVABLE[(idx - 1) % 7]


MONTH_EN = ["Chaitra", "Vaishakha", "Jyeshtha", "Ashadha", "Shravana", "Bhadrapada",
            "Ashwayuja", "Kartika", "Margashira", "Pushya", "Magha", "Phalguna"]
MONTH_TE = ["చైత్రం", "వైశాఖం", "జ్యేష్ఠం", "ఆషాఢం", "శ్రావణం", "భాద్రపదం",
            "ఆశ్వయుజం", "కార్తీకం", "మార్గశిరం", "పుష్యం", "మాఘం", "ఫాల్గుణం"]

VARA_EN = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
VARA_TE = ["ఆదివారం", "సోమవారం", "మంగళవారం", "బుధవారం", "గురువారం", "శుక్రవారం", "శనివారం"]

SAMVATSARA = ["Prabhava", "Vibhava", "Shukla", "Pramoduta", "Prajotpatti", "Angirasa", "Shrimukha",
              "Bhava", "Yuva", "Dhatu", "Ishvara", "Bahudhanya", "Pramathi", "Vikrama", "Vrisha",
              "Chitrabhanu", "Svabhanu", "Tarana", "Parthiva", "Vyaya", "Sarvajit", "Sarvadhari",
              "Virodhi", "Vikriti", "Khara", "Nandana", "Vijaya", "Jaya", "Manmatha", "Durmukhi",
              "Hevilambi", "Vilambi", "Vikari", "Sharvari", "Plava", "Shubhakrit", "Shobhakrit",
              "Krodhi", "Vishvavasu", "Parabhava", "Plavanga", "Kilaka", "Saumya", "Sadharana",
              "Virodhikrit", "Paridhavi", "Pramadicha", "Ananda", "Rakshasa", "Nala", "Pingala",
              "Kalayukti", "Siddharthi", "Raudri", "Durmati", "Dundubhi", "Rudhirodgari",
              "Raktakshi", "Krodhana", "Akshaya"]

RAHU_SEG = [8, 2, 7, 5, 6, 4, 3]       # 1-based eighth of daytime, Sunday first
YAMA_SEG = [5, 4, 3, 2, 1, 7, 6]
GULIKA_SEG = [7, 6, 5, 4, 3, 2, 1]


def tithi_label(idx: int) -> dict:  # idx 0..29
    if idx == 14:
        return {"en": "Purnima", "te": "పౌర్ణమి", "paksha": "Shukla"}
    if idx == 29:
        return {"en": "Amavasya", "te": "అమావాస్య", "paksha": "Krishna"}
    paksha = "Shukla" if idx < 15 else "Krishna"
    return {"en": TITHI_EN[idx % 15], "te": TITHI_TE[idx % 15], "paksha": paksha}


# ---------------------------------------------------------------- lunar month
@lru_cache(maxsize=2**12)
def lunar_month_at(jd: float) -> tuple[int, bool]:
    """(month index 0=Chaitra, is_adhika) of the amanta month containing jd."""
    nm1 = new_moon_before(jd)
    nm2 = new_moon_before(nm1 + 30.5)
    r1 = int(sun_lon(nm1, True) // 30)
    r2 = int(sun_lon(nm2, True) // 30)
    month = (r1 + 1) % 12
    return month, r1 == r2


@dataclass
class City:
    slug: str
    name: str
    region: str
    country: str
    lat: float
    lon: float
    tz: str

    @property
    def place(self) -> str:
        return self.name if self.region == self.name else f"{self.name}, {self.region}"


@dataclass
class Day:
    date: date
    data: dict = field(default_factory=dict)


def fmt(dt: datetime, ref: date) -> str:
    dt = (dt + timedelta(seconds=30)).replace(second=0, microsecond=0)
    s = dt.strftime("%I:%M %p").lstrip("0")
    if dt.date() != ref:
        s += " " + dt.strftime("%b %d").replace(" 0", " ")
    return s


def compute_day(city: City, d: date) -> dict:
    tz = ZoneInfo(city.tz)
    local_mid = datetime(d.year, d.month, d.day, tzinfo=tz)
    jd0 = jd_from_dt(local_mid)
    sr = sun_event(jd0, city.lat, city.lon, True)
    ss = sun_event(sr, city.lat, city.lon, False)
    sr_next = sun_event(ss, city.lat, city.lon, True)

    t_idx = int(tithi_value(sr)) % 30
    t_end = find_end(tithi_value, sr, 30)
    tithis = [{**tithi_label(t_idx), "idx": t_idx, "end": fmt(dt_from_jd(t_end, tz), d)}]
    if t_end < sr_next:
        n_idx = (t_idx + 1) % 30
        n_end = find_end(tithi_value, t_end + 1e-5, 30)
        tithis.append({**tithi_label(n_idx), "idx": n_idx, "end": fmt(dt_from_jd(n_end, tz), d)})

    k_idx = int(nakshatra_value(sr)) % 27
    k_end = find_end(nakshatra_value, sr, 27)
    naks = [{"idx": k_idx, "en": NAK_EN[k_idx], "te": NAK_TE[k_idx], "end": fmt(dt_from_jd(k_end, tz), d)}]
    if k_end < sr_next:
        k2 = (k_idx + 1) % 27
        k2_end = find_end(nakshatra_value, k_end + 1e-5, 27)
        naks.append({"idx": k2, "en": NAK_EN[k2], "te": NAK_TE[k2], "end": fmt(dt_from_jd(k2_end, tz), d)})

    y_idx = int(yoga_value(sr)) % 27
    y_end = find_end(yoga_value, sr, 27)
    c_idx = int(karana_value(sr)) % 60
    c_end = find_end(karana_value, sr, 60)

    weekday = (d.weekday() + 1) % 7  # Sunday = 0
    day_len = ss - sr
    eighth = day_len / 8

    def seg(n):
        a = sr + (n - 1) * eighth
        return f"{fmt(dt_from_jd(a, tz), d)} to {fmt(dt_from_jd(a + eighth, tz), d)}"

    mid = sr + day_len / 2
    abhijit = (f"{fmt(dt_from_jd(mid - day_len / 30, tz), d)} to "
               f"{fmt(dt_from_jd(mid + day_len / 30, tz), d)}")

    month, adhika = lunar_month_at(sr)
    return {
        "date": d.isoformat(),
        "weekday": weekday,
        "vara": {"en": VARA_EN[weekday], "te": VARA_TE[weekday]},
        "sunrise": fmt(dt_from_jd(sr, tz), d),
        "sunset": fmt(dt_from_jd(ss, tz), d),
        "tithi": tithis,
        "nakshatra": naks,
        "yoga": {"en": YOGA_EN[y_idx], "end": fmt(dt_from_jd(y_end, tz), d)},
        "karana": {"en": karana_name(c_idx), "end": fmt(dt_from_jd(c_end, tz), d)},
        "month": {"idx": month, "en": MONTH_EN[month], "te": MONTH_TE[month], "adhika": adhika},
        "paksha": tithis[0]["paksha"],
        "rahu": seg(RAHU_SEG[weekday]),
        "yamagandam": seg(YAMA_SEG[weekday]),
        "gulika": seg(GULIKA_SEG[weekday]),
        "abhijit": abhijit if weekday != 3 else None,  # Abhijit not used on Wednesday
        "_jd": {"sr": sr, "ss": ss, "sr_next": sr_next},
    }


def samvatsara_for(ugadi_year: int) -> str:
    return SAMVATSARA[(ugadi_year - 1987) % 60]
