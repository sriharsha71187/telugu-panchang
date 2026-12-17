"""Languages the site is published in.

Each language reuses the same astronomy (engine/panchang.py) and gets its own names, labels,
festival list and URL prefix. The Telugu site lives at the root and keeps its existing URLs.

In the published data the native-script name of anything is stored under the key "te" for every
language (it began as the Telugu field), so templates and app.js need no per-language keys.
"""
from __future__ import annotations

from .panchang import (MONTH_TE, NAK_TE, TITHI_TE, VARA_TE)

# (slug, English name, native name, amanta month idx 0=Chaitra, tithi idx 0..29, kala)
TE_FESTIVALS = [
    ("ugadi", "Ugadi", "ఉగాది", 0, 0, "sunrise"),
    ("sri-rama-navami", "Sri Rama Navami", "శ్రీ రామ నవమి", 0, 8, "madhyahna"),
    ("akshaya-tritiya", "Akshaya Tritiya", "అక్షయ తృతీయ", 1, 2, "purvahna"),
    ("hanuman-jayanti", "Hanuman Jayanti (Telugu)", "హనుమాన్ జయంతి", 1, 24, "sunrise"),
    ("guru-purnima", "Guru Purnima", "గురు పౌర్ణమి", 3, 14, "sunrise"),
    ("krishna-janmashtami", "Sri Krishnashtami", "శ్రీ కృష్ణాష్టమి", 4, 22, "sunrise"),
    ("vinayaka-chavithi", "Vinayaka Chavithi", "వినాయక చవితి", 5, 3, "madhyahna"),
    ("vijayadashami", "Vijayadashami (Dasara)", "విజయదశమి", 6, 9, "aparahna"),
    ("naraka-chaturdashi", "Naraka Chaturdashi", "నరక చతుర్దశి", 6, 28, "sunrise"),
    ("deepavali", "Deepavali (Lakshmi Puja)", "దీపావళి", 6, 29, "pradosha"),
    ("nagula-chavithi", "Nagula Chavithi", "నాగుల చవితి", 7, 3, "sunrise"),
    ("karthika-purnima", "Karthika Purnima", "కార్తీక పౌర్ణమి", 7, 14, "sunrise"),
    ("vasant-panchami", "Vasant Panchami", "వసంత పంచమి", 10, 4, "purvahna"),
    ("ratha-saptami", "Ratha Saptami", "రథ సప్తమి", 10, 6, "sunrise"),
    ("maha-shivaratri", "Maha Shivaratri", "మహా శివరాత్రి", 10, 28, "nishita"),
    ("holika-dahan", "Holika Dahan", "హోలికా దహనం", 11, 14, "pradosha"),
]

KN_FESTIVALS = [
    ("ugadi", "Ugadi", "ಯುಗಾದಿ", 0, 0, "sunrise"),
    ("sri-rama-navami", "Sri Rama Navami", "ಶ್ರೀ ರಾಮ ನವಮಿ", 0, 8, "madhyahna"),
    ("akshaya-tritiya", "Akshaya Tritiya", "ಅಕ್ಷಯ ತೃತೀಯ", 1, 2, "purvahna"),
    ("basava-jayanti", "Basava Jayanti", "ಬಸವ ಜಯಂತಿ", 1, 2, "purvahna"),
    ("guru-purnima", "Guru Purnima", "ಗುರು ಪೂರ್ಣಿಮೆ", 3, 14, "sunrise"),
    ("nagara-panchami", "Nagara Panchami", "ನಾಗರ ಪಂಚಮಿ", 4, 4, "sunrise"),
    ("krishna-janmashtami", "Sri Krishna Janmashtami", "ಶ್ರೀ ಕೃಷ್ಣ ಜನ್ಮಾಷ್ಟಮಿ", 4, 22, "sunrise"),
    ("gowri-habba", "Swarna Gowri Vrata (Gowri Habba)", "ಸ್ವರ್ಣ ಗೌರಿ ವ್ರತ", 5, 2, "sunrise"),
    ("ganesha-chaturthi", "Ganesha Chaturthi", "ಗಣೇಶ ಚತುರ್ಥಿ", 5, 3, "madhyahna"),
    ("mahalaya-amavasya", "Mahalaya Amavasya", "ಮಹಾಲಯ ಅಮಾವಾಸ್ಯೆ", 5, 29, "aparahna"),
    ("vijayadashami", "Vijayadashami (Dasara)", "ವಿಜಯದಶಮಿ", 6, 9, "aparahna"),
    ("naraka-chaturdashi", "Naraka Chaturdashi", "ನರಕ ಚತುರ್ದಶಿ", 6, 28, "sunrise"),
    ("deepavali", "Deepavali (Lakshmi Puja)", "ದೀಪಾವಳಿ ಲಕ್ಷ್ಮೀ ಪೂಜೆ", 6, 29, "pradosha"),
    ("bali-padyami", "Bali Padyami", "ಬಲಿ ಪಾಡ್ಯಮಿ", 7, 0, "sunrise"),
    ("tulasi-habba", "Tulasi Habba (Utthana Dwadashi)", "ತುಳಸಿ ಹಬ್ಬ", 7, 11, "sunrise"),
    ("karthika-purnima", "Karthika Hunnime", "ಕಾರ್ತಿಕ ಹುಣ್ಣಿಮೆ", 7, 14, "sunrise"),
    ("hanuman-jayanti", "Hanuman Jayanti (Karnataka)", "ಹನುಮದ್ ವ್ರತ", 8, 12, "purvahna"),
    ("ratha-saptami", "Ratha Saptami", "ರಥ ಸಪ್ತಮಿ", 10, 6, "sunrise"),
    ("maha-shivaratri", "Maha Shivaratri", "ಮಹಾ ಶಿವರಾತ್ರಿ", 10, 28, "nishita"),
    ("holika-dahan", "Holika Dahan (Kamana Habba)", "ಕಾಮನ ಹಬ್ಬ", 11, 14, "pradosha"),
]

