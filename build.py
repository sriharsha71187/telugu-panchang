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

import zoneinfo

from jinja2 import Environment, FileSystemLoader, select_autoescape

try:  # use the bundled IANA database so time-zone changes (such as B.C.'s 2026 move) are current
    import tzdata  # noqa: F401
    zoneinfo.reset_tzpath([])
except ImportError:
    pass

from engine.cities import CITIES, NORTH_AMERICA, grouped, split_zone, zone_of
from engine.festivals import all_events, LUNAR_FESTIVALS
from engine.panchang import compute_day, samvatsara_for
from engine import insights as ins
from guides import GUIDES

ROOT = Path(__file__).parent
OUT = ROOT / "site"
SITE_NAME = os.environ.get("SITE_NAME", "Telugu Panchangam")
BASE_URL = os.environ.get("BASE_URL", "https://nripanchang.com").rstrip("/")
BASE_PATH = os.environ.get("BASE_PATH", "").rstrip("/")
YEAR = int(os.environ.get("YEAR", "2027"))
# IndexNow key (public by design: search engines fetch /{key}.txt to verify pings). See .github/workflows/pages.yml.
INDEXNOW_KEY = os.environ.get("INDEXNOW_KEY", "b4fb55b594255d4aae65859680e855c2")
# Public analytics IDs (they appear in every page's HTML). Set GA_ID= or CF_BEACON= empty to build without them.
GA_ID = "G-BXFX268ZMS"
CF_BEACON = "acfa6fdef0894ca8a5049323c83ccf9d"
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
    env.filters["md"] = lambda s: date.fromisoformat(s).strftime("%b ") + str(date.fromisoformat(s).day)
    env.filters["mon"] = lambda s: date.fromisoformat(s).strftime("%b")
    env.filters["dnum"] = lambda s: date.fromisoformat(s).day
    env.filters["wd3"] = lambda s: date.fromisoformat(s).strftime("%a")
    env.filters["monthyear"] = lambda s: date.fromisoformat(s).strftime("%B %Y")
    env.filters["masam"] = lambda te: (te[:-1] if te.endswith("ం") else te) + " మాసం"
    env.filters["long"] = lambda s: date.fromisoformat(s).strftime("%A, %B ") + str(date.fromisoformat(s).day) + date.fromisoformat(s).strftime(", %Y")
    # cache-busting version for style.css, app.js and track.js: a browser holding an older copy would pair it with new HTML
    import hashlib
    v = hashlib.sha1(b"".join((ROOT / "static" / n).read_bytes() for n in ("style.css", "app.js", "track.js"))).hexdigest()[:8]
    g = dict(v=v, pk={"Shukla": "శుక్ల పక్షం", "Krishna": "కృష్ణ పక్షం"}, site=SITE_NAME, base=BASE_PATH, base_url=BASE_URL, year=YEAR,
             cities=CITIES, zones=grouped(CITIES), samvatsara=samvatsara_for(YEAR), today=date.today().isoformat(),
             month_now=f"{date.today().month:02d}" if date.today().year == YEAR else "01",
             ads_client=os.environ.get("ADS_CLIENT", ""),
             ga_id=os.environ.get("GA_ID", GA_ID), cf_beacon=os.environ.get("CF_BEACON", CF_BEACON))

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
    city_days: dict[str, list] = {}
    city_events: dict[str, list] = {}
    week, week_city, ugadi = [], CITIES[0], f"{YEAR}-04-01"
    n_days = (END - START).days + 1
    for city in CITIES:
        city_days[city.slug] = days = [compute_day(city, START + timedelta(n)) for n in range(n_days)]
        city_events[city.slug] = all_events(days, city.tz)
    zone_splits = {}
    for c in CITIES:
        zone_splits.setdefault(split_zone(c), []).append(c)
    zone_splits = {z: ins.city_splits(cs, city_events, YEAR) for z, cs in zone_splits.items()}
    splits = zone_splits["North America"]
    hyd = ins.HYDERABAD
    hyd_days = [compute_day(hyd, START + timedelta(n)) for n in range(n_days)]
    hyd_events = all_events(hyd_days, hyd.tz)
    for city in CITIES:
        days, events = city_days[city.slug], city_events[city.slug]
        ev_by_date: dict[str, list] = {}
        for e in events:
            ev_by_date.setdefault(e["date"], []).append(e)
            if e["kind"] == "festival" and e["date"].startswith(str(YEAR)):
                by_festival.setdefault(e["slug"], []).append((city, e))

        public = []
        for d in days:
            r = {k: v for k, v in d.items() if k != "_jd"}
            r["events"] = [dict({"en": e["en"], "te": e["te"], "kind": e["kind"]},
                                **({"page": f"{e['slug']}-{YEAR}"} if e["kind"] == "festival" and e["slug"] in MAJOR
                                   and e["date"].startswith(str(YEAR)) else {}))
                           for e in ev_by_date.get(d["date"], [])]
            public.append(r)
        write(f"{city.slug}/data.json", json.dumps(public, ensure_ascii=False, separators=(",", ":")))

        year_days = [r for r in public if r["date"].startswith(str(YEAR))]
        if city is CITIES[0]:
            t = date.today().isoformat()
            start = next((k for k, r in enumerate(public) if r["date"] == t), 0)
            week = public[start:start + 7]
            home_sample = public[start]
            home_ahead = ahead(public, start, city)
            home_up = [linked(e, city) for e in events if e["kind"] != "vrat" and e["date"] >= public[start]["date"]][:6]
            ugadi = next((e["date"] for e in events if e["slug"] == "ugadi" and e["date"].startswith(str(YEAR))), ugadi)
        sample = next((r for r in public if r["date"] == date.today().isoformat()), year_days[0])
        city_ahead = ahead(public, public.index(sample), city)
        year_events = [e for e in events if e["date"].startswith(str(YEAR))]
        months = []
        cal = Calendar(firstweekday=6)
        lookup = {r["date"]: r for r in public}
        for m in range(1, 13):
            weeks = [[lookup.get(d.isoformat()) if d.month == m else None
                      for d in week] for week in cal.monthdatescalendar(YEAR, m)]
            months.append({"m": m, "name": date(YEAR, m, 1).strftime("%B"), "weeks": weeks})
        own = []
        for sp in zone_splits[split_zone(city)]:
            for gi, grp in enumerate(sp["groups"]):
                biggest = max(len(g["cities"]) for g in sp["groups"])
                if city in grp["cities"] and len(grp["cities"]) < biggest:
                    others = [g for g in sp["groups"] if g is not grp]
                    own.append({"name": sp["name"], "date": grp["date"], "with": len(grp["cities"]) - 1,
                                 "others": others})
        page(f"{city.slug}/index.html", "city.html", city=city, sample=sample,
             x=city_ahead, sun=ins.sun_stats(city, days, YEAR), dst=ins.dst_moves(city.tz, YEAR), own_splits=own,
             zone=split_zone(city), zone_size=sum(split_zone(c) == split_zone(city) for c in CITIES),
             india=ins.india_diff(events, hyd_events, YEAR),
             upcoming=[linked(e, city) for e in events if e["kind"] != "vrat" and e["date"] >= date.today().isoformat()][:8])
        for mo in months:
            page(f"{city.slug}/calendar-{YEAR}-{mo['m']:02d}.html", "month.html", city=city, month=mo,
                 months=months)
        page(f"{city.slug}/ekadashi-{YEAR}.html", "ekadashi.html", city=city,
             items=[e for e in year_events if e["kind"] == "ekadashi"])
        page(f"{city.slug}/festivals-{YEAR}.html", "festivals_city.html", city=city,
             festivals=[e for e in year_events if e["kind"] == "festival"],
             vrats=[e for e in year_events if e["kind"] == "vrat"])
        write(f"{city.slug}/telugu-calendar-{YEAR}.ics", ics(city, [e for e in events if e["kind"] != "vrat"]))
        # stable names for calendar subscriptions: every date the build covers, so next year's appear on their own
        write(f"{city.slug}/telugu-calendar.ics", ics(city, [e for e in events if e["kind"] != "vrat"], "Telugu festivals and Ekadashi"))
        write(f"{city.slug}/ekadashi.ics", ics(city, [e for e in events if e["kind"] == "ekadashi"], "Ekadashi"))
        page(f"{city.slug}/telugu-calendar-{YEAR}-print.html", "print.html", city=city,
             months=[{"name": date(YEAR, m, 1).strftime("%B"),
                      "events": [e for e in year_events if int(e["date"][5:7]) == m and (
                          e["kind"] != "vrat" or e["slug"] in ("purnima", "amavasya") and not any(
                              f["date"] == e["date"] and f["kind"] == "festival" for f in year_events))]}
                     for m in range(1, 13)])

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
        groups = [(label, [(c, e) for c, e in rows if zone_of(c) == label]) for label, _ in grouped(CITIES)]
        groups = [(label, r) for label, r in groups if r]
        split = {}
        for c, e in rows:
            split.setdefault(split_zone(c), set()).add(e["date"])
        differs = any(len(v) > 1 for v in split.values())
        fest_pages.append({"slug": slug, "en": en, "te": te, "date": rows[0][1]["date"], "differs": differs})
        guide = next((gd for gd in GUIDES if gd.get("festival") == slug or slug in gd.get("also", ())), None)
        if guide:
            guide = dict(guide, slug=guide["slug"].format(year=YEAR), title=guide["title"].format(year=YEAR))
        fest_pages[-1].update(guide=guide, rows=rows, groups=groups)
    fest_pages.sort(key=lambda f: f["date"])
    for k, fp in enumerate(fest_pages):
        page(f"festivals/{fp['slug']}-{YEAR}.html", "festival.html", slug=fp["slug"], en=fp["en"], te=fp["te"],
             guide=fp["guide"], info=FESTIVAL_INFO.get(fp["slug"], ""), rows=fp["rows"], groups=fp["groups"], differs=fp["differs"],
             prev_f=fest_pages[k - 1] if k else None, next_f=fest_pages[k + 1] if k + 1 < len(fest_pages) else None)

    # guides: facts recomputed from the engine every build
    by_slug = {c.slug: c for c in CITIES}
    facts = dict(
        splits=splits, india=ins.india_compare(CITIES, city_events, hyd_events, YEAR),
        sun={c.slug: ins.sun_stats(c, city_days[c.slug], YEAR) for c in NORTH_AMERICA},
        dst={c.slug: ins.dst_jump(c, city_days[c.slug], YEAR) for c in NORTH_AMERICA},
        season={c.slug: ins.season_rahu(c, city_days[c.slug], YEAR) for c in NORTH_AMERICA},
        kartika_mondays={c.slug: ins.kartika_mondays(city_days[c.slug], YEAR) for c in NORTH_AMERICA},
        month_starts=ins.month_starts(city_days["dallas-tx"], YEAR),
        ek_rules={c.slug: ins.ekadashi_rules(city_events[c.slug], YEAR) for c in NORTH_AMERICA},
        ek_rules_hyd=ins.ekadashi_rules(hyd_events, YEAR),
        # the guides are written for North America, so their city tables stay North American
        fest={slug: sorted([ce for ce in rows if ce[0] in NORTH_AMERICA], key=lambda ce: CITIES.index(ce[0]))
              for slug, rows in by_festival.items()},
        na_count=len(NORTH_AMERICA),
        hyd={e["slug"]: e for e in hyd_events if e["date"].startswith(str(YEAR)) and e["kind"] == "festival"},
        city=by_slug, names=names, info=FESTIVAL_INFO,
        dallas_day={d["date"]: d for d in city_days["dallas-tx"]},
    )
    guides = [dict(gd, slug=gd["slug"].format(year=YEAR), title=gd["title"].format(year=YEAR),
                   desc=gd["desc"].format(year=YEAR)) for gd in GUIDES]
    for gd in guides:
        page(f"guides/{gd['slug']}.html", f"guides/{gd['tpl']}.html", guide=gd, guides=guides, f=facts)
    page("guides/index.html", "guides_index.html", guides=guides)
    fest_guides = {gd["festival"]: gd for gd in guides if gd.get("festival")}
    page("index.html", "home.html", fest_pages=fest_pages, sample=home_sample, x=home_ahead, upcoming=home_up, week=week, week_city=week_city, ugadi=ugadi,
         guides=guides, f=facts, fest_guides=fest_guides,
         cities_js=json.dumps([[c.slug, c.name, c.tz, c.lat, c.lon] for c in CITIES], ensure_ascii=False))
    page("about.html", "about.html", f=facts)
    page("methodology.html", "methodology.html", f=facts)
    page("contact.html", "contact.html")
    page("terms.html", "terms.html")
    page("privacy.html", "privacy.html")
    page("404.html", "404.html")
    shutil.copy(ROOT / "static" / "style.css", OUT / "style.css")
    shutil.copy(ROOT / "static" / "app.js", OUT / "app.js")
    shutil.copy(ROOT / "static" / "track.js", OUT / "track.js")
    shutil.copytree(ROOT / "static" / "icons", OUT / "icons")
    shutil.copy(ROOT / "static" / "sw.js", OUT / "sw.js")
    write("manifest.webmanifest", json.dumps({
        "name": "Telugu Panchangam, USA and Canada", "short_name": "Panchangam", "lang": "en",
        "description": "Today's tithi, nakshatra and rahu kalam for your US or Canadian city.",
        "start_url": f"{BASE_PATH}/?utm_source=homescreen", "scope": f"{BASE_PATH}/", "display": "standalone",
        "background_color": "#f4c247", "theme_color": "#f4c247",
        "icons": [{"src": f"{BASE_PATH}/icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": f"{BASE_PATH}/icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}]},
        ensure_ascii=False, indent=1))
    if INDEXNOW_KEY:
        write(f"{INDEXNOW_KEY}.txt", INDEXNOW_KEY)
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}{BASE_PATH}/sitemap.xml\n")
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    write(".nojekyll", "")
    print(f"Built {len(urls)} pages into {OUT}")


def linked(e: dict, city) -> dict:
    """A date card's link: the festival's page, or the city's Ekadashi list."""
    if e["kind"] == "festival" and e["slug"] in MAJOR and e["date"].startswith(str(YEAR)):
        return dict(e, href=f"{BASE_PATH}/festivals/{e['slug']}-{YEAR}.html")
    if e["kind"] == "ekadashi" and e["date"].startswith(str(YEAR)):
        return dict(e, href=f"{BASE_PATH}/{city.slug}/ekadashi-{YEAR}.html")
    return e


def ahead(public: list, i: int, city) -> dict:
    """What the leaf shows under today's times: tomorrow, the next festival and Ekadashi, and share links.
    static/app.js renders the same block in the browser for the visitor's own date and city."""
    def nxt(kind):
        for k in range(i, len(public)):
            for e in public[k]["events"]:
                if e["kind"] == kind:
                    href = (f"{BASE_PATH}/festivals/{e['page']}.html" if e.get("page") else f"{BASE_PATH}/#festivals") \
                        if kind == "festival" else f"{BASE_PATH}/{city.slug}/ekadashi-{YEAR}.html"
                    return dict(e, date=public[k]["date"], days=k - i, href=href)
        return None
    d = public[i]
    fest = nxt("festival")
    url = f"{BASE_URL}{BASE_PATH}/{city.slug}/"
    lines = [f"Telugu panchangam for {city.name}, {pretty(date.fromisoformat(d['date']))}",
             f"Tithi: {d['tithi'][0]['en']} ({d['tithi'][0]['te']}) till {d['tithi'][0]['end']}",
             f"Nakshatra: {d['nakshatra'][0]['en']} till {d['nakshatra'][0]['end']}",
             f"Rahu kalam: {d['rahu']}",
             f"Sunrise {d['sunrise']}, sunset {d['sunset']}"]
    if fest:
        lines.append(f"Next festival: {fest['en']} " + ("today" if fest["days"] == 0 else "tomorrow" if fest["days"] == 1
                                                         else f"in {fest['days']} days"))
    lines.append(url + "?utm_source=whatsapp&utm_medium=share")
    return dict(slug=city.slug, tomorrow=public[i + 1] if i + 1 < len(public) else None, fest=fest, ek=nxt("ekadashi"),
                wa="\n".join(lines))


def ics(city, events, name="Telugu festivals and Ekadashi") -> str:
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", f"PRODID:-//{SITE_NAME}//{city.slug}//EN",
             f"X-WR-CALNAME:{name} - {city.name}", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
             "REFRESH-INTERVAL;VALUE=DURATION:P7D", "X-PUBLISHED-TTL:P7D"]
    for e in events:
        d = date.fromisoformat(e["date"])
        lines += ["BEGIN:VEVENT", f"UID:{e['slug']}-{e['date']}-{city.slug}@telugu-panchang",
                  f"DTSTAMP:{date.today():%Y%m%d}T000000Z", f"DTSTART;VALUE=DATE:{d:%Y%m%d}",
                  f"DTEND;VALUE=DATE:{d + timedelta(days=1):%Y%m%d}", f"SUMMARY:{e['en']}",
                  f"DESCRIPTION:{e.get('note', '')} ({city.name})", "TRANSP:TRANSPARENT",
                  # reminder at 6 PM the evening before
                  "BEGIN:VALARM", "ACTION:DISPLAY", f"DESCRIPTION:Tomorrow: {e['en']}", "TRIGGER:-PT6H", "END:VALARM",
                  "END:VEVENT"]
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"


if __name__ == "__main__":
    main()
