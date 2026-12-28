"""Names and settings of the birth chart page (templates/birth_chart.html). The chart itself is worked out in the
visitor's browser: kundli/src/, bundled into static/kundli/."""
from __future__ import annotations

import json

from .daily import SIGNS, SIGNS_WESTERN
from .panchang import NAK_EN

IDS = ["sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu"]
EN = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
SANSKRIT = ["Surya", "Chandra", "Mangala", "Budha", "Guru", "Shukra", "Shani", "north node", "south node"]
NAMES = {
    "te": ["సూర్యుడు", "చంద్రుడు", "కుజుడు", "బుధుడు", "గురువు", "శుక్రుడు", "శని", "రాహువు", "కేతువు"],
    "kn": ["ಸೂರ್ಯ", "ಚಂದ್ರ", "ಕುಜ", "ಬುಧ", "ಗುರು", "ಶುಕ್ರ", "ಶನಿ", "ರಾಹು", "ಕೇತು"],
    "ta": ["சூரியன்", "சந்திரன்", "செவ்வாய்", "புதன்", "குரு", "சுக்கிரன்", "சனி", "ராகு", "கேது"],
    "ml": ["സൂര്യൻ", "ചന്ദ്രൻ", "ചൊവ്വ", "ബുധൻ", "വ്യാഴം", "ശുക്രൻ", "ശനി", "രാഹു", "കേതു"],
    "hi": ["सूर्य", "चन्द्र", "मंगल", "बुध", "गुरु", "शुक्र", "शनि", "राहु", "केतु"],
    "gu": ["સૂર્ય", "ચંદ્ર", "મંગળ", "બુધ", "ગુરુ", "શુક્ર", "શનિ", "રાહુ", "કેતુ"],
}
SHORT = {
    "en": ["Su", "Mo", "Ma", "Me", "Ju", "Ve", "Sa", "Ra", "Ke"],
    "te": ["సూ", "చం", "కు", "బు", "గు", "శు", "శ", "రా", "కే"],
    "kn": ["ಸೂ", "ಚಂ", "ಕು", "ಬು", "ಗು", "ಶು", "ಶ", "ರಾ", "ಕೇ"],
    "ta": ["சூ", "சந்", "செ", "பு", "குரு", "சு", "சனி", "ரா", "கே"],
    "ml": ["സൂ", "ച", "ചൊ", "ബു", "വ്യാ", "ശു", "ശ", "രാ", "കേ"],
    "hi": ["सू", "चं", "मं", "बु", "गु", "शु", "श", "रा", "के"],
    "gu": ["સૂ", "ચં", "મં", "બુ", "ગુ", "શુ", "શ", "રા", "કે"],
}
# (name in English letters, native name, the chart style families there use)
PAGE = {
    "en": ("Kundli", "", "north"),
    "te": ("Jathakam", "జాతకం", "south"),
    "kn": ("Jataka", "ಜಾತಕ", "south"),
    "ta": ("Jathagam", "ஜாதகம்", "south"),
    "ml": ("Jathakam", "ജാതകം", "south"),
    "hi": ("Janam Kundli", "जन्म कुंडली", "north"),
    "gu": ("Janma Kundli", "જન્મ કુંડળી", "north"),
}

# the deity of each birth star: Brihat Parashara Hora Shastra, on the Saptavimshamsha (verses 24-26)
STAR_DEITY = [
    ("the Ashvini Kumaras", "twin physicians of the gods"), ("Yama", "lord of dharma and of the departed"), ("Agni", "god of fire"),
    ("Brahma (Prajapati)", "the creator"), ("Soma (Chandra)", "the Moon"), ("Rudra", "a form of Shiva"), ("Aditi", "mother of the gods"),
    ("Brihaspati", "teacher of the gods"), ("the Nagas", "the serpents"), ("the Pitris", "the ancestors"), ("Bhaga", "an Aditya, giver of good fortune"),
    ("Aryaman", "an Aditya, of marriage and kinship"), ("Savitr (Surya)", "the Sun who stirs the world to life"),
    ("Tvashtr (Vishvakarma)", "craftsman of the gods"), ("Vayu", "the wind"), ("Indra and Agni", "the king of the gods and fire, together"),
    ("Mitra", "an Aditya, of friendship"), ("Indra", "king of the gods"), ("Nirriti", "goddess of endings"), ("Apas", "the waters"),
    ("the Vishvedevas", "all the gods together"), ("Vishnu", "the preserver"), ("the eight Vasus", "gods of the elements"),
    ("Varuna", "lord of the waters"), ("Aja Ekapada", "a form of Rudra"), ("Ahirbudhnya", "the serpent of the deep"),
    ("Pushan", "an Aditya, guardian of travellers and herds"),
]
assert len(STAR_DEITY) == len(NAK_EN)


def context(L: dict, cities, base: str, url: str, version: str) -> dict:
    code = L["code"]
    name, native, style = PAGE[code]
    names = NAMES.get(code, EN)
    data = dict(
        code=code, base=base, url=url, v=version, style=style, lagna=L["daily"]["lagnam"] if code != "en" else "Lagna",
        pageName=native or "Birth chart", pictureTitle=f"{native} · Birth chart" if native else "Birth chart",
        planets={i: dict(name=n, en=e, sa=s, short=a) for i, n, e, s, a in zip(IDS, names, EN, SANSKRIT, SHORT[code])},
        signs=L["rashi"], signsEn=SIGNS, signsWest=SIGNS_WESTERN, naks=L["nakshatra"], naksEn=NAK_EN,
        tithi=L["tithi"], purnima=L["purnima"], amavasya=L["amavasya"], vara=L["vara"], pk=L["pk"],
        cities=[[c.slug, c.name, c.lat, c.lon, c.tz] for c in cities])
    data["deity"] = [list(d) for d in STAR_DEITY]
    return dict(stars=[dict(name=n, native="" if code == "en" else L["nakshatra"][i], deity=d, what=w) for i, (n, (d, w)) in enumerate(zip(NAK_EN, STAR_DEITY))],
                kc=json.dumps(data, ensure_ascii=False).replace("</", "<\\/"), kc_name=name, kc_native=native, kc_v=version)