LANGS = {
    "te": dict(
        code="te", prefix="", file="telugu", en="Telugu", native="తెలుగు", font="Anek Telugu", font_fallback="Noto Sans Telugu",
        site="Telugu Panchangam", logo="తెలుగు క్యాలెండర్", calendar="lunar", ref_city="hyderabad",
        tithi=TITHI_TE, purnima="పౌర్ణమి", amavasya="అమావాస్య", nakshatra=NAK_TE, vara=VARA_TE, month=MONTH_TE,
        masam=" మాసం", strip="ం", adhika="అధిక", pk={"Shukla": "శుక్ల పక్షం", "Krishna": "కృష్ణ పక్షం"},
        labels=dict(tithi="తిథి", nakshatra="నక్షత్రం", sunrise="సూర్యోదయం", sunset="సూర్యాస్తమయం",
                    rahu="రాహుకాలం", yama="యమగండం", gulika="గుళిక", festival="పండుగ", festivals="పండుగలు",
                    ekadashi="ఏకాదశి", ekadashi_dates="ఏకాదశి తేదీలు", reminder="ఏకాదశి గుర్తు",
                    home_h1="మీ నగరానికి తెలుగు క్యాలెండర్", samvatsara="నామ సంవత్సరం",
                    pradosham="ప్రదోషం", keep="రోజూ పంచాంగం ఒక్క ట్యాప్‌లో"),
        festivals=TE_FESTIVALS,
        fest_desc="Sankranti, Ugadi, Sri Rama Navami, Vinayaka Chavithi, Dasara, Deepavali",
        about="",
        holi=("Holi", "హోలీ"), varalakshmi=("varalakshmi-vratam", "Varalakshmi Vratam", "వరలక్ష్మీ వ్రతం"),
        sankranti=[("bhogi", "Bhogi", "భోగి", -1), ("makara-sankranti", "Makara Sankranti", "మకర సంక్రాంతి", 0),
                   ("kanuma", "Kanuma", "కనుమ", 1)],
        day_before={},
    ),
    "kn": dict(
        code="kn", prefix="/kannada", file="kannada", en="Kannada", native="ಕನ್ನಡ", font="Anek Kannada", font_fallback="Noto Sans Kannada",
        site="Kannada Panchanga", logo="ಕನ್ನಡ ಪಂಚಾಂಗ", calendar="lunar", ref_city="bengaluru",
        tithi=["ಪಾಡ್ಯ", "ಬಿದಿಗೆ", "ತದಿಗೆ", "ಚೌತಿ", "ಪಂಚಮಿ", "ಷಷ್ಠಿ", "ಸಪ್ತಮಿ", "ಅಷ್ಟಮಿ", "ನವಮಿ",
               "ದಶಮಿ", "ಏಕಾದಶಿ", "ದ್ವಾದಶಿ", "ತ್ರಯೋದಶಿ", "ಚತುರ್ದಶಿ"],
        purnima="ಹುಣ್ಣಿಮೆ", amavasya="ಅಮಾವಾಸ್ಯೆ",
        nakshatra=["ಅಶ್ವಿನಿ", "ಭರಣಿ", "ಕೃತ್ತಿಕಾ", "ರೋಹಿಣಿ", "ಮೃಗಶಿರ", "ಆರ್ದ್ರಾ", "ಪುನರ್ವಸು", "ಪುಷ್ಯ",
                   "ಆಶ್ಲೇಷ", "ಮಘ", "ಪೂರ್ವ ಫಲ್ಗುಣಿ", "ಉತ್ತರ ಫಲ್ಗುಣಿ", "ಹಸ್ತ", "ಚಿತ್ರಾ", "ಸ್ವಾತಿ", "ವಿಶಾಖ",
                   "ಅನುರಾಧ", "ಜ್ಯೇಷ್ಠ", "ಮೂಲ", "ಪೂರ್ವಾಷಾಢ", "ಉತ್ತರಾಷಾಢ", "ಶ್ರವಣ", "ಧನಿಷ್ಠ", "ಶತಭಿಷ",
                   "ಪೂರ್ವಾಭಾದ್ರ", "ಉತ್ತರಾಭಾದ್ರ", "ರೇವತಿ"],
        vara=["ಭಾನುವಾರ", "ಸೋಮವಾರ", "ಮಂಗಳವಾರ", "ಬುಧವಾರ", "ಗುರುವಾರ", "ಶುಕ್ರವಾರ", "ಶನಿವಾರ"],
        month=["ಚೈತ್ರ", "ವೈಶಾಖ", "ಜ್ಯೇಷ್ಠ", "ಆಷಾಢ", "ಶ್ರಾವಣ", "ಭಾದ್ರಪದ", "ಆಶ್ವಯುಜ", "ಕಾರ್ತಿಕ",
               "ಮಾರ್ಗಶಿರ", "ಪುಷ್ಯ", "ಮಾಘ", "ಫಾಲ್ಗುಣ"],
        masam=" ಮಾಸ", strip="", adhika="ಅಧಿಕ", pk={"Shukla": "ಶುಕ್ಲ ಪಕ್ಷ", "Krishna": "ಕೃಷ್ಣ ಪಕ್ಷ"},
        labels=dict(tithi="ತಿಥಿ", nakshatra="ನಕ್ಷತ್ರ", sunrise="ಸೂರ್ಯೋದಯ", sunset="ಸೂರ್ಯಾಸ್ತ",
                    rahu="ರಾಹುಕಾಲ", yama="ಯಮಗಂಡ", gulika="ಗುಳಿಕ ಕಾಲ", festival="ಹಬ್ಬ", festivals="ಹಬ್ಬಗಳು",
                    ekadashi="ಏಕಾದಶಿ", ekadashi_dates="ಏಕಾದಶಿ ದಿನಾಂಕಗಳು", reminder="ಏಕಾದಶಿ ನೆನಪು",
                    home_h1="ನಿಮ್ಮ ನಗರಕ್ಕೆ ಕನ್ನಡ ಪಂಚಾಂಗ", samvatsara="ನಾಮ ಸಂವತ್ಸರ", pradosham="ಪ್ರದೋಷ", keep="ದಿನದ ಪಂಚಾಂಗ ಒಂದೇ ಟ್ಯಾಪ್‌ನಲ್ಲಿ"),
        festivals=KN_FESTIVALS,
        fest_desc="Ugadi, Varamahalakshmi, Gowri Habba, Ganesha Chaturthi, Dasara, Deepavali, Bali Padyami",
        about=("Every date and time is calculated for sunrise in your city, using the amanta lunar months of the "
               "Kannada calendar. Festivals follow Karnataka custom, including Gowri Habba, Nagara Panchami, "
               "Bali Padyami and Tulasi Habba, and Ekadashi follows the Smarta rules. Each city page compares "
               "its dates with Bengaluru."),
        holi=("Holi", "ಹೋಳಿ"), varalakshmi=("varamahalakshmi-vrata", "Varamahalakshmi Vrata", "ವರಮಹಾಲಕ್ಷ್ಮೀ ವ್ರತ"),
        sankranti=[("makara-sankranti", "Makara Sankranti", "ಮಕರ ಸಂಕ್ರಾಂತಿ", 0)],
        day_before={},
    ),
}


