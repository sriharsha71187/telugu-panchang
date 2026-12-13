"""Build the static site into ./site.

Usage: python build.py            (BASE_URL and BASE_PATH come from the environment)
"""
from __future__ import annotations

import json
import os
import shutil
from calendar import Calendar
from datetime import date, timedelta
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from engine.cities import CITIES
from engine.festivals import all_events, LUNAR_FESTIVALS
from engine.panchang import compute_day, samvatsara_for

ROOT = Path(__file__).parent
OUT = ROOT / "site"
SITE_NAME = os.environ.get("SITE_NAME", "Telugu Panchangam")
BASE_URL = os.environ.get("BASE_URL", "https://nripanchang.com").rstrip("/")
BASE_PATH = os.environ.get("BASE_PATH", "").rstrip("/")
YEAR = int(os.environ.get("YEAR", "2027"))
START = date(YEAR - 1, 12, 1)
END = date(YEAR + 1, 1, 31)

FESTIVAL_INFO = {
    "ugadi": "Telugu New Year, the first day of Chaitra. Families prepare Ugadi pachadi and listen to the year’s panchanga sravanam.",
    "sri-rama-navami": "Birth of Sri Rama on Chaitra Shukla Navami, observed at midday. Temples hold Sita Rama Kalyanam.",
    "akshaya-tritiya": "Vaishakha Shukla Tritiya, considered auspicious for new beginnings and buying gold.",
    "hanuman-jayanti": "In the Telugu tradition, Hanuman Jayanti falls on Vaishakha Krishna Dashami.",
    "guru-purnima": "Ashadha Purnima, honouring one’s teachers and Veda Vyasa.",
    "krishna-janmashtami": "Birth of Sri Krishna on Shravana Krishna Ashtami (amanta), observed in Telugu homes as Krishnashtami.",
    "vinayaka-chavithi": "Bhadrapada Shukla Chaturthi, the festival of Lord Ganesha, with puja at midday.",
    "vijayadashami": "Ashwayuja Shukla Dashami, the tenth day of Dasara (Navaratri).",
    "naraka-chaturdashi": "Ashwayuja Krishna Chaturdashi, the day before Deepavali Lakshmi Puja in the Telugu calendar.",
    "deepavali": "Ashwayuja Amavasya. Lakshmi Puja is performed in the evening (pradosha).",
    "nagula-chavithi": "Kartika Shukla Chaturthi, when families offer milk at snake mounds or temples.",
    "karthika-purnima": "Full moon of Kartika, a major day for lamps and Shiva worship.",
    "vasant-panchami": "Magha Shukla Panchami, dedicated to Goddess Saraswati; many children begin learning (Aksharabhyasam).",
    "ratha-saptami": "Magha Shukla Saptami, the birthday of Surya.",
    "maha-shivaratri": "Magha Krishna Chaturdashi (amanta), the great night of Shiva, observed at midnight.",
    "holika-dahan": "Phalguna Purnima evening bonfire; Holi colours are played the next day.",
    "holi": "Festival of colours, the day after Holika Dahan.",
    "varalakshmi-vratam": "Friday before Shravana Purnima, when married women worship Goddess Varalakshmi.",
    "bhogi": "First day of the Sankranti festival, with the Bhogi bonfire.",
    "makara-sankranti": "The Sun enters Makara (Capricorn). The main day of the three-day Sankranti festival.",
    "kanuma": "Third day of Sankranti, honouring cattle.",
}
MAJOR = ["makara-sankranti", "ugadi", "sri-rama-navami", "vinayaka-chavithi", "vijayadashami",
         "deepavali", "maha-shivaratri", "krishna-janmashtami", "varalakshmi-vratam", "holi",
         "bhogi", "kanuma", "akshaya-tritiya", "hanuman-jayanti", "guru-purnima", "naraka-chaturdashi",
         "nagula-chavithi", "karthika-purnima", "vasant-panchami", "ratha-saptami", "holika-dahan"]


