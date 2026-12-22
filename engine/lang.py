"""Languages the site is published in.

Each language reuses the same astronomy (engine/panchang.py) and gets its own names, labels,
festival list and URL prefix. English is the default and lives at the root;
build.py redirects the URLs from before that (Telugu at the root, English under /english/).

In the published data the native-script name of anything is stored under the key "te" for every
language (it began as the Telugu field), so templates and app.js need no per-language keys.
"""
from __future__ import annotations

from .daily import PERIODS, SIGNS, SIGNS_WESTERN
from .muhurta import config as muhurta_config
from .panchang import (MONTH_EN, MONTH_TE, NAK_EN, NAK_TE, TITHI_EN, TITHI_TE, VARA_EN, VARA_TE)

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

TA_MONTHS_EN = ["Chithirai", "Vaikasi", "Aani", "Aadi", "Avani", "Purattasi", "Aippasi", "Karthigai", "Margazhi",
                "Thai", "Masi", "Panguni"]
ML_MONTHS_EN = ["Medam", "Edavam", "Mithunam", "Karkidakam", "Chingam", "Kanni", "Thulam", "Vrischikam", "Dhanu",
                "Makaram", "Kumbham", "Meenam"]

# lunar festivals as above; solar ones are dicts: type day (sign, n), star (sign, nak), tithi (sign, tithi), ekadashi
TA_FESTIVALS = [
    ("sri-rama-navami", "Sri Rama Navami", "ஸ்ரீ ராம நவமி", 0, 8, "madhyahna"),
    ("akshaya-tritiya", "Akshaya Tritiya", "அட்சய திருதியை", 1, 2, "sunrise6"),
    ("krishna-jayanthi", "Krishna Jayanthi (Gokulashtami)", "கிருஷ்ண ஜெயந்தி", 4, 22, "sunrise"),
    ("vinayagar-chathurthi", "Vinayagar Chathurthi", "விநாயகர் சதுர்த்தி", 5, 3, "madhyahna"),
    ("mahalaya-amavasai", "Mahalaya Amavasai", "மகாளய அமாவாசை", 5, 29, "aparahna"),
    ("saraswati-puja", "Saraswati Puja (Ayudha Puja)", "சரஸ்வதி பூஜை", 6, 8, "sunrise"),
    ("vijayadashami", "Vijayadashami", "விஜயதசமி", 6, 9, "aparahna"),
    ("deepavali", "Deepavali", "தீபாவளி", 6, 28, "sunrise"),
    ("skanda-sashti", "Skanda Sashti (Soorasamharam)", "கந்த சஷ்டி", 7, 5, "pradosha"),
    ("maha-shivaratri", "Maha Shivaratri", "மகா சிவராத்திரி", 10, 28, "nishita"),
]
TA_SOLAR = [
    dict(type="day", slug="tamil-puthandu", en="Tamil Puthandu (New Year)", te="தமிழ்ப் புத்தாண்டு", sign=0, n=1),
    dict(type="tithi", slug="chithra-pournami", en="Chithra Pournami", te="சித்ரா பௌர்ணமி", sign=0, tithi=14),
    dict(type="star", slug="vaikasi-visakam", en="Vaikasi Visakam", te="வைகாசி விசாகம்", sign=1, nak=15, rule="purnima"),
    dict(type="day", slug="aadi-perukku", en="Aadi Perukku", te="ஆடிப் பெருக்கு", sign=3, n=18),
    dict(type="tithi", slug="aadi-amavasai", en="Aadi Amavasai", te="ஆடி அமாவாசை", sign=3, tithi=29, kala="aparahna"),
    dict(type="star", slug="karthigai-deepam", en="Karthigai Deepam", te="கார்த்திகை தீபம்", sign=7, nak=2, rule="sunset"),
    dict(type="ekadashi", slug="vaikunta-ekadashi", en="Vaikunta Ekadashi", te="வைகுண்ட ஏகாதசி", sign=8, paksha="Shukla"),
    dict(type="star", slug="arudra-darisanam", en="Arudra Darisanam", te="ஆருத்ரா தரிசனம்", sign=8, nak=5),
    dict(type="tithi", slug="hanumath-jayanthi", en="Hanumath Jayanthi (Tamil)", te="அனுமத் ஜெயந்தி", sign=8, tithi=29),
    dict(type="star", slug="thai-poosam", en="Thai Poosam", te="தைப்பூசம்", sign=9, nak=7, rule="purnima"),
    dict(type="star", slug="masi-magam", en="Masi Magam", te="மாசி மகம்", sign=10, nak=9, rule="purnima"),
    dict(type="star", slug="panguni-uthiram", en="Panguni Uthiram", te="பங்குனி உத்திரம்", sign=11, nak=11, rule="purnima"),
]
ML_FESTIVALS = [
    ("vinayaka-chathurthi", "Vinayaka Chathurthi", "വിനായക ചതുർഥി", 5, 3, "madhyahna"),
    ("mahanavami", "Mahanavami (Ayudha Puja)", "മഹാനവമി", 6, 8, "sunrise"),
    ("ashtami-rohini", "Ashtami Rohini (Sree Krishna Jayanthi)", "അഷ്ടമി രോഹിണി", 4, 22, "nishita"),
    ("vijayadashami", "Vijayadashami (Vidyarambham)", "വിജയദശമി", 6, 9, "sunrise"),
    ("deepavali", "Deepavali", "ദീപാവലി", 6, 28, "sunrise"),
    ("maha-shivaratri", "Maha Shivaratri", "മഹാശിവരാത്രി", 10, 28, "nishita"),
]
ML_SOLAR = [
    dict(type="day", slug="vishu", en="Vishu", te="വിഷു", sign=0, n=1, cut=0.0),
    dict(type="tithi", slug="karkidaka-vavu", en="Karkidaka Vavu", te="കർക്കടക വാവ്", sign=3, tithi=29, kala="aparahna"),
    dict(type="day", slug="chingam-1", en="Malayalam New Year (Chingam 1)", te="ചിങ്ങം ഒന്ന്", sign=4, n=1),
    dict(type="star", slug="atham", en="Atham (Onam begins)", te="അത്തം", sign=4, nak=12, rule="kerala"),
    dict(type="star", slug="onam", en="Thiruvonam (Onam)", te="തിരുവോണം", sign=4, nak=21, rule="kerala"),
    dict(type="star", slug="thiruvathira", en="Thiruvathira", te="തിരുവാതിര", sign=8, nak=5, rule="kerala"),
    dict(type="day", slug="makaravilakku", en="Makaravilakku (Makara Sankranti)", te="മകരവിളക്ക്", sign=9, n=1, cut=1.0),
    dict(type="star", slug="attukal-pongala", en="Attukal Pongala", te="ആറ്റുകാൽ പൊങ്കാല", sign=10, nak=10, rule="kerala"),
]

