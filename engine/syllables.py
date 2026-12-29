"""The first sound of a name (namakshara) for each pada of the 27 birth stars.

The table was compared in December 2026 across Wikipedia's list of nakshatras and the lists of onlinejyotish.com (English,
Hindi, Telugu, Tamil), vedicfeed.com and daanyam.in. They differ in vowel length and in the places the guide names: Shravana,
where other books have Ju, Je, Jo and Gha, and Mula and Purva Ashadha, where some have Ba for Bha.
"""
from .panchang import NAK_EN

# Devanagari and English, Ashwini to Revati, padas 1 to 4
_DEVA = """चु चे चो ला|ली लू ले लो|अ ई उ ए|ओ वा वी वु|वे वो का की|कु घ ङ छ|के को हा ही|हु हे हो डा|डी डू डे डो
मा मी मू मे|मो टा टी टू|टे टो पा पी|पू ष ण ठ|पे पो रा री|रू रे रो ता|ती तू ते तो|ना नी नू ने|नो या यी यू
ये यो भा भी|भू धा फा ढा|भे भो जा जी|खी खू खे खो|गा गी गू गे|गो सा सी सू|से सो दा दी|दू थ झ ञ|दे दो चा ची"""
_EN = """Chu Che Cho La|Li Lu Le Lo|A I U E|O Va Vi Vu|Ve Vo Ka Ki|Ku Gha Nga Chha|Ke Ko Ha Hi|Hu He Ho Da|Di Du De Do
Ma Mi Mu Me|Mo Ta Ti Tu|Te To Pa Pi|Pu Sha Na Tha|Pe Po Ra Ri|Ru Re Ro Ta|Ti Tu Te To|Na Ni Nu Ne|No Ya Yi Yu
Ye Yo Bha Bhi|Bhu Dha Pha Dha|Bhe Bho Ja Ji|Khi Khu Khe Kho|Ga Gi Gu Ge|Go Sa Si Su|Se So Da Di|Du Tha Jha Nya|De Do Cha Chi"""
# Tamil writes several of these sounds with one letter
_TA = """சு சே சோ லா|லீ லூ லே லோ|அ ஈ உ ஏ|ஓ வா வீ வு|வே வோ கா கீ|கு க ங ச|கே கோ ஹா ஹீ|ஹு ஹே ஹோ டா|டீ டூ டே டோ
மா மீ மூ மே|மோ டா டீ டூ|டே டோ பா பீ|பூ ஷ ண ட|பே போ ரா ரீ|ரூ ரே ரோ தா|தீ தூ தே தோ|நா நீ நூ நே|நோ யா யீ யூ
யே யோ பா பீ|பூ தா பா டா|பே போ ஜா ஜீ|கீ கூ கே கோ|கா கீ கூ கே|கோ ஸா ஸீ ஸூ|ஸே ஸோ தா தீ|தூ த ஜ ஞ|தே தோ சா சீ"""


def _rows(text: str) -> list[list[str]]:
    rows = [r.split() for r in text.replace("\n", "|").split("|")]
    assert len(rows) == len(NAK_EN) and all(len(r) == 4 for r in rows)
    return rows


EN, DEVA = _rows(_EN), _rows(_DEVA)
# the other scripts lie in Unicode in the same order as Devanagari
_SHIFT = {"gu": 0x180, "te": 0x300, "kn": 0x380, "ml": 0x400}


def own(code: str) -> list[list[str]]:
    """The table in a language's script; Devanagari for English and Hindi pages."""
    if code == "ta":
        return _rows(_TA)
    return [[s.translate({ord(c): ord(c) + _SHIFT.get(code, 0) for c in s}) for s in r] for r in DEVA]


def table() -> list[tuple[str, list[tuple[str, str]]]]:
    """(star, [(Devanagari, English) for each pada]), for the naming guide."""
    return [(n, list(zip(d, e))) for n, d, e in zip(NAK_EN, DEVA, EN)]
