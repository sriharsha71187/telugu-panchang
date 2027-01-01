"""Build the static site into ./site.

Usage: python build.py            (BASE_URL and BASE_PATH come from the environment)
"""
from __future__ import annotations

import hashlib
import json
import multiprocessing
import os
import re
import shutil
from calendar import Calendar
from concurrent.futures import ProcessPoolExecutor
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
from engine.daily import day_periods, lagna_rows, timings
from engine.festivals import all_events, solar_months
from engine.lang import LANGS, client_labels, localize_day, masam
from engine.muhurta import config as mu_config, periods, sun_epochs
from engine.panchang import MONTH_EN, NAK_EN, TITHI_EN, compute_day, samvatsara_for, tithi_label
from engine import ceremonies as cer
from engine import insights as ins
from engine import kundli
from engine import greetings
from engine import navagraha as ng
from engine import stardays as sd
from engine import tithidays as td
from engine import priests as pr
from engine import temples as tp
from engine import meanings, syllables
from engine import weekends as wkd
from engine.insights import REF_CITIES
from guides import GUIDES

ROOT = Path(__file__).parent
OUT = ROOT / "site"
BASE_URL = os.environ.get("BASE_URL", "https://nripanchang.com").rstrip("/")
BASE_PATH = os.environ.get("BASE_PATH", "").rstrip("/")
SITE = "NRI Panchang"  # the site's name in every language
YEAR = int(os.environ.get("YEAR", "2027"))
# Festival pages that keep their old root address through Sankranti 2027, because Google ranks them there (see kept_addresses)
KEEP_OLD = ("bhogi", "makara-sankranti", "kanuma")
KEEP_OLD_UNTIL = date(2027, 1, 20)
# AdSense publisher id ("ca-pub-..."): loads the AdSense script in <head> (site verification, review) and writes ads.txt.
ADS_CLIENT = "ca-pub-3038855108658252"
# AdSense ad unit ids per slot kind, e.g. "leader=1234567890,rect=...,rail=...". A slot kind shows only once it has a unit id,
# so the site carries no empty ad boxes during review. Placement is manual (not Auto ads) to keep pages uncluttered.
ADS_UNITS = ""
# IndexNow key (public by design: search engines fetch /{key}.txt to verify pings). See .github/workflows/pages.yml.
INDEXNOW_KEY = os.environ.get("INDEXNOW_KEY", "b4fb55b594255d4aae65859680e855c2")
# Public analytics IDs (they appear in every page's HTML). Set GA_ID= or CF_BEACON= empty to build without them.
GA_ID = "G-BXFX268ZMS"
CF_BEACON = "acfa6fdef0894ca8a5049323c83ccf9d"
# Priest listing (engine/priests.py): the sign-up form's address, and the CSV of approved rows published from its sheet.
# Both are public. While the form is empty the listing and every link to it stay off the site.
PRIESTS_FORM = os.environ.get("PRIESTS_FORM", "https://docs.google.com/forms/d/e/1FAIpQLSd3-B1v3H2_u5tInnOBoegWkuBkT7lxHnv3-U35sB-mHp5Skg/viewform")
PRIESTS_CSV = os.environ.get("PRIESTS_CSV", "https://docs.google.com/spreadsheets/d/e/2PACX-1vTWVTEnHTI9psMDAGh4AtTM6dKoptfISzKMAAGNnIBmk1mjr5Kq7KEbgGmuHyfIjKYt_pIPFOINRT56/pub"
                             "?gid=1824124312&single=true&output=csv")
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
KN_INFO = {
    "ugadi": "Kannada New Year, the first day of Chaitra. Families eat bevu-bella (neem and jaggery) and hear the year’s panchanga.",
    "sri-rama-navami": "Birth of Sri Rama on Chaitra Shukla Navami, observed at midday, with panaka and kosambari offered at temples.",
    "akshaya-tritiya": "Vaishakha Shukla Tritiya, considered auspicious for new beginnings and buying gold.",
    "basava-jayanti": "Birth anniversary of Basavanna, the 12th-century Kannada saint and reformer, kept on Akshaya Tritiya.",
    "guru-purnima": "Ashadha Purnima, honouring one’s teachers and Veda Vyasa.",
    "nagara-panchami": "Shravana Shukla Panchami, when families offer milk to the serpent deity (Naga) at anthills or temples.",
    "varamahalakshmi-vrata": "Friday before Shravana Purnima, when married women worship Goddess Varamahalakshmi.",
    "krishna-janmashtami": "Birth of Sri Krishna on Shravana Krishna Ashtami (amanta), also called Gokulashtami.",
    "gowri-habba": "Swarna Gowri Vrata on Bhadrapada Shukla Tritiya, the day before Ganesha Chaturthi, when women worship Goddess Gowri.",
    "ganesha-chaturthi": "Bhadrapada Shukla Chaturthi, the festival of Lord Ganesha, with puja at midday.",
    "mahalaya-amavasya": "The new moon that ends Pitru Paksha, when families offer tarpana to their ancestors.",
    "vijayadashami": "Ashwayuja Shukla Dashami, the tenth day of Navaratri, famous for the Mysuru Dasara procession.",
    "naraka-chaturdashi": "Ashwayuja Krishna Chaturdashi, the first day of Deepavali, with an oil bath before sunrise.",
    "deepavali": "Ashwayuja Amavasya. Lakshmi Puja is performed in the evening (pradosha).",
    "bali-padyami": "Kartika Shukla Pratipada, the day after Deepavali Amavasya, honouring King Bali.",
    "tulasi-habba": "Kartika Shukla Dwadashi (Utthana Dwadashi), when the tulasi plant is worshipped and married to Krishna.",
    "karthika-purnima": "Full moon of Kartika, a major day for lamps and Shiva worship.",
    "hanuman-jayanti": "In Karnataka, Hanuman Jayanti (Hanumad Vrata) is kept on Margashira Shukla Trayodashi.",
    "makara-sankranti": "The Sun enters Makara (Capricorn). Families share ellu-bella (sesame and jaggery) and sugarcane.",
    "ratha-saptami": "Magha Shukla Saptami, the birthday of Surya.",
    "maha-shivaratri": "Magha Krishna Chaturdashi (amanta), the great night of Shiva, observed at midnight.",
    "holika-dahan": "Phalguna Purnima evening bonfire, called Kamana Habba in Karnataka; Holi colours follow the next day.",
    "holi": "Festival of colours, the day after the Holi bonfire.",
}
MAJOR = ["makara-sankranti", "ugadi", "sri-rama-navami", "vinayaka-chavithi", "vijayadashami",
         "deepavali", "maha-shivaratri", "krishna-janmashtami", "varalakshmi-vratam", "holi",
         "bhogi", "kanuma", "akshaya-tritiya", "hanuman-jayanti", "guru-purnima", "naraka-chaturdashi",
         "nagula-chavithi", "karthika-purnima", "vasant-panchami", "ratha-saptami", "holika-dahan"]

