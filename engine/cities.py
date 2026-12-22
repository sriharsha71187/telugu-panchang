from .panchang import City

# Display groups, in the order the city picker shows them: (label, country codes).
ZONES = [
    ("USA", ("US",)),
    ("Canada", ("CA",)),
    ("United Kingdom", ("GB",)),
    ("Europe", ("DE", "NL", "IE", "FR", "BE", "SE", "DK", "FI", "IT", "ES", "PT", "PL", "CH")),
    ("Australia", ("AU",)),
    ("Gulf", ("AE", "QA", "OM", "KW", "SA", "BH")),
    ("Singapore", ("SG",)),
    ("Malaysia", ("MY",)),
]

CITIES = [
    City("dallas-tx", "Dallas", "Texas", "US", 32.7767, -96.7970, "America/Chicago"),
    City("houston-tx", "Houston", "Texas", "US", 29.7604, -95.3698, "America/Chicago"),
    City("austin-tx", "Austin", "Texas", "US", 30.2672, -97.7431, "America/Chicago"),
    City("san-jose-ca", "San Jose (Bay Area)", "California", "US", 37.3382, -121.8863, "America/Los_Angeles"),
    City("los-angeles-ca", "Los Angeles", "California", "US", 34.0522, -118.2437, "America/Los_Angeles"),
    City("seattle-wa", "Seattle", "Washington", "US", 47.6062, -122.3321, "America/Los_Angeles"),
    City("phoenix-az", "Phoenix", "Arizona", "US", 33.4484, -112.0740, "America/Phoenix"),
    City("chicago-il", "Chicago", "Illinois", "US", 41.8781, -87.6298, "America/Chicago"),
    City("detroit-mi", "Detroit", "Michigan", "US", 42.3314, -83.0458, "America/Detroit"),
    City("atlanta-ga", "Atlanta", "Georgia", "US", 33.7490, -84.3880, "America/New_York"),
    City("charlotte-nc", "Charlotte", "North Carolina", "US", 35.2271, -80.8431, "America/New_York"),
    City("raleigh-nc", "Raleigh", "North Carolina", "US", 35.7796, -78.6382, "America/New_York"),
    City("edison-nj", "Edison", "New Jersey", "US", 40.5187, -74.4121, "America/New_York"),
    City("new-york-ny", "New York", "New York", "US", 40.7128, -74.0060, "America/New_York"),
    City("boston-ma", "Boston", "Massachusetts", "US", 42.3601, -71.0589, "America/New_York"),
    City("washington-dc", "Washington DC area", "District of Columbia", "US", 38.9072, -77.0369, "America/New_York"),
    City("philadelphia-pa", "Philadelphia", "Pennsylvania", "US", 39.9526, -75.1652, "America/New_York"),
    City("columbus-oh", "Columbus", "Ohio", "US", 39.9612, -82.9988, "America/New_York"),
    City("toronto-on", "Toronto", "Ontario", "CA", 43.6532, -79.3832, "America/Toronto"),
    City("vancouver-bc", "Vancouver", "British Columbia", "CA", 49.2827, -123.1207, "America/Vancouver"),
    City("calgary-ab", "Calgary", "Alberta", "CA", 51.0447, -114.0719, "America/Edmonton"),
    City("edmonton-ab", "Edmonton", "Alberta", "CA", 53.5461, -113.4938, "America/Edmonton"),
    City("winnipeg-mb", "Winnipeg", "Manitoba", "CA", 49.8951, -97.1384, "America/Winnipeg"),
    City("ottawa-on", "Ottawa", "Ontario", "CA", 45.4215, -75.6972, "America/Toronto"),
    City("montreal-qc", "Montreal", "Quebec", "CA", 45.5019, -73.5674, "America/Toronto"),
    City("london-uk", "London", "England", "GB", 51.5074, -0.1278, "Europe/London"),
    City("birmingham-uk", "Birmingham", "England", "GB", 52.4862, -1.8904, "Europe/London"),
    City("manchester-uk", "Manchester", "England", "GB", 53.4808, -2.2426, "Europe/London"),
    City("berlin-de", "Berlin", "Germany", "DE", 52.5200, 13.4050, "Europe/Berlin"),
    City("munich-de", "Munich", "Germany", "DE", 48.1351, 11.5820, "Europe/Berlin"),
    City("frankfurt-de", "Frankfurt", "Germany", "DE", 50.1109, 8.6821, "Europe/Berlin"),
    City("hamburg-de", "Hamburg", "Germany", "DE", 53.5511, 9.9937, "Europe/Berlin"),
    City("stuttgart-de", "Stuttgart", "Germany", "DE", 48.7758, 9.1829, "Europe/Berlin"),
    City("amsterdam-nl", "Amsterdam", "Netherlands", "NL", 52.3676, 4.9041, "Europe/Amsterdam"),
    City("eindhoven-nl", "Eindhoven", "Netherlands", "NL", 51.4416, 5.4697, "Europe/Amsterdam"),
    City("dublin-ie", "Dublin", "Ireland", "IE", 53.3498, -6.2603, "Europe/Dublin"),
    City("paris-fr", "Paris", "France", "FR", 48.8566, 2.3522, "Europe/Paris"),
    City("brussels-be", "Brussels", "Belgium", "BE", 50.8503, 4.3517, "Europe/Brussels"),
    City("stockholm-se", "Stockholm", "Sweden", "SE", 59.3293, 18.0686, "Europe/Stockholm"),
    City("copenhagen-dk", "Copenhagen", "Denmark", "DK", 55.6761, 12.5683, "Europe/Copenhagen"),
    City("helsinki-fi", "Helsinki", "Finland", "FI", 60.1699, 24.9384, "Europe/Helsinki"),
    City("milan-it", "Milan", "Italy", "IT", 45.4642, 9.1900, "Europe/Rome"),
    City("madrid-es", "Madrid", "Spain", "ES", 40.4168, -3.7038, "Europe/Madrid"),
    City("barcelona-es", "Barcelona", "Spain", "ES", 41.3874, 2.1686, "Europe/Madrid"),
    City("lisbon-pt", "Lisbon", "Portugal", "PT", 38.7223, -9.1393, "Europe/Lisbon"),
    City("warsaw-pl", "Warsaw", "Poland", "PL", 52.2297, 21.0122, "Europe/Warsaw"),
    City("krakow-pl", "Krakow", "Poland", "PL", 50.0647, 19.9450, "Europe/Warsaw"),
    City("zurich-ch", "Zurich", "Switzerland", "CH", 47.3769, 8.5417, "Europe/Zurich"),
    City("sydney-au", "Sydney", "New South Wales", "AU", -33.8688, 151.2093, "Australia/Sydney"),
    City("melbourne-au", "Melbourne", "Victoria", "AU", -37.8136, 144.9631, "Australia/Melbourne"),
    City("brisbane-au", "Brisbane", "Queensland", "AU", -27.4698, 153.0251, "Australia/Brisbane"),
    City("perth-au", "Perth", "Western Australia", "AU", -31.9505, 115.8605, "Australia/Perth"),
    City("adelaide-au", "Adelaide", "South Australia", "AU", -34.9285, 138.6007, "Australia/Adelaide"),
    City("dubai-uae", "Dubai", "United Arab Emirates", "AE", 25.2048, 55.2708, "Asia/Dubai"),
    City("abu-dhabi-uae", "Abu Dhabi", "United Arab Emirates", "AE", 24.4539, 54.3773, "Asia/Dubai"),
    City("doha-qatar", "Doha", "Qatar", "QA", 25.2854, 51.5310, "Asia/Qatar"),
    City("muscat-oman", "Muscat", "Oman", "OM", 23.5880, 58.3829, "Asia/Muscat"),
    City("kuwait-city", "Kuwait City", "Kuwait", "KW", 29.3759, 47.9774, "Asia/Kuwait"),
    City("riyadh-saudi", "Riyadh", "Saudi Arabia", "SA", 24.7136, 46.6753, "Asia/Riyadh"),
    City("jeddah-saudi", "Jeddah", "Saudi Arabia", "SA", 21.4858, 39.1925, "Asia/Riyadh"),
    City("manama-bahrain", "Manama", "Bahrain", "BH", 26.2285, 50.5860, "Asia/Bahrain"),
    City("singapore", "Singapore", "Singapore", "SG", 1.3521, 103.8198, "Asia/Singapore"),
    City("kuala-lumpur-my", "Kuala Lumpur", "Malaysia", "MY", 3.1412, 101.6865, "Asia/Kuala_Lumpur"),
    City("penang-my", "Penang", "Malaysia", "MY", 5.4112, 100.3354, "Asia/Kuala_Lumpur"),
    City("ipoh-my", "Ipoh", "Malaysia", "MY", 4.5841, 101.0829, "Asia/Kuala_Lumpur"),
    City("johor-bahru-my", "Johor Bahru", "Malaysia", "MY", 1.4655, 103.7578, "Asia/Kuala_Lumpur"),
]


NORTH_AMERICA = [c for c in CITIES if c.country in ("US", "CA")]


def zone_of(city: City) -> str:
    return next(label for label, codes in ZONES if city.country in codes)


def split_zone(city: City) -> str:
    """Cities compared with each other for date splits: the US and Canada count as one."""
    return "North America" if city.country in ("US", "CA") else zone_of(city)


def grouped(cities) -> list[tuple[str, list[City]]]:
    return [(label, [c for c in cities if c.country in codes]) for label, codes in ZONES
            if any(c.country in codes for c in cities)]
