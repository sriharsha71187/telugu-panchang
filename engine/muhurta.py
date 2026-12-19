"""Choghadiya (Hindi, Gujarati) and Gowri Panchangam / Nalla Neram (Tamil).

Both split daytime (sunrise to sunset) and night (sunset to the next sunrise) into 8 equal parts and
name each part from a fixed table by weekday. The tables below match Drik Panchang's Choghadiya and
Tamil Gowri Panchangam pages (checked day by day; see tools/check_muhurta.py).
static/app.js carries the same tables (MUHURTA) to draw the periods for the visitor's own date.
"""
from __future__ import annotations

from datetime import date
from zoneinfo import ZoneInfo

from .panchang import dt_from_jd, fmt

# ---------------------------------------------------------------- Choghadiya
# names in the order Udveg, Char, Labh, Amrit, Kaal, Shubh, Rog (index = position in this list)
CHOG = {
    "en": ["Udveg", "Char", "Labh", "Amrit", "Kaal", "Shubh", "Rog"],
    "hi": ["उद्वेग", "चर", "लाभ", "अमृत", "काल", "शुभ", "रोग"],
    "gu": ["ઉદ્વેગ", "ચલ", "લાભ", "અમૃત", "કાળ", "શુભ", "રોગ"],
    "q": ["bad", "neutral", "good", "best", "bad", "good", "bad"],
    "meaning": ["Anxiety", "Moving", "Gain", "Nectar", "Loss", "Auspicious", "Illness"],
}
_DAY_START = [0, 3, 6, 2, 5, 1, 4]     # Sunday first: Udveg, Amrit, Rog, Labh, Shubh, Char, Kaal
VAAR_VELA = [4, 7, 2, 5, 8, 3, 6]      # 1-based daytime part, Sunday first (Drik marks these as Vaar Vela)


def chog_names(weekday: int) -> list[int]:
    """16 name indexes: 8 day parts then 8 night parts. Day steps +1, night starts with the day
    sequence of weekday + 4 and steps -2 (Shubh, Amrit, Char, Rog, Kaal, Labh, Udveg)."""
    d0, n0 = _DAY_START[weekday], _DAY_START[(weekday + 4) % 7]
    return [(d0 + k) % 7 for k in range(8)] + [(n0 - 2 * k) % 7 for k in range(8)]


# ---------------------------------------------------------------- Gowri Panchangam
GOWRI = {
    "en": ["Amirdha", "Uthi", "Rogam", "Laabam", "Dhanam", "Sugam", "Soram", "Visham"],
    "ta": ["அமிர்தம்", "உத்தி", "ரோகம்", "லாபம்", "தனம்", "சுகம்", "சோரம்", "விஷம்"],
    "q": ["best", "good", "bad", "good", "good", "good", "bad", "bad"],
    "meaning": ["Nectar", "Success", "Illness", "Gain", "Wealth", "Comfort", "Loss", "Poison"],
}
A, U, R, L, D, S, SO, V = range(8)
# the Pambu Panchangam table as Drik Panchang publishes it, Sunday first
GOWRI_DAY = [
    [U, A, R, L, D, S, SO, V],
    [A, V, R, L, D, S, SO, U],
    [R, L, D, S, SO, U, V, A],
    [L, D, S, SO, V, U, A, R],
    [D, S, SO, U, A, V, R, L],
    [S, SO, U, V, A, R, L, D],
    [SO, U, V, A, R, L, D, S],
]
GOWRI_NIGHT = [
    [D, S, SO, V, U, A, R, L],
    [S, SO, U, A, V, R, L, D],
    [SO, U, V, A, R, L, D, S],
    [U, A, R, L, D, S, SO, V],
    [A, V, R, L, D, S, SO, U],
    [R, L, D, S, SO, U, V, A],
    [L, D, S, SO, U, V, A, SO],
]


def gowri_names(weekday: int) -> list[int]:
    return GOWRI_DAY[weekday] + GOWRI_NIGHT[weekday]


# ---------------------------------------------------------------- periods
KIND = {"en": "chog", "hi": "chog", "gu": "chog", "ta": "gowri"}


def periods(day: dict, tz: str, kind: str) -> list[dict]:
    """The 16 periods of one panchang day (sunrise to next sunrise) with local start and end times."""
    jd = day["_jd"]
    z = ZoneInfo(tz)
    ref = date.fromisoformat(day["date"])
    names = chog_names(day["weekday"]) if kind == "chog" else gowri_names(day["weekday"])
    table = CHOG if kind == "chog" else GOWRI
    out = []
    for k in range(16):
        a, b = (jd["sr"], jd["ss"]) if k < 8 else (jd["ss"], jd["sr_next"])
        part = (b - a) / 8
        j = k % 8
        n = names[k]
        out.append({"n": n, "en": table["en"][n], "q": table["q"][n], "meaning": table["meaning"][n],
                    "night": k >= 8, "start": fmt(dt_from_jd(a + j * part, z), ref),
                    "end": fmt(dt_from_jd(a + (j + 1) * part, z), ref),
                    "vela": "Vaar Vela" if kind == "chog" and k < 8 and VAAR_VELA[day["weekday"]] == k + 1
                    else "Kaal Vela" if kind == "chog" and k < 8 and n == 4
                    else "Kaal Ratri" if kind == "chog" and k >= 8 and n == 2 else ""})
    return out


def sun_epochs(day: dict) -> list[int]:
    """Sunrise, sunset and next sunrise as Unix seconds, for app.js to rebuild the periods."""
    return [round((day["_jd"][k] - 2440587.5) * 86400) for k in ("sr", "ss", "sr_next")]


PAGE = {"chog": "choghadiya.html", "gowri": "nalla-neram.html"}


def config(code: str) -> dict | None:
    """What pages and app.js need to name the periods in one language (None: the language has none)."""
    kind = KIND.get(code)
    if not kind:
        return None
    t = CHOG if kind == "chog" else GOWRI
    return dict(kind=kind, page=PAGE[kind], name="Choghadiya" if kind == "chog" else "Nalla Neram",
                native={"en": "Choghadiya", "hi": "चौघड़िया", "gu": "ચોઘડિયા", "ta": "நல்ல நேரம்"}[code],
                table="Choghadiya" if kind == "chog" else "Gowri Panchangam",
                en=t["en"], te=t[code], q=t["q"], meaning=t["meaning"],
                seq=[(chog_names if kind == "chog" else gowri_names)(w) for w in range(7)],
                vv=VAAR_VELA if kind == "chog" else None)