def pretty(d: date) -> str:
    return d.strftime("%a, %b ") + str(d.day)


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    env = Environment(loader=FileSystemLoader(ROOT / "templates"),
                      autoescape=select_autoescape(["html", "xml"]))
    env.filters["pretty"] = lambda s: pretty(date.fromisoformat(s))
    env.filters["short"] = lambda s: pretty(date.fromisoformat(s))
    env.filters["mon"] = lambda s: date.fromisoformat(s).strftime("%b")
    env.filters["dnum"] = lambda s: date.fromisoformat(s).day
    env.filters["wd3"] = lambda s: date.fromisoformat(s).strftime("%a")
    env.filters["monthyear"] = lambda s: date.fromisoformat(s).strftime("%B %Y")
    env.filters["long"] = lambda s: date.fromisoformat(s).strftime("%A, %B ") + str(date.fromisoformat(s).day) + date.fromisoformat(s).strftime(", %Y")
    env.filters["masam"] = lambda te: (te[:-1] if te.endswith("ం") else te) + " మాసం"
    g = dict(pk={"Shukla": "శుక్ల పక్షం", "Krishna": "కృష్ణ పక్షం"}, site=SITE_NAME, base=BASE_PATH, base_url=BASE_URL, year=YEAR,
             cities=CITIES, samvatsara=samvatsara_for(YEAR), today=date.today().isoformat(),
             ads_client=os.environ.get("ADS_CLIENT", ""))

    def write(rel: str, html: str) -> None:
        p = OUT / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(html, encoding="utf-8")

    urls: list[str] = []

    def page(rel: str, tpl: str, **ctx) -> None:
        canonical = f"{BASE_URL}{BASE_PATH}/{rel}".replace("index.html", "")
        write(rel, env.get_template(tpl).render(**g, canonical=canonical, **ctx))
        if not rel.startswith("404"):
            urls.append(canonical)

    by_festival: dict[str, list] = {}
    week, week_city, ugadi = [], CITIES[0], f"{YEAR}-04-01"
    n_days = (END - START).days + 1
    for city in CITIES:
        days = [compute_day(city, START + timedelta(n)) for n in range(n_days)]
        events = all_events(days, city.tz)
        ev_by_date: dict[str, list] = {}
        for e in events:
            ev_by_date.setdefault(e["date"], []).append(e)
            if e["kind"] == "festival" and e["date"].startswith(str(YEAR)):
                by_festival.setdefault(e["slug"], []).append((city, e))

        public = []
        for d in days:
            r = {k: v for k, v in d.items() if k != "_jd"}
            r["events"] = [{"en": e["en"], "te": e["te"], "kind": e["kind"]} for e in ev_by_date.get(d["date"], [])]
            public.append(r)
        write(f"{city.slug}/data.json", json.dumps(public, ensure_ascii=False, separators=(",", ":")))

        year_days = [r for r in public if r["date"].startswith(str(YEAR))]
        if city is CITIES[0]:
            t = date.today().isoformat()
            start = next((k for k, r in enumerate(public) if r["date"] == t), 0)
            week = public[start:start + 7]
            home_sample = public[start]
            home_up = [e for e in events if e["kind"] != "vrat" and e["date"] >= public[start]["date"]][:6]
            ugadi = next((e["date"] for e in events if e["slug"] == "ugadi" and e["date"].startswith(str(YEAR))), ugadi)
        sample = next((r for r in public if r["date"] == date.today().isoformat()), year_days[0])
        year_events = [e for e in events if e["date"].startswith(str(YEAR))]
        months = []
        cal = Calendar(firstweekday=6)
        lookup = {r["date"]: r for r in public}
        for m in range(1, 13):
            weeks = [[lookup.get(d.isoformat()) if d.month == m else None
                      for d in week] for week in cal.monthdatescalendar(YEAR, m)]
            months.append({"m": m, "name": date(YEAR, m, 1).strftime("%B"), "weeks": weeks})
        page(f"{city.slug}/index.html", "city.html", city=city, sample=sample,
             upcoming=[e for e in events if e["kind"] != "vrat" and e["date"] >= date.today().isoformat()][:8])
        for mo in months:
            page(f"{city.slug}/calendar-{YEAR}-{mo['m']:02d}.html", "month.html", city=city, month=mo,
                 months=months)
        page(f"{city.slug}/ekadashi-{YEAR}.html", "ekadashi.html", city=city,
             items=[e for e in year_events if e["kind"] == "ekadashi"])
        page(f"{city.slug}/festivals-{YEAR}.html", "festivals_city.html", city=city,
             festivals=[e for e in year_events if e["kind"] == "festival"],
             vrats=[e for e in year_events if e["kind"] == "vrat"])
        write(f"{city.slug}/telugu-calendar-{YEAR}.ics", ics(city, [e for e in events if e["kind"] != "vrat"]))

    names = {slug: (en, te) for slug, en, te, *_ in LUNAR_FESTIVALS}
    names.update({"holi": ("Holi", "హోలీ"), "varalakshmi-vratam": ("Varalakshmi Vratam", "వరలక్ష్మీ వ్రతం"),
                  "bhogi": ("Bhogi", "భోగి"), "makara-sankranti": ("Makara Sankranti", "మకర సంక్రాంతి"),
                  "kanuma": ("Kanuma", "కనుమ"), "krishna-janmashtami": ("Sri Krishnashtami", "శ్రీ కృష్ణాష్టమి")})
    fest_pages = []
    for slug in MAJOR:
        rows = by_festival.get(slug)
        if not rows:
            continue
        en, te = names[slug]
        dates = sorted({e["date"] for _, e in rows})
        fest_pages.append({"slug": slug, "en": en, "te": te, "date": dates[0], "differs": len(dates) > 1})
        page(f"festivals/{slug}-{YEAR}.html", "festival.html", slug=slug, en=en, te=te,
             info=FESTIVAL_INFO.get(slug, ""), rows=rows, differs=len(dates) > 1)
    fest_pages.sort(key=lambda f: f["date"])
    page("index.html", "home.html", fest_pages=fest_pages, sample=home_sample, upcoming=home_up, week=week, week_city=week_city, ugadi=ugadi)
    page("about.html", "about.html")
    page("privacy.html", "privacy.html")
    page("404.html", "404.html")
    shutil.copy(ROOT / "static" / "style.css", OUT / "style.css")
    shutil.copy(ROOT / "static" / "app.js", OUT / "app.js")
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}{BASE_PATH}/sitemap.xml\n")
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    write(".nojekyll", "")
    print(f"Built {len(urls)} pages into {OUT}")


def ics(city, events) -> str:
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", f"PRODID:-//{SITE_NAME}//{city.slug}//EN",
             f"X-WR-CALNAME:Telugu festivals and Ekadashi - {city.name}", "CALSCALE:GREGORIAN"]
    for e in events:
        d = date.fromisoformat(e["date"])
        lines += ["BEGIN:VEVENT", f"UID:{e['slug']}-{e['date']}-{city.slug}@telugu-panchang",
                  f"DTSTAMP:{date.today():%Y%m%d}T000000Z", f"DTSTART;VALUE=DATE:{d:%Y%m%d}",
                  f"DTEND;VALUE=DATE:{d + timedelta(days=1):%Y%m%d}", f"SUMMARY:{e['en']}",
                  f"DESCRIPTION:{e.get('note', '')} ({city.name})", "TRANSP:TRANSPARENT", "END:VEVENT"]
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"


if __name__ == "__main__":
    main()