HI_FESTIVALS = [
    ("chaitra-navratri", "Chaitra Navratri begins (Hindu New Year)", "चैत्र नवरात्रि", 0, 0, "sunrise"),
    ("ram-navami", "Ram Navami", "राम नवमी", 0, 8, "madhyahna"),
    ("hanuman-jayanti", "Hanuman Jayanti", "हनुमान जयंती", 0, 14, "sunrise"),
    ("akshaya-tritiya", "Akshaya Tritiya", "अक्षय तृतीया", 1, 2, "sunrise6"),
    ("vat-savitri", "Vat Savitri Vrat", "वट सावित्री व्रत", 1, 29, "sunrise"),
    ("guru-purnima", "Guru Purnima", "गुरु पूर्णिमा", 3, 14, "sunrise"),
    ("hariyali-teej", "Hariyali Teej", "हरियाली तीज", 4, 2, "sunrise"),
    ("nag-panchami", "Nag Panchami", "नाग पंचमी", 4, 4, "sunrise"),
    ("raksha-bandhan", "Raksha Bandhan", "रक्षा बंधन", 4, 14, "aparahna"),
    ("krishna-janmashtami", "Krishna Janmashtami", "कृष्ण जन्माष्टमी", 4, 22, "sunrise"),
    ("hartalika-teej", "Hartalika Teej", "हरतालिका तीज", 5, 2, "sunrise"),
    ("ganesh-chaturthi", "Ganesh Chaturthi", "गणेश चतुर्थी", 5, 3, "madhyahna"),
    ("anant-chaturdashi", "Anant Chaturdashi", "अनंत चतुर्दशी", 5, 13, "sunrise"),
    ("sharad-navratri", "Sharad Navratri begins", "शारदीय नवरात्रि", 6, 0, "sunrise"),
    ("durga-ashtami", "Durga Ashtami", "दुर्गा अष्टमी", 6, 7, "sunrise"),
    ("dussehra", "Dussehra (Vijayadashami)", "दशहरा", 6, 9, "aparahna"),
    ("sharad-purnima", "Sharad Purnima", "शरद पूर्णिमा", 6, 14, "kojagara"),
    ("karwa-chauth", "Karwa Chauth", "करवा चौथ", 6, 18, "pradosha"),
    ("dhanteras", "Dhanteras", "धनतेरस", 6, 27, "pradosha"),
    ("choti-diwali", "Narak Chaturdashi (Choti Diwali)", "नरक चतुर्दशी", 6, 28, "sunrise"),
    ("diwali", "Diwali (Lakshmi Puja)", "दीपावली", 6, 29, "pradosha"),
    ("govardhan-puja", "Govardhan Puja", "गोवर्धन पूजा", 7, 0, "daylight"),
    ("bhai-dooj", "Bhai Dooj", "भाई दूज", 7, 1, "aparahna"),
    ("chhath-puja", "Chhath Puja", "छठ पूजा", 7, 5, "sunrise"),
    ("dev-deepawali", "Kartik Purnima (Dev Deepawali)", "कार्तिक पूर्णिमा", 7, 14, "sunrise"),
    ("vasant-panchami", "Vasant Panchami", "वसंत पंचमी", 10, 4, "purvahna"),
    ("maha-shivaratri", "Maha Shivaratri", "महाशिवरात्रि", 10, 28, "nishita"),
    ("holika-dahan", "Holika Dahan", "होलिका दहन", 11, 14, "pradosha"),
]
GU_FESTIVALS = [
    ("ram-navami", "Ram Navami", "રામ નવમી", 0, 8, "madhyahna"),
    ("hanuman-jayanti", "Hanuman Jayanti", "હનુમાન જયંતી", 0, 14, "sunrise"),
    ("akshaya-tritiya", "Akshaya Tritiya (Akha Trij)", "અખાત્રીજ", 1, 2, "sunrise6"),
    ("guru-purnima", "Guru Purnima", "ગુરુ પૂર્ણિમા", 3, 14, "sunrise"),
    ("raksha-bandhan", "Raksha Bandhan", "રક્ષાબંધન", 4, 14, "aparahna"),
    ("janmashtami", "Janmashtami", "જન્માષ્ટમી", 4, 22, "sunrise"),
    ("ganesh-chaturthi", "Ganesh Chaturthi", "ગણેશ ચતુર્થી", 5, 3, "madhyahna"),
    ("navratri", "Navratri begins", "નવરાત્રી", 6, 0, "sunrise"),
    ("dussehra", "Dussehra", "દશેરા", 6, 9, "aparahna"),
    ("sharad-purnima", "Sharad Purnima", "શરદ પૂનમ", 6, 14, "kojagara"),
    ("dhanteras", "Dhanteras", "ધનતેરસ", 6, 27, "pradosha"),
    ("kali-chaudas", "Kali Chaudas", "કાળી ચૌદસ", 6, 28, "nishita"),
    ("diwali", "Diwali (Lakshmi Puja)", "દિવાળી", 6, 29, "pradosha"),
    ("bestu-varas", "Bestu Varas (Gujarati New Year)", "બેસતું વર્ષ", 7, 0, "sunrise"),
    ("bhai-bij", "Bhai Bij", "ભાઈબીજ", 7, 1, "aparahna"),
    ("labh-pancham", "Labh Pancham", "લાભ પાંચમ", 7, 4, "sunrise"),
    ("dev-diwali", "Dev Diwali (Kartik Purnima)", "દેવ દિવાળી", 7, 14, "pradosha"),
    ("vasant-panchami", "Vasant Panchami", "વસંત પંચમી", 10, 4, "purvahna"),
    ("maha-shivaratri", "Maha Shivaratri", "મહાશિવરાત્રી", 10, 28, "nishita"),
    ("holika-dahan", "Holika Dahan", "હોળી", 11, 14, "pradosha"),
]

