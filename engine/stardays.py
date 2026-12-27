"""Star birthdays (janma nakshatra in the solar month of birth) for a city: the pirannal of Kerala and the star birthday
of Tamil families. Used by templates/star_birthday.html through {city}/star-days.json; checked in tools/check_stardays.py.

The day a star counts for: the last sunrise it is running at, if it still has a while to run (Kerala 6 nazhika, which is
2 h 24 min; Tamil a third of a nazhika, 8 min). If it ends sooner, or touches no sunrise, the day before that sunrise.
When the star comes twice in the month, the second one counts. In Kerala the first counts if the Sun changes sign, which
starts the next month, while the second is running.
"""
from __future__ import annotations

from .festivals import solar_months
from .panchang import NAK_EN, find_end, nakshatra_value, sun_lon

RULES = {"ml": dict(cut=0.6, need=144 / 1440, sankranti=True), "ta": dict(cut=1.0, need=8 / 1440, sankranti=False)}

# How the stars are written in English letters by Malayalam and Tamil families, in the order of NAK_EN
ML_EN = ["Aswathy", "Bharani", "Karthika", "Rohini", "Makayiram", "Thiruvathira", "Punartham", "Pooyam", "Ayilyam", "Makam",
         "Pooram", "Uthram", "Atham", "Chithira", "Chothi", "Visakham", "Anizham", "Thrikketta", "Moolam", "Pooradam",
         "Uthradam", "Thiruvonam", "Avittam", "Chathayam", "Pooruruttathi", "Uthrattathi", "Revathi"]
TA_EN = ["Aswini", "Bharani", "Karthigai", "Rohini", "Mirugaseeridam", "Thiruvathirai", "Punarpoosam", "Poosam", "Ayilyam",
         "Magam", "Pooram", "Uthiram", "Hastham", "Chithirai", "Swathi", "Visakam", "Anusham", "Kettai", "Moolam", "Pooradam",
         "Uthiradam", "Thiruvonam", "Avittam", "Sadhayam", "Poorattathi", "Uthirattathi", "Revathi"]
WHEN = ["mid-April to mid-May", "mid-May to mid-June", "mid-June to mid-July", "mid-July to mid-August",
        "mid-August to mid-September", "mid-September to mid-October", "mid-October to mid-November",
        "mid-November to mid-December", "mid-December to mid-January", "mid-January to mid-February",
        "mid-February to mid-March", "mid-March to mid-April"]


def passages(first: float, last: float) -> list[tuple[int, float, float]]:
    """(star, start, end) for every star the Moon passes through between two moments. The same for every city."""
    out, a = [], first
    while a < last:
        b = find_end(nakshatra_value, a, 27)
        out.append((int(nakshatra_value((a + b) / 2)) % 27, a, b))
        a = b
    return out[1:]  # the first one had already begun


def star_dates(days: list[dict], runs: list[tuple[int, float, float]], cal: str) -> list[list]:
    """[sign, [day index for each of the 27 stars], {star: the other day, when it comes twice}] for each whole solar
    month in `days`."""
    rule = RULES[cal]
    sm = solar_months(days, rule["cut"])
    sunrise = [d["_jd"]["sr"] for d in days]
    first = next(i for i, x in enumerate(sm) if x[1] == 1)
    starts = [i for i in range(first, len(sm)) if sm[i][1] == 1]
    month_of = {i: k for k, (a, b) in enumerate(zip(starts, starts[1:])) for i in range(a, b)}
    found = [[[] for _ in range(27)] for _ in starts[1:]]
    for star, a, b in runs:
        inside = [i for i, s in enumerate(sunrise) if a <= s < b]
        if inside:
            i = inside[-1] if b - sunrise[inside[-1]] >= rule["need"] else inside[-1] - 1
        else:
            i = next((k - 1 for k, s in enumerate(sunrise) if s >= b), -1)
        if i in month_of:
            found[month_of[i]][star].append((i, a, b))
    out = []
    for k, stars in enumerate(found):
        main, other = [], {}
        for n, hits in enumerate(stars):
            pick = hits[-1]
            if len(hits) > 1:
                if rule["sankranti"] and int(sun_lon(pick[1], True) // 30) != int(sun_lon(pick[2], True) // 30):
                    pick = hits[0]
                other[n] = next(h[0] for h in hits if h is not pick)
            main.append(pick[0])
        out.append([sm[starts[k]][0], main, other])
    return out


def star_name(n: int) -> str:
    """'Swati (Chothi, Swathi)': the Sanskrit name with the Malayalam and Tamil spellings that differ from it."""
    also = [x for x in dict.fromkeys((ML_EN[n], TA_EN[n])) if x.lower() != NAK_EN[n].lower()]
    return NAK_EN[n] + (f" ({', '.join(also)})" if also else "")
