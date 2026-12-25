"""Reference birth charts for kundli/test/check.mjs, from the Swiss Ephemeris.

Usage: python tools/birth_chart_reference.py > kundli/test/reference.json
"""
import json
import random

import swisseph as swe

swe.set_sid_mode(swe.SIDM_LAHIRI)
FLAGS = swe.FLG_MOSEPH | swe.FLG_SIDEREAL | swe.FLG_NONUT | swe.FLG_SPEED
BODIES = dict(sun=swe.SUN, moon=swe.MOON, mars=swe.MARS, mercury=swe.MERCURY, jupiter=swe.JUPITER, venus=swe.VENUS,
              saturn=swe.SATURN, rahu=swe.MEAN_NODE)
random.seed(27)
rows = []
for _ in range(400):
    jd = random.uniform(swe.julday(1900, 1, 2, 0), swe.julday(2030, 12, 30, 0))
    lat, lon = random.uniform(-45, 60), random.uniform(-180, 180)
    pos = {k: swe.calc_ut(jd, b, FLAGS)[0] for k, b in BODIES.items()}
    asc = swe.houses_ex(jd, lat, lon, b"W", swe.FLG_SIDEREAL | swe.FLG_NONUT)[1][0]
    aer = swe.calc_ut(jd, swe.JUPITER, swe.FLG_MOSEPH | swe.FLG_EQUATORIAL)[0]
    az, alt, _ = swe.azalt(jd, swe.EQU2HOR, (lon, lat, 0), 0, 0, aer[:3])
    rows.append(dict(ms=round((jd - 2440587.5) * 864e5), lat=lat, lon=lon, asc=asc, alt=alt, az=(az + 180) % 360,
                     pos={k: [round(p[0], 6), p[3] < 0] for k, p in pos.items()}))
print(json.dumps(rows))
