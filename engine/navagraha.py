"""The nine grahas (templates/navagraha.html).

What tradition says and where it is written, never what a graha will do to anyone:
  place on the altar and colour   Matsya Purana 93.11-12 and 93.17
  metal and mantra count          Brihat Parashara Hora Shastra, chapter 84
Days, grains, customs and temples: the sources listed at the foot of the page."""
from __future__ import annotations

from datetime import date

from .festivals import simple_tithi_days
from .kundli import EN, IDS, NAMES, SANSKRIT

TITLE = {"te": "నవగ్రహాలు", "kn": "ನವಗ್ರಹಗಳು", "ta": "நவகிரகங்கள்", "ml": "നവഗ്രഹങ്ങൾ", "hi": "नवग्रह", "gu": "નવગ્રહ"}
# the altar seen from above, north at the top
ALTAR = ["ketu", "jupiter", "mercury", "saturn", "sun", "venus", "rahu", "mars", "moon"]
# id: colour, swatch, grain, metal, mantra count, temple, town, what families do
ABOUT = {
    "sun": ("Red", "#c22b1d", "Wheat", "Copper", 7000, "Suryanar Kovil", "Suryanar Kovil",
            "Water is offered to the rising Sun, facing east. Some also give red flowers, wheat and jaggery."),
    "moon": ("White", "#ffffff", "Rice", "Crystal", 11000, "Kailasanathar Temple", "Thingalur",
             "Monday is also Shiva’s day, with water or milk and bilva leaves. Telugu and Kannada families give special care to the Mondays of Karthika."),
    "mars": ("Red", "#c22b1d", "Toor dal", "Red sandalwood", 11000, "Vaitheeswaran Koil", "Vaitheeswaran Koil",
             "Tamil families go to Murugan on Tuesday. Hanuman is worshipped in the north and west, and Durga in the Telugu states, Maharashtra, Bengal and Odisha."),
    "mercury": ("Yellow-brown", "#c8932f", "Moong", "Gold", 9000, "Swetharanyeswarar Temple", "Tiruvenkadu",
                "Wednesday is for Ganesha in many homes, with durva grass. Others worship Vishnu, Krishna or Vitthal."),
    "jupiter": ("Yellow-brown", "#c8932f", "Chana", "Gold", 19000, "Apatsahayesvarar Temple", "Alangudi",
                "Yellow flowers, chana dal, bananas and turmeric are offered on Thursday. Many honour their guru, Dattatreya or Raghavendra Swamy that day."),
    "venus": ("White", "#ffffff", "White beans", "Silver", 16000, "Agniswarar Temple", "Kanjanur",
              "Friday is Lakshmi’s day in most homes. In Tamil Nadu and Kerala, families visit Amman and Devi temples."),
    "saturn": ("Black", "#1d1814", "Black sesame", "Iron", 23000, "Dharbaranyeswarar Temple", "Thirunallar",
               "A lamp of sesame oil is lit on Saturday. Many South Indian homes worship Venkateswara that day; in the north it is Shani and Hanuman."),
    "rahu": ("Black", "#1d1814", "Urad", "Lead or glass", 18000, "Naganathar Temple", "Tirunageswaram",
             "Lamps in lemon halves are lit for Durga at the temple during Rahu kalam. Some priests say not to do this at home."),
    "ketu": ("Smoke grey", "#8b8784", "Horse gram", "Bell metal", 17000, "Naganathaswamy Temple", "Keelaperumpallam",
             "Some families pray to Ganesha. Others go to the graha shrine on a Tuesday or a Saturday."),
}


def shani_trayodashi(days: list[dict], first: date) -> list[str]:
    """Saturdays with Trayodashi in the evening (Shani Pradosham) from `first` on, in one city's days."""
    evenings = [days[i]["date"] for i in simple_tithi_days(days, (12, 27), "pradosha")]
    return [d for d in evenings if date.fromisoformat(d).weekday() == 5 and d >= first.isoformat()]


def context(L: dict) -> dict:
    code, names = L["code"], NAMES.get(L["code"], EN)
    grahas = {}
    for n, i in enumerate(IDS):
        colour, swatch, grain, metal, count, temple, town, practice = ABOUT[i]
        grahas[i] = dict(id=i, en=EN[n], sa=SANSKRIT[n] if n < 7 else EN[n], native="" if code == "en" else names[n],
                         day=L["vara"][n] if n < 7 else "", day_en=["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"][n] if n < 7 else "",
                         colour=colour, swatch=swatch, grain=grain, metal=metal, count=count, temple=temple, town=town, practice=practice)
    return dict(grahas=grahas, altar=[grahas[i] for i in ALTAR], ng_native=TITLE.get(code, ""))