def tithi_native(L: dict, idx: int) -> str:
    if idx == 14:
        return L["purnima"]
    if idx == 29:
        return L["amavasya"]
    return L["tithi"][idx % 15]


def localize_day(day: dict, L: dict) -> dict:
    """A public day record with native names for language L (the computed record carries Telugu)."""
    r = {k: v for k, v in day.items() if k != "_jd"}
    if L["code"] == "te":
        return r
    r["vara"] = dict(r["vara"], te=L["vara"][r["weekday"]])
    r["tithi"] = [dict(t, te=tithi_native(L, t["idx"])) for t in r["tithi"]]
    r["nakshatra"] = [dict(n, te=L["nakshatra"][n["idx"]]) for n in r["nakshatra"]]
    if L["calendar"] == "lunar":
        r["month"] = dict(r["month"], te=L["month"][r["month"]["idx"]])
    return r


def masam(L: dict, native: str) -> str:
    if L["strip"] and native.endswith(L["strip"]):
        native = native[:-len(L["strip"])]
    return native + L["masam"]


def client_labels(L: dict) -> dict:
    """What static/app.js needs to draw the leaf in language L."""
    return dict(code=L["code"], en=L["en"], font=L["font"], masam=L["masam"], strip=L["strip"],
                adhika=L["adhika"], pk=L["pk"], labels=L["labels"])