TA_INFO = {
    "bhogi": "Last day of Margazhi, when old things are burnt in the Bhogi fire to welcome Thai.",
    "thai-pongal": "Thai 1, the harvest festival. Pongal is cooked in a new pot and offered to the Sun.",
    "mattu-pongal": "Thai 2, honouring cattle.",
    "kaanum-pongal": "Thai 3, a day for visiting family and outings.",
    "thai-poosam": "The Pushya (Poosam) star in Thai, sacred to Lord Murugan, with kavadi offerings.",
    "masi-magam": "The Magha (Magam) star in Masi, with temple deities taken for a holy dip.",
    "maha-shivaratri": "Magha Krishna Chaturdashi (amanta), the great night of Shiva, observed at midnight.",
    "panguni-uthiram": "The Uttara Phalguni (Uthiram) star in Panguni, the day of divine weddings such as Murugan and Deivanai.",
    "tamil-puthandu": "Chithirai 1, the Tamil New Year, the first day after the Sun enters Mesha.",
    "sri-rama-navami": "Birth of Sri Rama on Chaitra Shukla Navami, observed at midday.",
    "chithra-pournami": "The full moon of Chithirai, sacred to Chitragupta.",
    "akshaya-tritiya": "Vaishakha Shukla Tritiya, considered auspicious for new beginnings and buying gold.",
    "vaikasi-visakam": "The Vishakha (Visakam) star in Vaikasi, the birth star of Lord Murugan.",
    "aadi-perukku": "Aadi 18, when rivers are thanked for the monsoon floods.",
    "aadi-amavasai": "The new moon of Aadi, an important day for offerings to ancestors.",
    "varalakshmi-vratam": "Friday before Shravana Purnima, when married women worship Goddess Varalakshmi.",
    "krishna-jayanthi": "Birth of Sri Krishna on Shravana Krishna Ashtami (amanta), also called Gokulashtami.",
    "vinayagar-chathurthi": "Bhadrapada Shukla Chaturthi, the festival of Lord Vinayagar, with puja at midday.",
    "mahalaya-amavasai": "The new moon that ends Pitru Paksha, when families offer tarpanam to their ancestors.",
    "saraswati-puja": "Navami of Navaratri, when books and tools are worshipped (Ayudha Puja).",
    "vijayadashami": "Dashami after Navaratri, a day to begin learning (Vidyarambham).",
    "deepavali": "In Tamil Nadu, Deepavali is Naraka Chaturdashi, with an oil bath before sunrise.",
    "skanda-sashti": "Kartika Shukla Shashthi, the day of Soorasamharam, when Murugan defeats Surapadman.",
    "karthigai-deepam": "The Krittika (Karthigai) star in Karthigai, when rows of lamps are lit at dusk.",
    "vaikunta-ekadashi": "The Shukla Ekadashi in Margazhi, when the Vaikunta Dwaram (gate of heaven) is opened in Vishnu temples.",
    "arudra-darisanam": "The Ardra (Thiruvathirai) star in Margazhi, celebrating Nataraja's cosmic dance.",
    "hanumath-jayanthi": "In Tamil Nadu, Hanumath Jayanthi is kept on the new moon of Margazhi.",
}
ML_INFO = {
    "makaravilakku": "Makaram 1, when the Sun enters Makara and the Makarajyothi is seen at Sabarimala.",
    "attukal-pongala": "The Pooram star in Kumbham, when women cook pongala for the goddess at Attukal.",
    "maha-shivaratri": "Magha Krishna Chaturdashi (amanta), the great night of Shiva, observed at midnight.",
    "vishu": "Medam 1, the Kerala New Year, beginning with the Vishukkani at dawn and Vishu kaineetam.",
    "karkidaka-vavu": "The new moon of Karkidakam, when families offer vavu bali to their ancestors.",
    "chingam-1": "Chingam 1, the first day of the Malayalam (Kollam) year.",
    "atham": "The Atham (Hasta) star in Chingam, when the ten days of Onam begin and the first pookalam is laid.",
    "uthradam": "The day before Thiruvonam, the first Onam, when families shop and prepare.",
    "onam": "The Thiruvonam (Shravana) star in Chingam, the main day of Onam, with the Onam sadya.",
    "ashtami-rohini": "Sree Krishna Jayanthi in Kerala: the Rohini star in the Krishna paksha of Chingam.",
    "vinayaka-chathurthi": "Bhadrapada Shukla Chaturthi, the festival of Lord Ganesha.",
    "mahanavami": "Navami of Navaratri, when books and tools are kept for puja (Ayudha Puja).",
    "vijayadashami": "Dashami after Navaratri, when children are initiated into letters (Vidyarambham).",
    "deepavali": "In Kerala, Deepavali is kept on Naraka Chaturdashi.",
    "thiruvathira": "The Thiruvathira (Ardra) star in Dhanu, when women fast and dance Thiruvathirakali for Shiva.",
}
HI_INFO = {
    "lohri": "The bonfire festival of Punjab, the evening before Makar Sankranti.",
    "makar-sankranti": "The Sun enters Makara (Capricorn). A day for til-gud, kite flying and holy dips.",
    "vasant-panchami": "Magha Shukla Panchami, the day of Saraswati Puja and the start of spring.",
    "maha-shivaratri": "Phalguna Krishna Chaturdashi (purnimanta), the great night of Shiva, observed at midnight.",
    "holika-dahan": "The Phalguna Purnima bonfire, lit in the evening once Bhadra has passed.",
    "holi": "Festival of colours, the day after Holika Dahan.",
    "chaitra-navratri": "Chaitra Shukla Pratipada: Ghatasthapana for Chaitra Navratri and the start of the Vikram Samvat year.",
    "ram-navami": "Birth of Sri Ram on Chaitra Shukla Navami, observed at midday.",
    "hanuman-jayanti": "Birth of Hanuman, kept in North India on Chaitra Purnima.",
    "akshaya-tritiya": "Vaishakha Shukla Tritiya, considered auspicious for new beginnings and buying gold.",
    "vat-savitri": "Jyeshtha Amavasya (purnimanta), when married women worship the banyan tree for their husbands' long life.",
    "guru-purnima": "Ashadha Purnima, honouring one's teachers and Veda Vyasa.",
    "hariyali-teej": "Shravana Shukla Tritiya, a monsoon festival for married women, with swings and green bangles.",
    "nag-panchami": "Shravana Shukla Panchami, when snakes are worshipped with milk.",
    "raksha-bandhan": "Shravana Purnima, when sisters tie rakhi on their brothers' wrists, in the afternoon and outside Bhadra.",
    "krishna-janmashtami": "Birth of Sri Krishna at midnight on Bhadrapada Krishna Ashtami (purnimanta).",
    "hartalika-teej": "Bhadrapada Shukla Tritiya, a fast kept by women for Shiva and Parvati.",
    "ganesh-chaturthi": "Bhadrapada Shukla Chaturthi, the festival of Lord Ganesha, with puja at midday.",
    "anant-chaturdashi": "Bhadrapada Shukla Chaturdashi, the day Ganesh idols are immersed.",
    "sharad-navratri": "Ashwin Shukla Pratipada, Ghatasthapana and the first of the nine nights of the Goddess.",
    "durga-ashtami": "Ashwin Shukla Ashtami, the eighth day of Navratri, with kanya puja.",
    "dussehra": "Ashwin Shukla Dashami, celebrating Ram's victory over Ravan, observed in the afternoon.",
    "sharad-purnima": "Ashwin Purnima, when kheer is left out in the moonlight.",
    "karwa-chauth": "Kartik Krishna Chaturthi (purnimanta), a fast kept by married women until moonrise.",
    "dhanteras": "Kartik Krishna Trayodashi, the first day of Diwali, for buying gold and utensils.",
    "choti-diwali": "Kartik Krishna Chaturdashi, the day before Lakshmi Puja.",
    "diwali": "Kartik Amavasya. Lakshmi Puja is performed in the evening (pradosha).",
    "govardhan-puja": "Kartik Shukla Pratipada, the day after Diwali, with the Annakut offering.",
    "bhai-dooj": "Kartik Shukla Dwitiya, when sisters pray for their brothers.",
    "chhath-puja": "Kartik Shukla Shashthi, when evening offerings are made to the setting Sun.",
    "dev-deepawali": "Kartik Purnima, celebrated with lamps, famously on the ghats of Varanasi.",
}
GU_INFO = {
    "uttarayan": "The Sun enters Makara (Capricorn), Gujarat's kite festival.",
    "vasi-uttarayan": "The day after Uttarayan, when the kite flying goes on.",
    "vasant-panchami": "Maha Sud Pancham, the day of Saraswati Puja and the start of spring.",
    "maha-shivaratri": "Maha Vad Chaudas, the great night of Shiva, observed at midnight.",
    "holika-dahan": "The Fagan Purnima bonfire, lit in the evening once Bhadra has passed.",
    "holi": "Dhuleti, the festival of colours, the day after the Holi bonfire.",
    "ram-navami": "Birth of Sri Ram on Chaitra Sud Nom, observed at midday.",
    "hanuman-jayanti": "Birth of Hanuman, kept on Chaitra Purnima.",
    "akshaya-tritiya": "Vaishakh Sud Trij, considered auspicious for new beginnings and buying gold.",
    "guru-purnima": "Ashadh Purnima, honouring one's teachers and Veda Vyasa.",
    "raksha-bandhan": "Shravan Purnima, when sisters tie rakhi, in the afternoon and outside Bhadra.",
    "janmashtami": "Birth of Sri Krishna at midnight on Shravan Vad Atham.",
    "ganesh-chaturthi": "Bhadarvo Sud Choth, the festival of Lord Ganesha.",
    "navratri": "Aso Sud Padvo, the first of the nine nights of garba.",
    "dussehra": "Aso Sud Dasham, celebrating Ram's victory over Ravan.",
    "sharad-purnima": "Aso Purnima, celebrated with garba and dudh-pauva under the moon.",
    "dhanteras": "Aso Vad Teras, the first day of Diwali, for Lakshmi puja and buying gold.",
    "kali-chaudas": "Aso Vad Chaudas, when Kali and Hanuman are worshipped at night.",
    "diwali": "Aso Amas, the last day of the Vikram Samvat year, with Chopda Puja in the evening.",
    "bestu-varas": "Kartak Sud Padvo, the Gujarati New Year: the first day of the new Vikram Samvat.",
    "bhai-bij": "Kartak Sud Bij, when sisters pray for their brothers.",
    "labh-pancham": "Kartak Sud Pancham, when shops and businesses reopen after Diwali.",
    "dev-diwali": "Kartak Purnima, the Diwali of the gods, celebrated with lamps.",
}
# English pages use amanta month names (the dark fortnight is named for the month before the new moon)
EN_INFO = dict({k: v for k, v in HI_INFO.items() if "purnimanta" not in v},
    **{"ugadi-gudi-padwa": "Chaitra Shukla Pratipada, the lunar New Year: Ugadi in Andhra Pradesh, Telangana and Karnataka, Gudi Padwa in Maharashtra, and the start of Chaitra Navratri.",
       "makar-sankranti": "The Sun enters Makara (Capricorn): Makar Sankranti across India, Pongal in Tamil Nadu and Uttarayan in Gujarat.",
       "maha-shivaratri": "Magha Krishna Chaturdashi (amanta), the great night of Shiva, observed at midnight.",
       "krishna-janmashtami": "Birth of Sri Krishna on Shravana Krishna Ashtami (amanta; Bhadrapada in North India).",
       "karwa-chauth": "Ashwin Krishna Chaturthi (amanta; Kartik in North India), a fast kept by married women until moonrise.",
       "dhanteras": "Ashwin Krishna Trayodashi (amanta; Kartik in North India), the first day of Diwali, for buying gold and utensils.",
       "naraka-chaturdashi": "The day before Lakshmi Puja: Choti Diwali in the North, and the main Deepavali day with an oil bath before sunrise in the South.",
       "diwali": "The new moon ending Ashwin (amanta; Kartik in North India). Lakshmi Puja is performed in the evening (pradosha).",
       "navratri": "Ashwin Shukla Pratipada, Ghatasthapana and the first of the nine nights of the Goddess.",
       "kartik-purnima": "Full moon of Kartik, a major day for lamps: Dev Deepawali in Varanasi and Karthika Purnima in the South.",
       "holi": "Festival of colours, the day after Holika Dahan.",
       "hanuman-jayanti": "Birth of Hanuman, kept in most of India on Chaitra Purnima (Telugu and Tamil families keep other dates)."})
