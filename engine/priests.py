"""Priests who asked to be listed: in the site's cities, and anywhere in the world for online pujas.

Priests add themselves through a sign-up form. The answers stay in the site
owner's private spreadsheet; only approved rows, and only the columns below, are
published from it as a CSV, which the build reads. Nothing about a priest is
stored in this public repository, where a removed phone number would stay in the
history: a row taken off the sheet is gone from the site after the next build.
"""

import csv
import io
import re
import time
import urllib.request
from pathlib import Path

from .cities import CITIES

# The published columns. "city" is the nearest of the site's cities, or the form's "not near these" answer, and "location"
# is then where the priest lives. "also" lists other cities they travel to, "online" whether they do pujas by video call.
COLUMNS = ("name", "based_at", "city", "also", "languages", "services", "about", "phone", "whatsapp", "email", "website",
           "location", "online")
DIAL = {"US": "1", "CA": "1", "GB": "44", "DE": "49", "NL": "31", "IE": "353", "FR": "33", "BE": "32", "SE": "46",
        "DK": "45", "FI": "358", "IT": "39", "ES": "34", "PT": "351", "PL": "48", "CH": "41", "AU": "61", "AE": "971",
        "QA": "974", "OM": "968", "KW": "965", "SA": "966", "BH": "973", "SG": "65", "MY": "60", "IN": "91"}
BY_NAME = {c.name.lower(): c for c in CITIES}


def read(src: str) -> bytes:
    """The published CSV as it is; "" is an empty listing."""
    if not src.startswith("https://"):
        return Path(src).read_bytes() if src else b""
    for attempt in range(4):
        try:
            with urllib.request.urlopen(src, timeout=30) as r:
                return r.read()
        except OSError:
            if attempt == 3:
                raise
            time.sleep(2 ** (attempt + 1))
    raise AssertionError("unreachable")


def _list(s: str) -> list[str]:
    return [x.strip() for x in re.split(r"[,;\n]", s) if x.strip()]


def _phone(raw: str, code: str) -> str:
    """Digits with the country code, or "" when the number cannot be one.

    code is the dialling code of the priest's country, or "" when it is not known: then the number must carry its own."""
    # "+44 (0)20 ..." writes the trunk zero that is dropped when dialling from abroad
    s = re.sub(r"[^\d+]", "", raw.replace("(0)", ""))
    if s.startswith("+"):
        n = s[1:]
    elif s.startswith("00"):
        n = s[2:]
    elif not code:
        n = s if len(s) >= 11 and not s.startswith("0") else ""
    elif code == "1":
        n = s if len(s) == 11 and s.startswith("1") else "1" + s
    elif s.startswith(code) and len(s) - len(code) >= 8:  # spreadsheets drop the "+" of a number typed without spaces
        n = s
    else:  # Italian numbers keep their leading zero
        n = code + (s if code == "39" else s.lstrip("0"))
    ok = len(n) == 11 if n.startswith("1") else 8 <= len(n) <= 15
    return n if n.isdigit() and ok else ""


def _show(n: str) -> str:
    if n.startswith("1"):
        return f"+1 {n[1:4]} {n[4:7]} {n[7:]}"
    code = next((c for c in sorted(set(DIAL.values()), key=len, reverse=True) if n.startswith(c)), "")
    return f"+{code} {n[len(code):]}" if code else "+" + n


def _website(raw: str) -> str:
    raw = raw.strip()
    if raw and "://" not in raw:
        raw = "https://" + raw
    return raw if re.fullmatch(r"https?://[^\s/@]+\.[^\s/@]+(/\S*)?", raw, re.I) else ""


def _about(raw: str, limit: int = 800) -> str:
    """The priest's own words, on one line; a very long text ends after its last full sentence, or word, that fits."""
    text = " ".join(raw.split())
    if len(text) <= limit:
        return text
    cut = text[:limit]
    end = max(cut.rfind(c + " ") for c in ".!?।")
    return cut[:end + 1] if end > 0 else cut.rsplit(" ", 1)[0] + "…"


def load(raw: bytes) -> list[dict]:
    """Every priest that can be listed: a name, a place and at least one public way to reach them.

    An unreadable sheet raises, so the build stops and the live site keeps its current listings."""
    if not raw:
        return []
    rows = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    missing = set(COLUMNS) - set(rows.fieldnames or ())
    if missing:
        raise ValueError(f"The priest sheet has no column {', '.join(sorted(missing))}")
    out = []
    for i, row in enumerate(rows, start=2):
        r = {k: (row[k] or "").strip() for k in COLUMNS}
        if not any(r.values()):
            continue
        main = BY_NAME.get(r["city"].lower())
        answer = r["online"].lower()  # "Yes, online and in person", "Online only" or "No, in person only"
        online_only = answer.startswith("online only")
        online = online_only or answer.startswith("yes")
        if not r["name"] or not (main or r["location"] or online):
            print(f"Priest sheet row {i} skipped: no name or no place")
            continue
        also = {n.lower() for n in _list(r["also"])}
        cities = [] if online_only else [c for c in CITIES if c is main or c.name.lower() in also]
        cities.sort(key=lambda c: c is not main)
        code = DIAL[main.country] if main else DIAL["IN"] if re.search(r"\b(india|bharat)\b", r["location"], re.I) else ""
        phone, wa = _phone(r["phone"], code), _phone(r["whatsapp"], code)
        email = r["email"] if re.fullmatch(r"[^\s@?&]+@[^\s@?&]+\.[^\s@?&]+", r["email"]) else ""
        p = dict(name=r["name"], based_at=r["based_at"], about=_about(r["about"]), city=main, place=main.name if main else r["location"],
                 online=online, online_only=online_only,
                 cities=cities, languages=_list(r["languages"]), services=_list(r["services"]),
                 phone=phone, phone_text=_show(phone) if phone else "", whatsapp=wa, email=email, website=_website(r["website"]))
        if not (phone or wa or email or p["website"]):
            print(f"Priest sheet row {i} skipped: no usable public contact")
            continue
        out.append(p)
    order = {c.slug: k for k, c in enumerate(CITIES)}
    return sorted(out, key=lambda p: (order[p["city"].slug] if p["city"] else len(order), p["name"].lower()))


def by_city(priests: list[dict]) -> dict[str, list[dict]]:
    """{city slug: priests}, those based in the city before those who travel to it."""
    out: dict[str, list[dict]] = {}
    for p in priests:
        for c in p["cities"]:
            out.setdefault(c.slug, []).append(p)
    return {s: sorted(ps, key=lambda p: not p["city"] or p["city"].slug != s) for s, ps in out.items()}