# English: one pan-Indian list, amanta months like the rest of the site. Names are English only, so
# "te" (the native-script slot) carries the same English name and templates show it once.
EN_FESTIVALS = [(slug, en, en, m, t, k) for slug, en, m, t, k in [
    ("ugadi-gudi-padwa", "Ugadi and Gudi Padwa", 0, 0, "sunrise"),
    ("ram-navami", "Ram Navami", 0, 8, "madhyahna"),
    ("hanuman-jayanti", "Hanuman Jayanti", 0, 14, "sunrise"),
    ("akshaya-tritiya", "Akshaya Tritiya", 1, 2, "purvahna"),
    ("guru-purnima", "Guru Purnima", 3, 14, "sunrise"),
    ("raksha-bandhan", "Raksha Bandhan", 4, 14, "aparahna"),
    ("krishna-janmashtami", "Krishna Janmashtami", 4, 22, "sunrise"),
    ("ganesh-chaturthi", "Ganesh Chaturthi", 5, 3, "madhyahna"),
    ("navratri", "Navratri begins", 6, 0, "sunrise"),
    ("durga-ashtami", "Durga Ashtami", 6, 7, "sunrise"),
    ("dussehra", "Dussehra (Vijayadashami)", 6, 9, "aparahna"),
    ("karwa-chauth", "Karwa Chauth", 6, 18, "pradosha"),
    ("dhanteras", "Dhanteras", 6, 27, "pradosha"),
    ("naraka-chaturdashi", "Naraka Chaturdashi (Choti Diwali)", 6, 28, "sunrise"),
    ("diwali", "Diwali (Lakshmi Puja)", 6, 29, "pradosha"),
    ("govardhan-puja", "Govardhan Puja", 7, 0, "daylight"),
    ("bhai-dooj", "Bhai Dooj", 7, 1, "aparahna"),
    ("kartik-purnima", "Kartik Purnima", 7, 14, "sunrise"),
    ("vasant-panchami", "Vasant Panchami", 10, 4, "purvahna"),
    ("maha-shivaratri", "Maha Shivaratri", 10, 28, "nishita"),
    ("holika-dahan", "Holika Dahan", 11, 14, "pradosha"),
]]

