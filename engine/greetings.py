"""Festival greeting cards (templates/greeting_cards.html, static/cards/cards.js).

Each greeting is the festival's usual one in that language. The line under it is ours, in English, and the visitor can change it.
ON maps a festival page's slug to a card, so the page can link to it. Add a festival here; `art` is a scene in cards.js.
"""
NAMES = {"en": "English", "te": "తెలుగు", "kn": "ಕನ್ನಡ", "ta": "தமிழ்", "ml": "മലയാളം", "hi": "हिंदी", "gu": "ગુજરાતી", "mr": "मराठी", "pa": "ਪੰਜਾਬੀ"}
FONTS = {"en": "Fraunces", "te": "Anek Telugu", "kn": "Anek Kannada", "ta": "Anek Tamil", "ml": "Anek Malayalam",
         "hi": "Anek Devanagari", "mr": "Anek Devanagari", "gu": "Anek Gujarati", "pa": "Anek Gurmukhi"}

CARDS = [
    dict(id="pongal", name="Pongal", art="pot", line="May your pot, and your year, boil over with joy.",
         text={"ta": "இனிய பொங்கல் நல்வாழ்த்துகள்", "en": "Happy Pongal"}),
    dict(id="sankranti", name="Sankranti", art="rangoli", line="May your words be as sweet as sesame and jaggery.",
         text={"te": "సంక్రాంతి శుభాకాంక్షలు", "kn": "ಮಕರ ಸಂಕ್ರಾಂತಿಯ ಶುಭಾಶಯಗಳು", "hi": "मकर संक्रांति की हार्दिक शुभकामनाएँ",
               "mr": "मकर संक्रांतीच्या हार्दिक शुभेच्छा", "gu": "મકર સંક્રાંતિની શુભેચ્છાઓ", "ml": "മകരസംക്രാന്തി ആശംസകൾ", "en": "Happy Sankranti"}),
    dict(id="uttarayan", name="Uttarayan", art="kites", line="May your kite fly high, and your year higher.",
         text={"gu": "ઉત્તરાયણની હાર્દિક શુભેચ્છાઓ", "en": "Happy Uttarayan"}),
    dict(id="lohri", name="Lohri", art="fire", line="May the fire keep your home warm all year.",
         text={"pa": "ਲੋਹੜੀ ਦੀਆਂ ਲੱਖ ਲੱਖ ਵਧਾਈਆਂ", "hi": "लोहड़ी की शुभकामनाएँ", "en": "Happy Lohri"}),
    dict(id="bhogi", name="Bhogi", art="fire", line="Out with the old, in with the light.",
         text={"te": "భోగి శుభాకాంక్షలు", "ta": "போகி நல்வாழ்த்துகள்", "en": "Happy Bhogi"}),
]
ON = {"thai-pongal": "pongal", "mattu-pongal": "pongal", "kaanum-pongal": "pongal", "makara-sankranti": "sankranti", "makar-sankranti": "sankranti",
      "makara-sankranthi": "sankranti", "uttarayan": "uttarayan", "vasi-uttarayan": "uttarayan", "lohri": "lohri", "bhogi": "bhogi"}


def data() -> dict:
    return {"cards": CARDS, "names": NAMES, "fonts": FONTS}