INFO = {"en": EN_INFO, "te": FESTIVAL_INFO, "kn": KN_INFO, "ta": TA_INFO, "ml": ML_INFO, "hi": HI_INFO, "gu": GU_INFO}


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
    env.filters["nextday"] = lambda s: (date.fromisoformat(s) + timedelta(days=1)).strftime("%b ") + str((date.fromisoformat(s) + timedelta(days=1)).day)
    env.filters["mon"] = lambda s: date.fromisoformat(s).strftime("%b")
    env.filters["dnum"] = lambda s: date.fromisoformat(s).day
    env.filters["wd3"] = lambda s: date.fromisoformat(s).strftime("%a")
    env.filters["monthyear"] = lambda s: date.fromisoformat(s).strftime("%B %Y")
    env.filters["lagnas"] = lagna_rows
    env.filters["periods"] = day_periods
    # keep "10:06 AM" and "Dec 23" on one line in narrow table cells (app.js solid)
    env.filters["solid"] = lambda t: re.sub(r" (?=[AP]M|\d+$)", "\u00a0", t)
    env.filters["masam"] = lambda te, L: masam(L, te)
    # English pages carry the same name in both slots: show the second one only when it says something new
    env.filters["other"] = lambda en, te: "" if en == te else en
    env.filters["india"] = india_line
    env.filters["india_differs"] = lambda e, india: "" if india_line(e, india).startswith("Same") else india_line(e, india)
    env.filters["long"] = lambda s: date.fromisoformat(s).strftime("%A, %B ") + str(date.fromisoformat(s).day) + date.fromisoformat(s).strftime(", %Y")
    # cache-busting version for style.css, app.js and track.js: a browser holding an older copy would pair it with new HTML
    v = hashlib.sha1(b"".join((ROOT / "static" / n).read_bytes() for n in ("style.css", "app.js", "track.js", "share.js", "muhurat.js", "star-birthday.js", "navagraha/navagraha.css", "cards/cards.js"))).hexdigest()[:8]
    kundli_files = sorted((ROOT / "static" / "kundli").iterdir())
    kundli_v = hashlib.sha1(b"".join(p.read_bytes() for p in kundli_files)).hexdigest()[:8]
    shared = dict(v=v, root=BASE_PATH, base_url=BASE_URL, year=YEAR, langs=list(LANGS.values()),
                  cities=CITIES, zones=grouped(CITIES), today=date.today().isoformat(),
                  month_now=f"{date.today().month:02d}" if date.today().year == YEAR else "01",
                  ads_client=os.environ.get("ADS_CLIENT", ADS_CLIENT),
                  ad_units=dict(kv.split("=", 1) for kv in os.environ.get("ADS_UNITS", ADS_UNITS).split(",") if "=" in kv),
                  ga_id=os.environ.get("GA_ID", GA_ID), cf_beacon=os.environ.get("CF_BEACON", CF_BEACON))

    def write(rel: str, html: str) -> None:
        p = OUT / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(html, encoding="utf-8")

    # pages are rendered at the end, once every language's page list is known (for the language switcher)
    jobs: list[tuple] = []
    made: dict[str, set] = {code: set() for code in LANGS}

    def page(L: dict, rel: str, tpl: str, **ctx) -> None:
        if ctx.get("shared_page"):
            full = rel  # at the root whatever language it links to
        else:
            full = (L["prefix"].strip("/") + "/" + rel).lstrip("/")
            made[L["code"]].add(rel)
        jobs.append((L, rel, full, tpl, ctx))

    n_days = (END - START).days + 1
    sk = cer.sky(START, END)

    def city_work(c):
        """One city's days, its festivals in every language and its muhurat dates."""
        days = [compute_day(c, START + timedelta(n)) for n in range(n_days)]
        for d in days:
            d.update(timings(d, c))
        return days, {code: all_events(days, c.tz, L) for code, L in LANGS.items()}, city_muhurats(c, days, sk)

    def ref_work(k):
        c = REF_CITIES[k]
        days = [compute_day(c, START + timedelta(n)) for n in range(n_days)]
        return days, {code: all_events(days, c.tz, L) for code, L in LANGS.items() if L["ref_city"] == k}

    city_days, city_events, muhurats = ({c.slug: x for c, x in zip(CITIES, col)} for col in zip(*spread(city_work, CITIES)))
    ref_days, ref_events = (dict(zip(REF_CITIES, col)) for col in zip(*spread(ref_work, list(REF_CITIES))))
    zone_members: dict[str, list] = {}
    for c in CITIES:
        zone_members.setdefault(split_zone(c), []).append(c)
    te_facts, en_events = {}, {}
    temples = tp.load()
    shared["temple_cities"] = set(temples)
    priests_csv = pr.read(PRIESTS_CSV) if PRIESTS_FORM else b""
    priests = pr.load(priests_csv)
    city_priests = pr.by_city(priests)
    shared.update(priests_on=bool(PRIESTS_FORM), priests_form=PRIESTS_FORM, city_priests=city_priests,
                  online_priests=[p for p in priests if p["online"]])
    shani = {c.slug: ng.shani_trayodashi(city_days[c.slug], START) for c in CITIES}
    for L in LANGS.values():
        build_language(L, page, write, city_days, {slug: ev[L["code"]] for slug, ev in city_events.items()},
                       ref_events[L["ref_city"]][L["code"]], zone_members, te_facts, en_events, temples, muhurats)
        page(L, "birth-chart.html", "birth_chart.html", **kundli.context(
            L, CITIES, f"{BASE_PATH}/kundli/", f"{BASE_URL}{BASE_PATH}{L['prefix']}/birth-chart.html", kundli_v))
        page(L, "navagraha.html", "navagraha.html", **ng.context(L), city_rows={c.slug: [c.name, c.tz] for c in CITIES}, shani=shani,
             shani_india=ng.shani_trayodashi(ref_days["hyderabad"], START))

    # star birthdays: one page in the languages whose families keep them by star and solar month, and one small file per city
    runs = sd.passages(ref_days["kochi"][0]["_jd"]["sr"] - 40, ref_days["kochi"][-1]["_jd"]["sr_next"])
    india = {cal: [m[:2] for m in sd.star_dates(ref_days[r], runs, cal)] for cal, r in (("ml", "kochi"), ("ta", "chennai"))}
    for c in CITIES:
        write(f"{c.slug}/star-days.json", json.dumps(dict(
            start=START.isoformat(), india=india, **{cal: sd.star_dates(city_days[c.slug], runs, cal) for cal in sd.RULES}),
            separators=(",", ":")))
    for code in ("en", "ml", "ta"):
        page(LANGS[code], "star-birthday.html", "star_birthday.html", stars=[sd.star_name(n) for n in range(27)],
             months_ml=LANGS["ml"]["month_en"], months_ta=LANGS["ta"]["month_en"], when=sd.WHEN,
             own_en={"ml": sd.ML_EN, "ta": sd.TA_EN}.get(code),
             city_rows={c.slug: [c.name, c.tz] for c in CITIES})

    # birthdays by tithi, in every language: the visitor's browser works out the birth tithi (kundli/src/birthday.js)
    lunar = td.tithis(ref_days["kochi"][0]["_jd"]["sr"] - 3, ref_days["kochi"][-1]["_jd"]["sr_next"])
    for c in CITIES:
        write(f"{c.slug}/tithi-days.json", json.dumps(
            dict(start=START.isoformat(), days=td.tithi_dates(city_days[c.slug], lunar)), separators=(",", ":")))
    bd_v = hashlib.sha1((ROOT / "static" / "birthday" / "main.js").read_bytes()).hexdigest()[:8]
    for L in LANGS.values():
        ref = REF_CITIES[L["ref_city"]]
        page(L, "hindu-birthday.html", "hindu_birthday.html", kc_v=kundli_v, bd_v=bd_v, bd=dict(
            code=L["code"], root=BASE_PATH, places=f"{BASE_PATH}/kundli/places.json?v={kundli_v}", year=YEAR,
            url=f"{BASE_URL}{BASE_PATH}{L['prefix']}/hindu-birthday.html", india=ref.name,
            indiaDays=td.tithi_dates(ref_days[L["ref_city"]], lunar), purnimanta=bool(L.get("purnimanta")),
            months=L["month"] if L["calendar"] == "lunar" and L["code"] != "en" else None, monthsEn=MONTH_EN,
            tithi=L["tithi"], tithiEn=TITHI_EN, purnima=L["purnima"], amavasya=L["amavasya"], pk=L["pk"], adhika=L["adhika"],
            stars=[sd.star_name(n) for n in range(27)] if L["code"] == "en" else
                  [f"{own} ({n})" for own, n in zip(L["nakshatra"], {"ml": sd.ML_EN, "ta": sd.TA_EN}.get(L["code"], NAK_EN))],
            starCals={"en": ["ml", "ta"], "ml": ["ml"], "ta": ["ta"]}.get(L["code"], []),
            cities={c.slug: [c.name, c.tz] for c in CITIES}))

    # shared pages, written once at the root. A guide opens in the calendar it is about: Telugu unless guides.py says otherwise.
    EN = LANGS["en"]
    facts, guides = dict(te_facts["facts"], pongal=te_facts["pongal"], uttarayan=te_facts["uttarayan"]), te_facts["guides"]
    for gd in guides:
        page(LANGS[gd.get("lang", "te")], f"guides/{gd['slug']}.html", f"guides/{gd['tpl']}.html", guide=gd, guides=guides, f=facts, shared_page=True,
             syllables=syllables.table(), dives=meanings.DIVES, icons=meanings.ICONS)
    page(EN, "guides/index.html", "guides_index.html", guides=guides, shared_page=True)
    page(EN, "greeting-cards.html", "greeting_cards.html", shared_page=True, fonts=["Anek Latin"] + sorted(set(greetings.FONTS.values()) - {"Fraunces"}),
         cards_json=json.dumps(greetings.data(), ensure_ascii=False))
    page(EN, "about.html", "about.html", f=facts, shared_page=True)
    page(EN, "widget.html", "widget.html", shared_page=True,
         city_opts=json.dumps([[c.slug, c.name] for c in CITIES], ensure_ascii=False),
         lang_opts=json.dumps([[o["code"], o["en"] if o["code"] != "en" else "English (all-India)", o["prefix"]]
                               for o in LANGS.values()], ensure_ascii=False))
    page(EN, "methodology.html", "methodology.html", f=facts, shared_page=True)
    for name in ("contact", "terms", "privacy", "404"):
        page(EN, f"{name}.html", f"{name}.html", shared_page=True)
    if PRIESTS_FORM:
        # .github/workflows/priests.yml compares this with the sheet every day and rebuilds the site when they differ
        write("priests-source.json", json.dumps({"csv": PRIESTS_CSV, "sha1": hashlib.sha1(priests_csv).hexdigest()}))
        listed = [c for c in CITIES if c.slug in city_priests]
        page(EN, "priests.html", "priests.html", priests=priests, shared_page=True,
             priest_zones=grouped(CITIES if shared["online_priests"] else listed), priest_langs=sorted({x for p in priests for x in p["languages"]}))
        for city in listed:
            page(EN, f"{city.slug}/priests.html", "priests.html", city=city, priests=city_priests[city.slug])
    # temple events per city, refreshed weekly by .github/workflows/temple-events.yml (English, written once)
    today = date.today().isoformat()
    week_end = (date.today() + timedelta(days=6)).isoformat()
    for city in CITIES:
        t = temples.get(city.slug)
        if not t:
            continue
        write(f"{city.slug}/temples.json", json.dumps(tp.home_data(t), ensure_ascii=False, separators=(",", ":")))
        obs = [e for e in en_events[city.slug] if today <= e["date"] <= week_end and e["kind"] != "vrat"]
        page(EN, f"{city.slug}/temples.html", "temples.html", city=city, t=t, week=tp.by_day(t["week"]),
             later=tp.by_day(t["later"]), obs=obs,
             ld=json.dumps(tp.event_ld(city, t["week"] + t["later"]), ensure_ascii=False).replace("</", "<\\/"))

    live = {full for _, _, full, *_ in jobs}
    kept = kept_addresses(made["te"], live)

    def render(job):
        """Write one page; gives its address for the sitemap."""
        L, rel, full, tpl, ctx = job
        base = BASE_PATH + L["prefix"]
        if ctx.get("shared_page"):
            alt = {code: LANGS[code]["prefix"] + "/" for code in LANGS}
        else:
            alt = {code: LANGS[code]["prefix"] + "/" + (rel if rel in made[code] else "") for code in LANGS}
        alt = {code: BASE_PATH + a.replace("index.html", "") for code, a in alt.items()}
        # search engines: which address holds this page in each language, English when none fits
        hreflang = {} if ctx.get("shared_page") else {code: alt[code] for code in LANGS if rel in made[code]}
        if "te" in hreflang and rel in kept:
            hreflang["te"] = f"{BASE_PATH}/{rel}"
        keep = L["code"] == "te" and rel in kept and not ctx.get("shared_page")
        canonical = f"{BASE_URL}{BASE_PATH}/{rel if keep else full}".replace("index.html", "")
        # the city menu keeps the visitor on the same kind of page; cities without one open their main page
        same_page = rel.split("/", 1)[1].replace("index.html", "") if ctx.get("city") else ""
        no_same_page = {c.slug for c in CITIES if f"{c.slug}/{same_page}" not in made[L["code"]]} if same_page else set()
        g = dict(shared, L=L, lj=json.dumps(client_labels(L), ensure_ascii=False), base=base,
                 site=SITE,
                 pk=L["pk"], samvatsara=samvatsara_for(YEAR), alt=alt, hreflang=hreflang, same_page=same_page,
                 no_same_page=no_same_page, mu=mu_config(L["code"]))
        html = env.get_template(tpl).render(**g, canonical=canonical, **ctx)
        write(full, html)
        if keep:
            write(rel, html)
        return None if full.startswith("404") else canonical

    urls = [u for u in spread(render, jobs, chunk=40) if u]

    write_redirects(write, made, live | kept)

    shutil.copy(ROOT / "static" / "style.css", OUT / "style.css")
    shutil.copy(ROOT / "static" / "app.js", OUT / "app.js")
    shutil.copy(ROOT / "static" / "track.js", OUT / "track.js")
    shutil.copy(ROOT / "static" / "share.js", OUT / "share.js")
    shutil.copy(ROOT / "static" / "muhurat.js", OUT / "muhurat.js")
    shutil.copy(ROOT / "static" / "star-birthday.js", OUT / "star-birthday.js")
    shutil.copytree(ROOT / "static" / "icons", OUT / "icons")
    shutil.copytree(ROOT / "static" / "kundli", OUT / "kundli")
    shutil.copytree(ROOT / "static" / "navagraha", OUT / "navagraha")
    shutil.copytree(ROOT / "static" / "cards", OUT / "cards")
    shutil.copytree(ROOT / "static" / "birthday", OUT / "birthday")
    shutil.copy(ROOT / "static" / "favicon.ico", OUT / "favicon.ico")
    shutil.copy(ROOT / "static" / "sw.js", OUT / "sw.js")
    shutil.copy(ROOT / "static" / "widget.js", OUT / "widget.js")
    write("manifest.webmanifest", json.dumps({
        "name": SITE, "short_name": SITE, "lang": "en",
        "description": "Today's tithi, nakshatra and rahu kalam for your city outside India.",
        "start_url": f"{BASE_PATH}/?utm_source=homescreen", "scope": f"{BASE_PATH}/", "display": "standalone",
        "related_applications": [{"platform": "webapp", "url": f"{BASE_URL}{BASE_PATH}/manifest.webmanifest"}],
        "background_color": "#f4c247", "theme_color": "#f4c247",
        "icons": [{"src": f"{BASE_PATH}/icons/nri-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": f"{BASE_PATH}/icons/nri-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}]},
        ensure_ascii=False, indent=1))
    if INDEXNOW_KEY:
        write(f"{INDEXNOW_KEY}.txt", INDEXNOW_KEY)
    pub = os.environ.get("ADS_CLIENT", ADS_CLIENT)
    if pub:
        write("ads.txt", f"google.com, {pub.removeprefix('ca-')}, DIRECT, f08c47fec0942fa0\n")
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}{BASE_PATH}/sitemap.xml\n")
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    write(".nojekyll", "")
    print(f"Built {len(urls)} pages into {OUT}")


_task: tuple = ()


def _run(k: int):
    work, items = _task
    return work(items[k])


def spread(work, items: list, chunk: int = 1) -> list:
    """[work(x) for x in items], shared between the processor's cores. The workers are forks of this process, so they
    see everything it has built so far; only what work() returns is sent back."""
    global _task
    cores = os.cpu_count() or 1
    if cores == 1 or "fork" not in multiprocessing.get_all_start_methods():
        return [work(x) for x in items]
    _task = (work, items)
    with ProcessPoolExecutor(cores, mp_context=multiprocessing.get_context("fork")) as pool:
        return list(pool.map(_run, range(len(items)), chunksize=chunk))


def city_muhurats(c, days: list[dict], sk: dict) -> dict:
    """A city's muhurat dates from today on, with weddings by solar month and by lunar month (engine/ceremonies.py)."""
    today = date.today().isoformat()
    every = {k: cer.by_calendar(rows, c.tz, today) for k, rows in cer.dates(c, days, sk).items()}
    lunar = cer.dates(c, days, sk, cer.LUNAR_WEDDING_LANGS[0])["wedding"]
    return {"all": every, "lunar": dict(every, wedding=cer.by_calendar(lunar, c.tz, today)),
            "moudhyam": cer.moudhyam(sk, c.tz, date.today(), END)}


def kept_addresses(telugu: set, live: set) -> set:
    """Telugu festival pages that Google already shows at their old root address. Until KEEP_OLD_UNTIL the full page stays
    there and is the canonical one (sitemap, hreflang), with the same page under /telugu/. The first build after that date
    turns the old address into a forwarding page like the others."""
    if date.today() > KEEP_OLD_UNTIL:
        return set()
    return {rel for rel in (f"festivals/{slug}-{YEAR}.html" for slug in KEEP_OLD) if rel in telugu and rel not in live}


def write_redirects(write, made: dict, live: set) -> None:
    """Keep the addresses from before English became the default (December 2026) working: English pages lived under
    /english/ and Telugu pages at the root. GitHub Pages cannot send a 301, so each old address gets a small page that
    forwards at once and names the new address as canonical, which search engines treat as a permanent move.
    Telugu addresses that English also uses (such as /dallas-tx/) now show the English page."""
    moves = [(f"english/{rel}", rel) for rel in made["en"]]
    moves += [(rel, f"telugu/{rel}") for rel in made["te"] if rel not in live and f"telugu/{rel}" in live]
    for old, new in moves:
        path = f"{BASE_PATH}/{new}".replace("index.html", "")
        write(old, f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>This page has moved</title>'
                   f'<link rel="canonical" href="{BASE_URL}{path}">'
                   f'<script>location.replace("{path}"+location.search+location.hash)</script>'
                   f'<meta http-equiv="refresh" content="0;url={path}"></head>'
                   f'<body><p>This page has moved to <a href="{path}">{BASE_URL}{path}</a>.</p></body></html>')
    # calendar apps do not follow such pages, so subscribed .ics files stay at their old addresses in full
    for city in CITIES:
        for name in (f"telugu-calendar-{YEAR}.ics", "telugu-calendar.ics"):
            shutil.copy(OUT / "telugu" / city.slug / name, OUT / city.slug / name)
        for name in (f"hindu-calendar-{YEAR}.ics", "hindu-calendar.ics", "ekadashi.ics"):
            shutil.copy(OUT / city.slug / name, OUT / "english" / city.slug / name)


def write_widget_data(write, L, city, public, events) -> None:
    """Small month files for the embeddable widget (static/widget.js): widget/{lang}/{city}/{YYYY-MM}.json.
    Month files instead of one file per city keep each fetch to a few kilobytes and never go stale between builds."""
    fest = sorted((e["date"], e["en"], e["te"]) for e in events if e["kind"] == "festival")
    url = f"{BASE_URL}{BASE_PATH}{L['prefix']}/{city.slug}/"
    months: dict[str, list] = {}
    for r in public:
        t, n = r["tithi"][0], r["nakshatra"][0]
        months.setdefault(r["date"][:7], []).append([
            r["date"], t["te"], t["en"], t["end"], n["te"], n["en"], n["end"], r["sunrise"], r["sunset"], r["rahu"],
            [[e["en"], e["te"]] for e in r["events"] if e["kind"] == "festival"]])
    for ym, days in months.items():
        nxt = [list(f) for f in fest if f[0] > days[-1][0]][:3]
        write(f"widget/{L['code']}/{city.slug}/{ym}.json", json.dumps(
            {"c": city.name, "z": city.tz, "u": url, "l": L["en"], "d": days, "n": nxt},
            ensure_ascii=False, separators=(",", ":")))


def build_language(L, page, write, city_days, city_events, ref_events, zone_members, te_facts, en_events, temples, muhurats) -> None:
    """Every city, festival and calendar page of one language."""
    base = BASE_PATH + L["prefix"]
    pre = L["prefix"].strip("/")
    pre = pre + "/" if pre else ""
    major = MAJOR if L["code"] == "te" else [f[0] for f in L["festivals"]] + [f["slug"] for f in L.get("solar", [])] + (
        [L["varalakshmi"][0]] if L.get("varalakshmi") else []) + (["holi"] if L.get("holi") else []) + [
        x[0] for x in L["sankranti"]] + [x[0] for x in L["day_before"].values()]
    info = INFO[L["code"]]
    mu = mu_config(L["code"])
    C = dict(base=base, major=major, L=L)
    by_festival: dict[str, list] = {}
    if L["code"] == "en":
        en_events.update(city_events)
    ref = REF_CITIES[L["ref_city"]]
    zone_splits = {z: ins.city_splits(cs, city_events, YEAR) for z, cs in zone_members.items()}
    week_city, ugadi = CITIES[0], f"{YEAR}-04-01"
    for city in CITIES:
        days, events = city_days[city.slug], city_events[city.slug]
        ev_by_date: dict[str, list] = {}
        for e in events:
            ev_by_date.setdefault(e["date"], []).append(e)
            if e["kind"] == "festival" and e["date"].startswith(str(YEAR)):
                by_festival.setdefault(e["slug"], []).append((city, e))

        public = []
        sm = solar_months(days, L["solar_cut"]) if L["calendar"] == "solar" else [None] * len(days)
        for d, smd in zip(days, sm):
            r = localize_day(d, L, smd)
            r["events"] = [dict({"en": e["en"], "te": e["te"], "kind": e["kind"]},
                                **({"page": f"{e['slug']}-{YEAR}"} if e["kind"] == "festival" and e["slug"] in major
                                   and e["date"].startswith(str(YEAR)) else {}),
                                **({"pa": [e["parana"][k] for k in ("from", "to", "early", "later")]} if e.get("parana") else {}))
                           for e in ev_by_date.get(d["date"], [])]
            if mu:  # sunrise, sunset and next sunrise, for Choghadiya or Nalla Neram in the browser
                r["sm"] = sun_epochs(d)
            public.append(r)
        write(f"{pre}{city.slug}/data.json", json.dumps(public, ensure_ascii=False, separators=(",", ":")))
        write_widget_data(write, L, city, public, events)

        year_days = [r for r in public if r["date"].startswith(str(YEAR))]
        if city is CITIES[0]:
            t = date.today().isoformat()
            start = next((k for k, r in enumerate(public) if r["date"] == t), 0)
            home_sample = public[start]
            home_ahead = ahead(C, public, start, city)
            home_up = [linked(C, e, city) for e in events if e["kind"] != "vrat" and e["date"] >= public[start]["date"]][:4]
            ugadi = next((e["date"] for e in events if e["slug"] == L.get("new_year", ("ugadi",))[0]
                          and e["date"].startswith(str(YEAR))), ugadi)
        sample = next((r for r in public if r["date"] == date.today().isoformat()), year_days[0])
        city_ahead = ahead(C, public, public.index(sample), city)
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
        page(L, f"{city.slug}/index.html", "city.html", city=city, sample=sample,
             x=city_ahead, sun=ins.sun_stats(city, days, YEAR), dst=ins.dst_moves(city.tz, YEAR), own_splits=own,
             zone=split_zone(city), zone_size=len(zone_members[split_zone(city)]),
             india=ins.india_diff(events, ref_events, YEAR), ref=ref, temples=temples.get(city.slug),
             upcoming=[linked(C, e, city) for e in events if e["kind"] != "vrat" and e["date"] >= date.today().isoformat()][:8])
        # tomorrow's leaf on its own page, for "panchangam tomorrow" searches (app.js moves it to the visitor's tomorrow)
        i = public.index(sample)
        if i + 1 < len(public):
            page(L, f"{city.slug}/tomorrow.html", "tomorrow.html", city=city, sample=public[i + 1],
                 x=dict(ahead(C, public, i, city), tomorrow=public[i + 2] if i + 2 < len(public) else None),
                 next_label="Next day")
        if mu and i + 1 < len(public):
            page(L, f"{city.slug}/{mu['page']}", "muhurta.html", city=city, sample=public[i],
                 days_mu=[(public[i], periods(days[i], city.tz, mu["kind"])),
                          (public[i + 1], periods(days[i + 1], city.tz, mu["kind"]))])
        if i + 1 < len(public):  # app.js moves both pages to the visitor's own today
            for kind, name in (("periods", "varjyam-durmuhurtham"), ("lagnam", "lagnam")):
                page(L, f"{city.slug}/{name}.html", "timings.html", city=city, kind=kind, days_t=public[i:i + 2],
                     week=public[i:i + 7])
        mt = muhurats[city.slug]
        page(L, f"{city.slug}/muhurat-{YEAR}.html", "ceremonies.html", city=city, moudhyam=mt["moudhyam"], names=cer.NAMES,
             good=mt["lunar" if L["code"] in cer.LUNAR_WEDDING_LANGS else "all"], tithi_name=tithi_label, nak_en=NAK_EN,
             fri_sat=city.country in wkd.FRI_SAT)
        for mo in months:
            page(L, f"{city.slug}/calendar-{YEAR}-{mo['m']:02d}.html", "month.html", city=city, month=mo,
                 months=months)
        page(L, f"{city.slug}/ekadashi-{YEAR}.html", "ekadashi.html", city=city,
             items=[e for e in year_events if e["kind"] == "ekadashi"])
        lw = wkd.plans([e for e in year_events if e["kind"] == "festival" and e["slug"] in major], city.country, YEAR)
        page(L, f"{city.slug}/long-weekends-{YEAR}.html", "long_weekends.html", city=city, plans=lw,
             best=sorted((p for p in lw if p["kind"] == "long"), key=lambda p: (len(p["leave"]), -p["length"], p["start"])),
             fri_sat=city.country in wkd.FRI_SAT,
             n_fest={k: sum(len(es) for p in lw if k in ("all", p["kind"]) for _, es in p["days"]) for k in ("all", "weekend", "long")})
        page(L, f"{city.slug}/festivals-{YEAR}.html", "festivals_city.html", city=city,
             festivals=[e for e in year_events if e["kind"] == "festival"],
             vrats=[e for e in year_events if e["kind"] == "vrat"])
        cal_name = f"{L['en']} festivals and Ekadashi"
        write(f"{pre}{city.slug}/{L['file']}-calendar-{YEAR}.ics", ics(city, [e for e in events if e["kind"] != "vrat"], cal_name, L))
        # stable names for calendar subscriptions: every date the build covers, so next year's appear on their own
        write(f"{pre}{city.slug}/{L['file']}-calendar.ics", ics(city, [e for e in events if e["kind"] != "vrat"], cal_name, L))
        write(f"{pre}{city.slug}/ekadashi.ics", ics(city, [e for e in events if e["kind"] == "ekadashi"], "Ekadashi", L))
        page(L, f"{city.slug}/{L['file']}-calendar-{YEAR}-print.html", "print.html", city=city,
             months=[{"name": date(YEAR, m, 1).strftime("%B"),
                      "events": [e for e in year_events if int(e["date"][5:7]) == m and (
                          e["kind"] != "vrat" or e["slug"] in ("purnima", "amavasya") and not any(
                              f["date"] == e["date"] and f["kind"] == "festival" for f in year_events))]}
                     for m in range(1, 13)])

    names = {slug: (en, te) for slug, en, te, *_ in L["festivals"]}
    names.update({f["slug"]: (f["en"], f["te"]) for f in L.get("solar", [])})
    if L.get("varalakshmi"):
        names[L["varalakshmi"][0]] = L["varalakshmi"][1:]
    if L.get("holi"):
        names["holi"] = L["holi"]
    names.update({x[0]: (x[1], x[2]) for x in L["sankranti"]})
    names.update({x[0]: (x[1], x[2]) for x in L["day_before"].values()})
    if L["code"] == "te":
        names["krishna-janmashtami"] = ("Sri Krishnashtami", "శ్రీ కృష్ణాష్టమి")
    fest_pages = []
    for slug in major:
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
        guide = None
        if L["code"] == "te":
            guide = next((gd for gd in GUIDES if gd.get("festival") == slug or slug in gd.get("also", ())), None)
        guide = guide or next((gd for gd in GUIDES if slug in gd.get("pages", {}).get(L["code"], ())), None)
        if guide:
            guide = dict(guide, slug=guide["slug"].format(year=YEAR), title=guide["title"].format(year=YEAR))
        fest_pages[-1].update(guide=guide, rows=rows, groups=groups,
                              **fest_answer(L, en, te, rows, next((e["date"] for e in ref_events if e["slug"] == slug and e["kind"] == "festival"
                                                                   and e["date"].startswith(str(YEAR))), None)))
    fest_pages.sort(key=lambda f: f["date"])
    # each festival's first date of the year in every city, for the visitor's own city on the festival page
    first = [{c.slug: e["date"] for c, e in reversed(fp["rows"])} for fp in fest_pages]
    for k, fp in enumerate(fest_pages):
        page(L, f"festivals/{fp['slug']}-{YEAR}.html", "festival.html", slug=fp["slug"], en=fp["en"], te=fp["te"],
             dive=meanings.BY_SLUG.get(fp["slug"]), card=greetings.ON.get(fp["slug"]), icons=meanings.ICONS, guide=fp["guide"], info=info.get(fp["slug"], ""), rows=fp["rows"], groups=fp["groups"], differs=fp["differs"],
             answer=fp["answer"], native_answer=fp["native_answer"], page_title=fp["page_title"],
             fest_cities={c.slug: [c.name, first[k][c.slug], first[k - 1].get(c.slug) if k else None,
                                   first[k + 1].get(c.slug) if k + 1 < len(first) else None, c.tz] for c in CITIES if c.slug in first[k]},
             prev_f=fest_pages[k - 1] if k else None, next_f=fest_pages[k + 1] if k + 1 < len(fest_pages) else None)

    facts = None
    guides = [dict(gd, slug=gd["slug"].format(year=YEAR), title=gd["title"].format(year=YEAR),
                   desc=gd["desc"].format(year=YEAR)) for gd in GUIDES] if L["code"] in ("en", "te") else []
    if L["code"] == "te":
        # guides: facts recomputed from the engine every build
        hyd_events = ref_events
        splits = zone_splits["North America"]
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
            city=by_slug, names=names, info=info,
            dallas_day={d["date"]: d for d in city_days["dallas-tx"]},
        )
        te_facts.update(facts=facts, guides=guides)
    if L["code"] == "gu":  # for templates/guides/uttarayan.html: each city's two days and the times on Uttarayan
        on = {slug: {c.slug: e for c, e in by_festival[slug]} for slug, *_ in L["sankranti"]}
        ref_uttarayan = next(e for e in ref_events if e["slug"] == "uttarayan" and e["date"].startswith(str(YEAR)))
        clock = lambda e: e["note"].replace("Sun enters Makara at ", "")
        cells = {}
        for c in CITIES:
            e = on["uttarayan"][c.slug]
            day = next(d for d in city_days[c.slug] if d["date"] == e["date"])
            first = date.fromisoformat(e["date"])
            saturday = first + timedelta((5 - first.weekday()) % 7)
            cells[c.slug] = [c.name, c.tz, pretty(first), pretty(date.fromisoformat(on["vasi-uttarayan"][c.slug]["date"])),
                             clock(e), day["sunrise"], day["sunset"], f"{saturday:%b} {saturday.day} and {(saturday + timedelta(1)).day}"]
        te_facts["uttarayan"] = dict(cities=cells, india=ref_uttarayan["date"], india_time=clock(ref_uttarayan),
                                     answer=next(fp["answer"] for fp in fest_pages if fp["slug"] == "uttarayan"))
    if L["code"] == "ta":  # for templates/guides/pongal.html: each city's four days and the times on Thai Pongal
        on = {slug: {c.slug: e for c, e in by_festival[slug]} for slug, *_ in L["sankranti"]}
        ref_pongal = next(e for e in ref_events if e["slug"] == "thai-pongal" and e["date"].startswith(str(YEAR)))
        clock = lambda e: e["note"].replace("Sun enters Makara at ", "")
        cells = {}
        for c in CITIES:
            pongal = on["thai-pongal"][c.slug]
            day = next(d for d in city_days[c.slug] if d["date"] == pongal["date"])
            cells[c.slug] = [c.name, c.tz, *(pretty(date.fromisoformat(on[s][c.slug]["date"])) for s in ("bhogi", "thai-pongal", "mattu-pongal", "kaanum-pongal")),
                             day["sunrise"], clock(pongal), day["rahu"], day["yamagandam"]]
        te_facts["pongal"] = dict(cities=cells, chennai=ref_pongal["date"], chennai_time=clock(ref_pongal),
                                  answer=next(fp["answer"] for fp in fest_pages if fp["slug"] == "thai-pongal"))
    fest_guides = {gd["festival"]: gd for gd in guides if gd.get("festival")}
    # festival dates in India from a few days back, for the "not India" comparison at the top of the home page
    india_dates: dict[str, list[str]] = {}
    for e in ref_events:
        if e["kind"] == "festival" and e["date"] >= (date.today() - timedelta(days=4)).isoformat():
            india_dates.setdefault(e["en"], []).append(e["date"])
    page(L, "index.html", "home.html", home=True, india_dates=india_dates, fest_pages=fest_pages, sample=home_sample, x=home_ahead, upcoming=home_up,
         week_city=week_city, ugadi=ugadi, tw=tp.home_data(temples[week_city.slug]) if week_city.slug in temples else None, guides=guides, f=facts, fest_guides=fest_guides,
         cities_js=json.dumps([[c.slug, c.name, c.tz, c.lat, c.lon] for c in CITIES], ensure_ascii=False))


ZONE_NAME = {"USA": "the USA", "United Kingdom": "the UK", "Gulf": "the Gulf"}
HI_MONTHS = ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"]
GU_MONTHS = ["જાન્યુઆરી", "ફેબ્રુઆરી", "માર્ચ", "એપ્રિલ", "મે", "જૂન", "જુલાઈ", "ઑગસ્ટ", "સપ્ટેમ્બર", "ઑક્ટોબર", "નવેમ્બર", "ડિસેમ્બર"]


def long_day(iso: str) -> str:
    d = date.fromisoformat(iso)
    return d.strftime("%A, %B ") + str(d.day)


def either(ds: list[str], fmt=None) -> str:
    """One date, or two as "Thu, Mar 5 or Fri, Mar 6"."""
    return " or ".join((fmt or (lambda x: pretty(date.fromisoformat(x))))(d) for d in ds)


def native_date(L: dict, ds: list[str]) -> str:
    months = HI_MONTHS if L["code"] == "hi" else GU_MONTHS
    parts = [f"{date.fromisoformat(d).day} {months[date.fromisoformat(d).month - 1]} ({L['vara'][(date.fromisoformat(d).weekday() + 1) % 7]})"
             for d in ds]
    return (" या " if L["code"] == "hi" else " અથવા ").join(parts)


def fest_answer(L: dict, en: str, native: str, rows: list, india: str | None) -> dict:
    """The one-line answer at the top of a festival page, and the page title built from it.
    Titles copy how people search: "Ugadi 2027 date in USA", and "Holi 2027 kab hai" in Hindi."""
    zones = []
    for label, _ in grouped(CITIES):
        ds = sorted({e["date"] for c, e in rows if zone_of(c) == label})
        if ds:
            zones.append((ZONE_NAME.get(label, label), ds))
    if india:
        zones.insert(next((k for k, (z, _) in enumerate(zones) if z == "the Gulf"), len(zones)), ("India", [india]))
    by_date: dict[str, list[str]] = {}
    split = []
    for z, ds in zones:
        if len(ds) == 1:
            by_date.setdefault(ds[0], []).append(z)
        else:
            split.append((z, ds))
    clauses = [f"{long_day(d)} in {', '.join(zs[:-1]) + ' and ' + zs[-1] if len(zs) > 1 else zs[0]}" for d, zs in sorted(by_date.items())]
    answer = f"{en} {YEAR} is on " + ", and on ".join(clauses) + "." if clauses else f"The date of {en} {YEAR} depends on the city."
    by_split: dict[tuple, list[str]] = {}
    for z, ds in split:
        by_split.setdefault(tuple(ds), []).append(z)
    for ds, zs in by_split.items():
        answer += f" In {' and '.join(zs)} it falls on {either(list(ds), long_day)}, depending on the city."
    usa = dict(zones).get("the USA")
    when = f": {either(usa)}" if usa else ""
    if L["code"] == "hi":
        title = f"{en} {YEAR} kab hai? Date in USA, UK, Canada{when}"
    else:
        title = f"{en} {YEAR} date in USA, Canada, UK{when}"
    native_answer = ""
    if L["code"] in ("hi", "gu") and usa:
        if L["code"] == "hi":
            native_answer = f"{native} {YEAR} कब है? अमेरिका में {native_date(L, usa)}" + (f"; भारत में {native_date(L, [india])}" if india else "") + "।"
        else:
            native_answer = f"{native} {YEAR} ક્યારે છે? અમેરિકામાં {native_date(L, usa)}" + (f"; ભારતમાં {native_date(L, [india])}" if india else "") + "."
    return dict(answer=answer, native_answer=native_answer, page_title=title)


def india_line(e: dict, india: dict) -> str:
    """The same festival's date in India, for the home page. Same rule as indiaLine() in static/app.js."""
    d = date.fromisoformat(e["date"])
    near = [x for x in india.get(e["en"], []) if abs((date.fromisoformat(x) - d).days) <= 3]
    if not near:
        return ""
    return "Same date in India" if e["date"] in near else f"{pretty(date.fromisoformat(near[0]))} in India"


def linked(C: dict, e: dict, city) -> dict:
    """A date card's link: the festival's page, or the city's Ekadashi list."""
    if e["kind"] == "festival" and e["slug"] in C["major"] and e["date"].startswith(str(YEAR)):
        return dict(e, href=f"{C['base']}/festivals/{e['slug']}-{YEAR}.html")
    if e["kind"] == "ekadashi" and e["date"].startswith(str(YEAR)):
        return dict(e, href=f"{C['base']}/{city.slug}/ekadashi-{YEAR}.html")
    return e


def ahead(C: dict, public: list, i: int, city) -> dict:
    """What the leaf shows under today's times: tomorrow, the next festival and Ekadashi, and share links.
    static/app.js renders the same block in the browser for the visitor's own date and city."""
    def nxt(kind):
        for k in range(i, len(public)):
            for e in public[k]["events"]:
                if e["kind"] == kind:
                    href = (f"{C['base']}/festivals/{e['page']}.html" if e.get("page") else f"{C['base']}/#festivals") \
                        if kind == "festival" else f"{C['base']}/{city.slug}/ekadashi-{YEAR}.html"
                    return dict(e, date=public[k]["date"], days=k - i, href=href)
        return None
    d = public[i]
    fest, ek = nxt("festival"), nxt("ekadashi")
    fast = next((e for e in public[i - 1]["events"] if e.get("pa")), None) if i else None
    if fast:  # the day after an Ekadashi: when to break yesterday's fast comes before the next one
        ek = dict(fast, date=d["date"], days=0, over=True, href=f"{C['base']}/{city.slug}/ekadashi-{YEAR}.html")
    url = f"{BASE_URL}{C['base']}/{city.slug}/"
    lines = [f"{C['L']['en']} panchangam for {city.name}, {pretty(date.fromisoformat(d['date']))}",
             f"Tithi: {d['tithi'][0]['en']} ({d['tithi'][0]['te']}) till {d['tithi'][0]['end']}",
             f"Nakshatra: {d['nakshatra'][0]['en']} till {d['nakshatra'][0]['end']}",
             f"Rahu kalam: {d['rahu']}",
             f"Sunrise {d['sunrise']}, sunset {d['sunset']}"]
    if fest:
        lines.append(f"Next festival: {fest['en']} " + ("today" if fest["days"] == 0 else "tomorrow" if fest["days"] == 1
                                                         else f"in {fest['days']} days"))
    text = "\n".join(lines)
    return dict(slug=city.slug, tomorrow=public[i + 1] if i + 1 < len(public) else None, fest=fest, ek=ek,
                share=text, url=url, wa=f"{text}\n{url}?utm_source=whatsapp&utm_medium=share")


def ics(city, events, name="Telugu festivals and Ekadashi", L=None) -> str:
    L = L or LANGS["te"]
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", f"PRODID:-//{L['site']}//{city.slug}//EN",
             f"X-WR-CALNAME:{name} - {city.name}", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
             "REFRESH-INTERVAL;VALUE=DURATION:P7D", "X-PUBLISHED-TTL:P7D"]
    for e in events:
        d = date.fromisoformat(e["date"])
        note, pa = e.get("note", ""), e.get("parana")
        if pa:
            note += f". Break the fast {pretty(date.fromisoformat(pa['date']))}, {pa['from']} to {pa['to']}{', or after ' + pa['later'] if pa['later'] else ''}".replace(",", "\\,")
        lines += ["BEGIN:VEVENT", f"UID:{e['slug']}-{e['date']}-{city.slug}{'' if L['code'] == 'te' else '-' + L['code']}@telugu-panchang",
                  f"DTSTAMP:{date.today():%Y%m%d}T000000Z", f"DTSTART;VALUE=DATE:{d:%Y%m%d}",
                  f"DTEND;VALUE=DATE:{d + timedelta(days=1):%Y%m%d}", f"SUMMARY:{e['en']}",
                  f"DESCRIPTION:{note} ({city.name})", "TRANSP:TRANSPARENT",
                  # reminder at 6 PM the evening before
                  "BEGIN:VALARM", "ACTION:DISPLAY", f"DESCRIPTION:Tomorrow: {e['en']}", "TRIGGER:-PT6H", "END:VALARM",
                  "END:VEVENT"]
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"


if __name__ == "__main__":
    main()