# signs of the zodiac for the lagnam table, Mesha first
RASHI = {
    "en": SIGNS,
    "te": ["మేషం", "వృషభం", "మిథునం", "కర్కాటకం", "సింహం", "కన్య", "తుల", "వృశ్చికం", "ధనుస్సు", "మకరం", "కుంభం", "మీనం"],
    "kn": ["ಮೇಷ", "ವೃಷಭ", "ಮಿಥುನ", "ಕರ್ಕ", "ಸಿಂಹ", "ಕನ್ಯಾ", "ತುಲಾ", "ವೃಶ್ಚಿಕ", "ಧನು", "ಮಕರ", "ಕುಂಭ", "ಮೀನ"],
    "ta": ["மேஷம்", "ரிஷபம்", "மிதுனம்", "கடகம்", "சிம்மம்", "கன்னி", "துலாம்", "விருச்சிகம்", "தனுசு", "மகரம்", "கும்பம்", "மீனம்"],
    "ml": ["മേടം", "ഇടവം", "മിഥുനം", "കർക്കടകം", "ചിങ്ങം", "കന്നി", "തുലാം", "വൃശ്ചികം", "ധനു", "മകരം", "കുംഭം", "മീനം"],
    "hi": ["मेष", "वृषभ", "मिथुन", "कर्क", "सिंह", "कन्या", "तुला", "वृश्चिक", "धनु", "मकर", "कुम्भ", "मीन"],
    "gu": ["મેષ", "વૃષભ", "મિથુન", "કર્ક", "સિંહ", "કન્યા", "તુલા", "વૃશ્ચિક", "ધનુ", "મકર", "કુંભ", "મીન"],
}
# names of the daily timings in each language, beside their English names on the leaf
DAILY = {
    "en": dict(amrita="Amrita Kalam", durmuhurtam="Durmuhurtham", varjyam="Varjyam", lagnam="Lagnam"),
    "te": dict(amrita="అమృతకాలం", durmuhurtam="దుర్ముహూర్తం", varjyam="వర్జ్యం", lagnam="లగ్నం"),
    "kn": dict(amrita="ಅಮೃತಕಾಲ", durmuhurtam="ದುರ್ಮುಹೂರ್ತ", varjyam="ವರ್ಜ್ಯಂ", lagnam="ಲಗ್ನ"),
    "ta": dict(amrita="அமிர்த காலம்", durmuhurtam="துர்முகூர்த்தம்", varjyam="தியாஜ்யம்", lagnam="லக்னம்"),
    "ml": dict(amrita="അമൃതകാലം", durmuhurtam="ദുർമുഹൂർത്തം", varjyam="വർജ്യം", lagnam="ലഗ്നം"),
    "hi": dict(amrita="अमृत काल", durmuhurtam="दुर्मुहूर्त", varjyam="वर्ज्य", lagnam="लग्न"),
    "gu": dict(amrita="અમૃત કાળ", durmuhurtam="દુર્મુહૂર્ત", varjyam="વર્જ્ય", lagnam="લગ્ન"),
}

