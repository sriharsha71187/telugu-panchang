"""Make static/kundli/places.json, the birthplace list of the birth chart page, from GeoNames (CC BY 4.0).

Usage: python tools/birth_places.py cities5000.txt admin1CodesASCII.txt
Both files come from https://download.geonames.org/export/dump/ (cities5000 is zipped).

All places of 5,000 people or more in India and its neighbours, and larger ones elsewhere. A smaller village uses the
nearest listed town: 25 km moves the lagna by about a quarter of a degree at most.
Row: [name, state index, country code, latitude, longitude, time zone index, other name (if any)], most populous first.
"""
import json
import sys
from pathlib import Path

OUT = Path(__file__).parent.parent / "static" / "kundli" / "places.json"
SOUTH_ASIA = {"IN", "LK", "NP", "BD", "PK", "BT", "MV"}
DIASPORA = {"US", "CA", "GB", "AU", "NZ", "SG", "MY", "AE", "QA", "OM", "KW", "SA", "BH", "ZA", "MU", "FJ", "TT", "GY", "SR",
            "KE", "TZ", "UG", "DE", "NL", "IE", "FR", "BE", "SE", "DK", "FI", "IT", "ES", "PT", "PL", "CH"}
# names still written on birth certificates, or commonly typed
ALSO = {"Mumbai": "Bombay", "Chennai": "Madras", "Kolkata": "Calcutta", "Bengaluru": "Bangalore", "Thiruvananthapuram": "Trivandrum",
        "Kochi": "Cochin", "Kozhikode": "Calicut", "Visakhapatnam": "Vizag", "Vadodara": "Baroda", "Pune": "Poona",
        "Varanasi": "Benares, Banaras, Kashi", "Mysuru": "Mysore", "Mysore": "Mysuru", "Mangaluru": "Mangalore", "Mangalore": "Mangaluru",
        "Thanjavur": "Tanjore", "Tiruchirappalli": "Trichy", "Puducherry": "Pondicherry", "Gurugram": "Gurgaon", "Prayagraj": "Allahabad",
        "Hubballi": "Hubli", "Hubli": "Hubballi", "Belagavi": "Belgaum", "Kalaburagi": "Gulbarga", "Ballari": "Bellary", "Vijayapura": "Bijapur",
        "Shivamogga": "Shimoga", "Tumakuru": "Tumkur", "Thrissur": "Trichur", "Kollam": "Quilon", "Alappuzha": "Alleppey",
        "Palakkad": "Palghat", "Kannur": "Cannanore", "Vijayawada": "Bezawada", "Rajahmundry": "Rajamahendravaram", "Kadapa": "Cuddapah",
        "Thoothukudi": "Tuticorin", "Tirunelveli": "Nellai, Tinnevelly", "Kanyakumari": "Cape Comorin", "Udhagamandalam": "Ooty",
        "Shimla": "Simla", "Guwahati": "Gauhati", "Chhatrapati Sambhajinagar": "Aurangabad", "Bharuch": "Broach", "Khambhat": "Cambay"}


def keep(cc: str, pop: int) -> bool:
    return pop >= (5000 if cc in SOUTH_ASIA else 30000 if cc in DIASPORA else 200000)


def main(cities: str, admin: str) -> None:
    names = {}
    for line in open(admin, encoding="utf-8"):
        code, name, *_ = line.rstrip("\n").split("\t")
        names[code] = name
    rows, seen, states, zones = [], set(), {}, {}
    for line in open(cities, encoding="utf-8"):
        f = line.rstrip("\n").split("\t")
        cc, pop = f[8], int(f[14] or 0)
        if f[7] == "PPLX" or not keep(cc, pop):  # PPLX: a section of a city
            continue
        state = names.get(f"{cc}.{f[10]}", "")
        if (f[2], state, cc) in seen:
            continue
        seen.add((f[2], state, cc))
        rows.append((pop, f[2], state, cc, round(float(f[4]), 2), round(float(f[5]), 2), f[17]))
    rows.sort(key=lambda r: -r[0])
    out = []
    for _, name, state, cc, lat, lon, tz in rows:
        row = [name, states.setdefault(state, len(states)), cc, lat, lon, zones.setdefault(tz, len(zones))]
        if cc == "IN" and name in ALSO:
            row.append(ALSO[name])
        out.append(row)
    OUT.write_text(json.dumps({"states": list(states), "zones": list(zones), "places": out}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    missing = [n for n in ALSO if not any(r[1] == n and r[3] == "IN" for r in rows)]
    print(len(out), "places,", OUT.stat().st_size // 1024, "KB; names not found:", missing)


if __name__ == "__main__":
    main(*sys.argv[1:])