LANGS = {
    "en": dict(
        code="en", prefix="", file="hindu", en="Hindu", native="English", font="Anek Latin",
        font_fallback="system-ui", site="Hindu Panchang", logo="Hindu Calendar", calendar="lunar", latin=True,
        ref_city="delhi",
        tithi=TITHI_EN, purnima="Purnima", amavasya="Amavasya", nakshatra=NAK_EN, vara=VARA_EN, month=MONTH_EN,
        vara_alt=["Ravivara", "Somavara", "Mangalavara", "Budhavara", "Guruvara", "Shukravara", "Shanivara"],
        masam="", strip="", adhika="Adhika", pk={"Shukla": "Shukla Paksha (waxing moon)", "Krishna": "Krishna Paksha (waning moon)"},
        labels=dict(tithi="Tithi", nakshatra="Nakshatra", sunrise="Sunrise", sunset="Sunset", rahu="Rahu Kalam",
                    yama="Yamagandam", gulika="Gulika Kalam", festival="Festival", festivals="", ekadashi="Ekadashi fast",
                    ekadashi_dates="", reminder="", home_h1="", samvatsara="", pradosham="Pradosham",
                    keep="Today's panchang, one tap away"),
        festivals=EN_FESTIVALS, new_year=("ugadi-gudi-padwa", "Ugadi and Gudi Padwa"),
        fest_desc="Makar Sankranti, Holi, Ram Navami, Raksha Bandhan, Janmashtami, Ganesh Chaturthi, Navratri, Dussehra, Diwali",
        about=("Every date and time is calculated for sunrise in your city and shown in English. Months are amanta, "
               "running from one new moon to the next as in South India, Maharashtra and Gujarat, so the dark "
               "fortnight carries the name of the month before it, where North Indian purnimanta calendars use the "
               "month after. Festival dates are the same either way. Ekadashi follows the Smarta rules, and each "
               "city page compares its dates with Delhi."),
        holi=("Holi", "Holi"), varalakshmi=None,
        sankranti=[("lohri", "Lohri", "Lohri", -1), ("makar-sankranti", "Makar Sankranti and Pongal", "Makar Sankranti and Pongal", 0)],
        day_before={},
    ),
    "te": dict(
        code="te", prefix="/telugu", file="telugu", en="Telugu", native="తెలుగు", font="Anek Telugu", font_fallback="Noto Sans Telugu",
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
    "ta": dict(
        code="ta", prefix="/tamil", file="tamil", en="Tamil", native="தமிழ்", font="Anek Tamil", font_fallback="Noto Sans Tamil",
        site="Tamil Panchangam", logo="தமிழ் பஞ்சாங்கம்", calendar="solar", solar_cut=1.0, ref_city="chennai",
        tithi=["பிரதமை", "துவிதியை", "திருதியை", "சதுர்த்தி", "பஞ்சமி", "சஷ்டி", "சப்தமி", "அஷ்டமி", "நவமி",
               "தசமி", "ஏகாதசி", "துவாதசி", "திரயோதசி", "சதுர்த்தசி"],
        purnima="பௌர்ணமி", amavasya="அமாவாசை",
        nakshatra=["அசுவினி", "பரணி", "கார்த்திகை", "ரோகிணி", "மிருகசீரிடம்", "திருவாதிரை", "புனர்பூசம்", "பூசம்",
                   "ஆயில்யம்", "மகம்", "பூரம்", "உத்திரம்", "அஸ்தம்", "சித்திரை", "சுவாதி", "விசாகம்", "அனுஷம்",
                   "கேட்டை", "மூலம்", "பூராடம்", "உத்திராடம்", "திருவோணம்", "அவிட்டம்", "சதயம்", "பூரட்டாதி",
                   "உத்திரட்டாதி", "ரேவதி"],
        vara=["ஞாயிற்றுக்கிழமை", "திங்கட்கிழமை", "செவ்வாய்க்கிழமை", "புதன்கிழமை", "வியாழக்கிழமை",
              "வெள்ளிக்கிழமை", "சனிக்கிழமை"],
        month=["சித்திரை", "வைகாசி", "ஆனி", "ஆடி", "ஆவணி", "புரட்டாசி", "ஐப்பசி", "கார்த்திகை", "மார்கழி",
               "தை", "மாசி", "பங்குனி"],
        month_en=TA_MONTHS_EN,
        masam=" மாதம்", strip="", adhika="அதிக", pk={"Shukla": "சுக்ல பட்சம்", "Krishna": "கிருஷ்ண பட்சம்"},
        labels=dict(tithi="திதி", nakshatra="நட்சத்திரம்", sunrise="சூரிய உதயம்", sunset="சூரிய அஸ்தமனம்",
                    rahu="ராகு காலம்", yama="எமகண்டம்", gulika="குளிகை", festival="பண்டிகை", festivals="பண்டிகைகள்",
                    ekadashi="ஏகாதசி", ekadashi_dates="ஏகாதசி தேதிகள்", reminder="ஏகாதசி நினைவூட்டல்",
                    home_h1="உங்கள் நகரத்துக்கான தமிழ் பஞ்சாங்கம்", samvatsara="வருடம்", pradosham="பிரதோஷம்",
                    keep="தினசரி பஞ்சாங்கம் ஒரே தட்டலில்"),
        festivals=TA_FESTIVALS, solar=TA_SOLAR, new_year=("tamil-puthandu", "Tamil Puthandu"),
        fest_desc="Pongal, Tamil Puthandu, Vinayagar Chathurthi, Deepavali, Karthigai Deepam, Thai Poosam",
        about=("Every date and time is calculated for sunrise in your city. Months follow the Tamil solar calendar: "
               "a month begins on the day the Sun enters a new sign before sunset, otherwise on the next day. "
               "Full-moon star festivals such as Thai Poosam and Panguni Uthiram fall on the day that has both the "
               "nakshatra and the full moon in daylight, and Ekadashi follows the Smarta rules. Each city page compares its dates "
               "with Chennai."),
        holi=None, varalakshmi=("varalakshmi-vratam", "Varalakshmi Vratam", "வரலட்சுமி விரதம்"),
        sankranti=[("bhogi", "Bhogi", "போகி", -1), ("thai-pongal", "Thai Pongal", "தைப் பொங்கல்", 0),
                   ("mattu-pongal", "Mattu Pongal", "மாட்டுப் பொங்கல்", 1),
                   ("kaanum-pongal", "Kaanum Pongal", "காணும் பொங்கல்", 2)],
        day_before={},
    ),
    "ml": dict(
        code="ml", prefix="/malayalam", file="malayalam", en="Malayalam", native="മലയാളം", font="Anek Malayalam",
        font_fallback="Noto Sans Malayalam",
        site="Malayalam Panchangam", logo="മലയാളം പഞ്ചാംഗം", calendar="solar", solar_cut=0.6, ref_city="kochi",
        tithi=["പ്രഥമ", "ദ്വിതീയ", "തൃതീയ", "ചതുർഥി", "പഞ്ചമി", "ഷഷ്ഠി", "സപ്തമി", "അഷ്ടമി", "നവമി",
               "ദശമി", "ഏകാദശി", "ദ്വാദശി", "ത്രയോദശി", "ചതുർദശി"],
        purnima="പൗർണമി", amavasya="അമാവാസി",
        nakshatra=["അശ്വതി", "ഭരണി", "കാർത്തിക", "രോഹിണി", "മകയിരം", "തിരുവാതിര", "പുണർതം", "പൂയം",
                   "ആയില്യം", "മകം", "പൂരം", "ഉത്രം", "അത്തം", "ചിത്തിര", "ചോതി", "വിശാഖം", "അനിഴം",
                   "തൃക്കേട്ട", "മൂലം", "പൂരാടം", "ഉത്രാടം", "തിരുവോണം", "അവിട്ടം", "ചതയം", "പൂരുരുട്ടാതി",
                   "ഉത്രട്ടാതി", "രേവതി"],
        vara=["ഞായറാഴ്ച", "തിങ്കളാഴ്ച", "ചൊവ്വാഴ്ച", "ബുധനാഴ്ച", "വ്യാഴാഴ്ച", "വെള്ളിയാഴ്ച", "ശനിയാഴ്ച"],
        month=["മേടം", "ഇടവം", "മിഥുനം", "കർക്കടകം", "ചിങ്ങം", "കന്നി", "തുലാം", "വൃശ്ചികം", "ധനു", "മകരം",
               "കുംഭം", "മീനം"],
        month_en=ML_MONTHS_EN,
        masam=" മാസം", strip="", adhika="അധിക", pk={"Shukla": "ശുക്ലപക്ഷം", "Krishna": "കൃഷ്ണപക്ഷം"},
        labels=dict(tithi="തിഥി", nakshatra="നക്ഷത്രം", sunrise="സൂര്യോദയം", sunset="സൂര്യാസ്തമയം",
                    rahu="രാഹുകാലം", yama="യമകണ്ടം", gulika="ഗുളികകാലം", festival="വിശേഷം", festivals="വിശേഷങ്ങൾ",
                    ekadashi="ഏകാദശി", ekadashi_dates="ഏകാദശി തീയതികൾ", reminder="ഏകാദശി ഓർമ്മ",
                    home_h1="നിങ്ങളുടെ നഗരത്തിനായി മലയാളം പഞ്ചാംഗം", samvatsara="വർഷം", pradosham="പ്രദോഷം",
                    keep="ദിവസത്തെ പഞ്ചാംഗം ഒറ്റ ടാപ്പിൽ"),
        festivals=ML_FESTIVALS, solar=ML_SOLAR, new_year=("vishu", "Vishu"),
        fest_desc="Vishu, Onam, Ashtami Rohini, Vidyarambham, Thiruvathira, Makaravilakku",
        about=("Every date and time is calculated for sunrise in your city. Months follow the Kerala solar calendar: "
               "a month begins on the day the Sun enters a new sign before the end of the midday period, otherwise "
               "on the next day. Star festivals such as Onam fall on the day the nakshatra holds for more of the "
               "daytime, Vishu on the first sunrise after the Sun enters Mesha, and Ekadashi follows the Smarta rules. Each city page compares its "
               "dates with Kochi."),
        holi=None, varalakshmi=None, sankranti=[],
        day_before={"onam": ("uthradam", "Uthradam (first Onam)", "ഉത്രാടം")},
    ),
    "hi": dict(
        code="hi", prefix="/hindi", file="hindi", en="Hindi", native="हिन्दी", font="Anek Devanagari",
        font_fallback="Noto Sans Devanagari", site="Hindi Panchang", logo="हिंदी पंचांग", calendar="lunar",
        purnimanta=True, ref_city="delhi",
        tithi=["प्रतिपदा", "द्वितीया", "तृतीया", "चतुर्थी", "पंचमी", "षष्ठी", "सप्तमी", "अष्टमी", "नवमी",
               "दशमी", "एकादशी", "द्वादशी", "त्रयोदशी", "चतुर्दशी"],
        purnima="पूर्णिमा", amavasya="अमावस्या",
        nakshatra=["अश्विनी", "भरणी", "कृत्तिका", "रोहिणी", "मृगशिरा", "आर्द्रा", "पुनर्वसु", "पुष्य", "आश्लेषा",
                   "मघा", "पूर्वा फाल्गुनी", "उत्तरा फाल्गुनी", "हस्त", "चित्रा", "स्वाति", "विशाखा", "अनुराधा",
                   "ज्येष्ठा", "मूल", "पूर्वाषाढ़ा", "उत्तराषाढ़ा", "श्रवण", "धनिष्ठा", "शतभिषा", "पूर्वा भाद्रपद",
                   "उत्तरा भाद्रपद", "रेवती"],
        vara=["रविवार", "सोमवार", "मंगलवार", "बुधवार", "गुरुवार", "शुक्रवार", "शनिवार"],
        month=["चैत्र", "वैशाख", "ज्येष्ठ", "आषाढ़", "श्रावण", "भाद्रपद", "आश्विन", "कार्तिक", "मार्गशीर्ष",
               "पौष", "माघ", "फाल्गुन"],
        masam=" मास", strip="", adhika="अधिक", pk={"Shukla": "शुक्ल पक्ष", "Krishna": "कृष्ण पक्ष"},
        labels=dict(tithi="तिथि", nakshatra="नक्षत्र", sunrise="सूर्योदय", sunset="सूर्यास्त", rahu="राहुकाल",
                    yama="यमगण्ड", gulika="गुलिक काल", festival="त्योहार", festivals="त्योहार", ekadashi="एकादशी",
                    ekadashi_dates="एकादशी तिथियाँ", reminder="एकादशी याद", home_h1="आपके शहर का हिंदी पंचांग",
                    samvatsara="संवत्सर", pradosham="प्रदोष", keep="आज का पंचांग, एक टैप में"),
        festivals=HI_FESTIVALS, new_year=("chaitra-navratri", "Vikram Samvat {vs}"), vs_from="chaitra",
        fest_desc="Holi, Ram Navami, Raksha Bandhan, Janmashtami, Navratri, Dussehra, Karwa Chauth, Diwali",
        about=("Every date and time is calculated for sunrise in your city. Months are purnimanta, as in North India: "
               "each month ends on the full moon, so the dark fortnight carries the next month's name. Festivals follow "
               "North Indian custom, including Karwa Chauth, Chhath and Govardhan Puja, and Ekadashi follows the Smarta "
               "rules. Each city page compares its dates with Delhi."),
        holi=("Holi", "होली"), varalakshmi=None,
        sankranti=[("lohri", "Lohri", "लोहड़ी", -1), ("makar-sankranti", "Makar Sankranti", "मकर संक्रांति", 0)],
        day_before={},
    ),
    "gu": dict(
        code="gu", prefix="/gujarati", file="gujarati", en="Gujarati", native="ગુજરાતી", font="Anek Gujarati",
        font_fallback="Noto Sans Gujarati", site="Gujarati Panchang", logo="ગુજરાતી પંચાંગ", calendar="lunar",
        ref_city="ahmedabad",
        tithi=["પડવો", "બીજ", "ત્રીજ", "ચોથ", "પાંચમ", "છઠ", "સાતમ", "આઠમ", "નોમ", "દશમ", "અગિયારસ", "બારસ",
               "તેરસ", "ચૌદસ"],
        purnima="પૂનમ", amavasya="અમાસ",
        nakshatra=["અશ્વિની", "ભરણી", "કૃતિકા", "રોહિણી", "મૃગશીર્ષ", "આર્દ્રા", "પુનર્વસુ", "પુષ્ય", "આશ્લેષા",
                   "મઘા", "પૂર્વા ફાલ્ગુની", "ઉત્તરા ફાલ્ગુની", "હસ્ત", "ચિત્રા", "સ્વાતિ", "વિશાખા", "અનુરાધા",
                   "જ્યેષ્ઠા", "મૂળ", "પૂર્વાષાઢા", "ઉત્તરાષાઢા", "શ્રવણ", "ધનિષ્ઠા", "શતભિષા", "પૂર્વા ભાદ્રપદ",
                   "ઉત્તરા ભાદ્રપદ", "રેવતી"],
        vara=["રવિવાર", "સોમવાર", "મંગળવાર", "બુધવાર", "ગુરુવાર", "શુક્રવાર", "શનિવાર"],
        month=["ચૈત્ર", "વૈશાખ", "જેઠ", "અષાઢ", "શ્રાવણ", "ભાદરવો", "આસો", "કારતક", "માગશર", "પોષ", "મહા",
               "ફાગણ"],
        masam=" માસ", strip="", adhika="અધિક", pk={"Shukla": "સુદ", "Krishna": "વદ"},
        labels=dict(tithi="તિથિ", nakshatra="નક્ષત્ર", sunrise="સૂર્યોદય", sunset="સૂર્યાસ્ત", rahu="રાહુ કાળ",
                    yama="યમગંડ", gulika="ગુલિક કાળ", festival="તહેવાર", festivals="તહેવારો", ekadashi="એકાદશી",
                    ekadashi_dates="એકાદશી તારીખો", reminder="એકાદશી યાદ", home_h1="તમારા શહેર માટે ગુજરાતી પંચાંગ",
                    samvatsara="સંવત્સર", pradosham="પ્રદોષ", keep="આજનું પંચાંગ, એક ટૅપમાં"),
        festivals=GU_FESTIVALS, new_year=("bestu-varas", "Vikram Samvat {vs} (Bestu Varas)"), vs_from="kartika",
        fest_desc="Uttarayan, Holi, Janmashtami, Navratri, Dussehra, Diwali, Bestu Varas, Labh Pancham",
        about=("Every date and time is calculated for sunrise in your city. Months are amanta, as in Gujarat, and the "
               "Vikram Samvat year begins with Bestu Varas, the day after Diwali. Festivals follow Gujarati custom, "
               "including Uttarayan, Kali Chaudas and Labh Pancham, and Ekadashi follows the Smarta rules. Each city "
               "page compares its dates with Ahmedabad."),
        holi=("Dhuleti (Holi)", "ધુળેટી"), varalakshmi=None,
        sankranti=[("uttarayan", "Uttarayan (Makar Sankranti)", "ઉત્તરાયણ", 0),
                   ("vasi-uttarayan", "Vasi Uttarayan", "વાસી ઉત્તરાયણ", 1)],
        day_before={},
    ),
}


for _code, _lang in LANGS.items():
    _lang.update(rashi=RASHI[_code], daily=DAILY[_code], daily_en=DAILY["en"], rashi_en=SIGNS, rashi_west=SIGNS_WESTERN)
    _own = {"rahu": _lang["labels"]["rahu"], "yamagandam": _lang["labels"]["yama"], "gulika": _lang["labels"]["gulika"], **_lang["daily"]}
    _lang["periods"] = [[key, q, en, _own.get(key, en)] for key, q, en in PERIODS]


def tithi_native(L: dict, idx: int) -> str:
    if idx == 14:
        return L["purnima"]
    if idx == 29:
        return L["amavasya"]
    return L["tithi"][idx % 15]


def localize_day(day: dict, L: dict, solar: tuple[int, int] | None = None) -> dict:
    """A public day record with native names for language L (the computed record carries Telugu)."""
    r = {k: v for k, v in day.items() if k != "_jd"}
    if L["code"] == "te":
        return r
    r["vara"] = dict(r["vara"], te=L["vara"][r["weekday"]])
    if L.get("vara_alt"):
        r["vara"]["en"] = L["vara_alt"][r["weekday"]]
    r["tithi"] = [dict(t, te=tithi_native(L, t["idx"])) for t in r["tithi"]]
    r["nakshatra"] = [dict(n, te=L["nakshatra"][n["idx"]]) for n in r["nakshatra"]]
    if L["calendar"] == "lunar":
        m = r["month"]["idx"]
        if L.get("purnimanta") and r["paksha"] == "Krishna":
            m = (m + 1) % 12  # purnimanta: the dark fortnight belongs to the next month
            r["month"] = dict(r["month"], idx=m, en=MONTH_EN[m])
        r["month"] = dict(r["month"], te=L["month"][m])
    elif solar is not None:
        r["month"] = {"idx": solar[0], "en": L["month_en"][solar[0]], "te": L["month"][solar[0]], "adhika": False,
                      "day": solar[1]}
    return r


def masam(L: dict, native: str) -> str:
    if L["strip"] and native.endswith(L["strip"]):
        native = native[:-len(L["strip"])]
    return native + L["masam"]


def client_labels(L: dict) -> dict:
    """What static/app.js needs to draw the leaf in language L."""
    return dict(code=L["code"], en=L["en"], latin=bool(L.get("latin")), font=L["font"], masam=L["masam"], strip=L["strip"],
                adhika=L["adhika"], pk=L["pk"], labels=L["labels"], daily=L["daily"], daily_en=L["daily_en"],
                rashi=L["rashi"], rashi_en=L["rashi_en"], rashi_west=L["rashi_west"],
                periods=L["periods"], mu=muhurta_config(L["code"]))
