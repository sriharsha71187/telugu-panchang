"""Make a 12-20 second vertical video (YouTube Short) of today's panchangam (Telugu, Tamil, Kannada or
Malayalam, rotating by day) from the site's engine.

    python tools/shorts.py [YYYY-MM-DD] [out.mp4]

Date defaults to today in US Eastern time. Needs Pillow with raqm (for Telugu shaping), numpy, and ffmpeg
on PATH or the imageio-ffmpeg package. Fonts (Anek Telugu, Fraunces: SIL OFL) are fetched from the
google/fonts repository on first use. Writes the video and prints a JSON line with title and description.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import wave
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine.cities import CITIES  # noqa: E402
from engine.festivals import all_events  # noqa: E402
from engine.insights import REF_CITIES  # noqa: E402
from engine.lang import LANGS, localize_day  # noqa: E402
from engine.panchang import compute_day  # noqa: E402

W, H, FPS, SECS = 1080, 1920, 30, 15
TURMERIC, LEAF, INK, MUTED, RED, GREEN, RULE = "#f4c247", "#fffcf3", "#2a1608", "#6b5640", "#b8261a", "#1d5a39", "#e3d3b2"
FONT_DIR = Path(os.environ.get("SHORTS_FONTS", Path.home() / ".cache" / "nripanchang-fonts"))
FONTS = {"te": "ofl/anektelugu/AnekTelugu%5Bwdth,wght%5D.ttf", "kn": "ofl/anekkannada/AnekKannada%5Bwdth,wght%5D.ttf",
         "ta": "ofl/anektamil/AnekTamil%5Bwdth,wght%5D.ttf", "ml": "ofl/anekmalayalam/AnekMalayalam%5Bwdth,wght%5D.ttf",
         "hi": "ofl/anekdevanagari/AnekDevanagari%5Bwdth,wght%5D.ttf", "gu": "ofl/anekgujarati/AnekGujarati%5Bwdth,wght%5D.ttf",
         "num": "ofl/fraunces/Fraunces%5BSOFT,WONK,opsz,wght%5D.ttf"}
# The video's language rotates by day so all four communities get Shorts. "te" in font() means "the native script".
# Hindi and Gujarati join automatically once engine/lang.py defines them.
N_CITIES, N_LANGS = len(CITIES), len(LANGS)
ROTATION = [c for c in ["te", "ta", "kn", "ml", "hi", "gu"] if c in LANGS]
TODAY_NATIVE = {"te": "నేటి పంచాంగం", "kn": "ಇಂದಿನ ಪಂಚಾಂಗ", "ta": "இன்றைய பஞ்சாங்கம்", "ml": "ഇന്നത്തെ പഞ്ചാംഗം",
                "hi": "आज का पंचांग", "gu": "આજનું પંચાંગ"}
CUR = {"L": LANGS["te"]}
# Label for "today". Slot runs after noon Pacific render tomorrow's date, so they pass SHORTS_DAY_LABEL="Tue Dec 22"
# and every "today" on cards, titles and captions becomes that date (self-review timing rule, 2026-12-21).
DAY_WORD = os.environ.get("SHORTS_DAY_LABEL", "Today")
LANG_NAMES = {"te": "Telugu", "ta": "Tamil", "kn": "Kannada", "ml": "Malayalam", "hi": "Hindi", "gu": "Gujarati", "en": "English"}


def dayify(text: str) -> str:
    """Swap 'today' wording for the date label when a run renders another day."""
    if DAY_WORD == "Today" or not isinstance(text, str):
        return text
    text = re.sub(r"Rahu Kalam today \([^)]*\)", f"Rahu Kalam, {DAY_WORD},", text)
    for code, native in TODAY_NATIVE.items():
        text = text.replace(native, native.split()[-1])
    for a, b in (("Today's Panchangam", f"Panchangam · {DAY_WORD}"), ("Today's panchangam", f"Panchangam · {DAY_WORD}"),
                 ("Today's Rahu Kalam", f"Rahu Kalam, {DAY_WORD}"), ("Rahu Kalam today", f"Rahu Kalam · {DAY_WORD}"),
                 ("Panchangam today", f"Panchangam, {DAY_WORD}"), ("panchangam today", f"panchangam, {DAY_WORD}"),
                 ("start earliest today?", f"start earliest on {DAY_WORD}?"), ("start first today?", f"start first on {DAY_WORD}?"),
                 ("earliest today,", f"earliest on {DAY_WORD},"), ("puja today", "puja"), ("Today:", f"{DAY_WORD}:")):
        text = text.replace(a, b)
    return text


def other_langs_line(code: str) -> str:
    """'Also available in ...' (founder ask 2026-12-22: every post names the other languages)."""
    names = [LANG_NAMES[c] for c in LANG_NAMES if c != code and c in LANGS]
    return "Also available in " + ", ".join(names[:-1]) + " and " + names[-1] + ": nripanchang.com"


def site_url(campaign: str) -> str:
    return f"https://nripanchang.com{CUR['L']['prefix']}/?utm_source=youtube&utm_medium=shorts&utm_campaign={campaign}"
MAIN = "dallas-tx"  # tithi/nakshatra end times are shown for US Central, and labelled so
RAHU_CITIES = ["san-jose-ca", "dallas-tx", "chicago-il", "edison-nj", "toronto-on"]
SHORT_NAME = {"san-jose-ca": "Bay Area", "dallas-tx": "Dallas", "chicago-il": "Chicago", "edison-nj": "New Jersey",
              "toronto-on": "Toronto"}


def font(kind: str, size: int, weight: str = "Regular") -> ImageFont.FreeTypeFont:
    if kind == "te":
        kind = CUR["L"]["code"]
    p = FONT_DIR / Path(FONTS[kind]).name
    if not p.exists():
        FONT_DIR.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve("https://raw.githubusercontent.com/google/fonts/main/" + FONTS[kind], p)
    f = ImageFont.truetype(str(p), size, layout_engine=ImageFont.Layout.RAQM)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    f.weight_name = weight
    return f


def data_for(d: date) -> dict:
    by = {c.slug: c for c in CITIES}
    main = by[MAIN]
    days = [compute_day(main, d + timedelta(n - 5)) for n in range(70)]
    L = CUR["L"]
    today = localize_day(days[5], L)
    upcoming = [dict(e, date=days[e["i"]]["date"], days=e["i"] - 5) for e in all_events(days, main.tz, L)
                if e["i"] >= 5 and e["kind"] in ("festival", "ekadashi")]
    upcoming.sort(key=lambda e: e["i"])
    rahu = [(SHORT_NAME[s], compute_day(by[s], d)["rahu"]) for s in RAHU_CITIES]
    return dict(d=d, day=today, next=upcoming[0] if upcoming else None, rahu=rahu)


def centered(dr: ImageDraw.ImageDraw, y: int, text: str, f, fill, x0: int = 0, x1: int = W) -> int:
    l, t, r, b = dr.textbbox((0, 0), text, font=f)
    room = (x1 - x0) - (120 if x1 - x0 >= W - 10 else 0)
    if r - l > room and hasattr(f, "weight_name"):  # long native words (Tamil, Malayalam): shrink to fit
        f2 = f.font_variant(size=max(10, int(f.size * room / (r - l))))
        try:
            f2.set_variation_by_name(f.weight_name)
        except Exception:
            pass
        f = f2
        l, t, r, b = dr.textbbox((0, 0), text, font=f)
    dr.text(((x0 + x1 - (r - l)) / 2 - l, y), text, font=f, fill=fill)
    return y + (b - t)


def leaf(header: str) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    """Turmeric page with a cream calendar leaf and a red header strip, like the site."""
    header = dayify(header)
    im = Image.new("RGB", (W, H), TURMERIC)
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((70, 230, W - 70, H - 330), 18, fill=LEAF)
    dr.rounded_rectangle((70, 230, W - 70, 400), 18, fill=RED)
    dr.rectangle((70, 380, W - 70, 400), fill=RED)
    for x in range(110, W - 100, 46):  # tear-off perforation
        dr.ellipse((x, 214, x + 14, 228), fill=INK)
    centered(dr, 270, header, font("num", 70, "SemiBold"), LEAF)
    centered(dr, 120, "NRI Panchang", font("num", 60, "Bold"), INK)
    centered(dr, H - 280, "nripanchang.com", font("num", 64, "Bold"), INK)
    centered(dr, H - 190, f"Panchangam for {N_CITIES} cities outside India", font("num", 40), INK)
    return im, dr


def scenes(x: dict) -> list[Image.Image]:
    d, day = x["d"], x["day"]
    t, n = day["tithi"][0], day["nakshatra"][0]
    te, num = (lambda s, w="Medium": font("te", s, w)), (lambda s, w="Regular": font("num", s, w))
    out = []

    im, dr = leaf("Today's Panchangam")
    centered(dr, 470, day["vara"]["te"], te(84, "SemiBold"), INK)
    centered(dr, 600, d.strftime("%A"), num(56), MUTED)
    centered(dr, 690, str(d.day), num(330, "Bold"), RED)
    centered(dr, 1080, d.strftime("%B %Y"), num(72, "SemiBold"), INK)
    L = CUR["L"]
    if L["calendar"] == "lunar":
        centered(dr, 1210, f"{day['month']['te']} · {L['pk'][day['paksha']]}", te(66), GREEN)
        centered(dr, 1310, f"{day['month']['en']} {day['paksha']} Paksha", num(46), MUTED)
    else:  # solar months need the solar ingress; the paksha is enough here
        centered(dr, 1210, L["pk"][day["paksha"]], te(66), GREEN)
        centered(dr, 1310, f"{day['paksha']} Paksha", num(46), MUTED)
    out.append(im)

    im, dr = leaf("Tithi & Nakshatra")
    centered(dr, 470, f"{CUR['L']['labels']['tithi']}  ·  Tithi", te(52), MUTED)
    centered(dr, 550, t["te"], te(130, "SemiBold"), RED)
    centered(dr, 720, f"{t['en']} till {t['end']}", num(56, "Medium"), INK)
    dr.line((160, 860, W - 160, 860), fill=RULE, width=4)
    centered(dr, 900, f"{CUR['L']['labels']['nakshatra']}  ·  Nakshatra", te(52), MUTED)
    centered(dr, 980, n["te"], te(130, "SemiBold"), GREEN)
    centered(dr, 1150, f"{n['en']} till {n['end']}", num(56, "Medium"), INK)
    centered(dr, 1300, f"Sunrise {day['sunrise']} · Sunset {day['sunset']}", num(44), MUTED)
    centered(dr, 1370, "Times for Dallas (US Central)", num(40), MUTED)
    out.append(im)

    im, dr = leaf("Rahu Kalam today")
    centered(dr, 460, CUR["L"]["labels"]["rahu"], te(96, "SemiBold"), RED)
    centered(dr, 590, "Avoid starting new work in this window", num(40), MUTED)
    y = 690
    for city, span in x["rahu"]:
        dr.text((140, y), city, font=num(48, "SemiBold"), fill=INK)
        r = dr.textbbox((0, 0), span, font=num(46))
        dr.text((W - 140 - (r[2] - r[0]), y + 2), span, font=num(46), fill=INK)
        dr.line((140, y + 100, W - 140, y + 100), fill=RULE, width=3)
        y += 130
    centered(dr, y + 30, "Local time in each city", num(40), MUTED)
    out.append(im)

    im, dr = leaf("Coming up")
    e = x["next"]
    if e:
        when = "Today" if e["days"] == 0 else "Tomorrow" if e["days"] == 1 else f"In {e['days']} days"
        centered(dr, 500, when, num(110, "Bold"), RED)
        centered(dr, 700, e["te"], te(100, "SemiBold"), INK)
        centered(dr, 860, e["en"], num(64, "SemiBold"), INK)
        centered(dr, 960, date.fromisoformat(e["date"]).strftime("%A, %B ") + str(date.fromisoformat(e["date"]).day),
                 num(52), MUTED)
    centered(dr, 1150, "Your city's exact times", num(56, "SemiBold"), GREEN)
    centered(dr, 1230, "free, no sign-up", num(46), MUTED)
    out.append(im)
    return out


SA = 146.83  # D3, a common tanpura pitch
def _tanpura(t: np.ndarray, secs: float) -> np.ndarray:
    """Four strings (Pa, Sa, Sa, low Sa) plucked in turn; the jawari bridge makes upper harmonics bloom."""
    out = np.zeros_like(t)
    strings = [SA * 0.75, SA, SA, SA / 2]
    for k, f in enumerate(strings):
        for start in np.arange(k * 0.55, secs, 2.2):
            m = t >= start
            tt = t[m] - start
            tone = np.zeros_like(tt)
            for h in range(1, 16):
                bloom = (1 - np.exp(-tt * (1.5 + 0.25 * h))) * np.exp(-tt / (3.2 - 0.12 * h))
                tone += bloom / h ** 0.9 * np.sin(2 * np.pi * f * h * tt * (1 + 0.0004 * h))
            out[m] += tone
    return out


def _bell(t: np.ndarray, at: float) -> np.ndarray:
    """A small temple bell: inharmonic partials with long decays."""
    tt = np.clip(t - at, 0, None)
    on = (t >= at).astype(float)
    f = 2 * SA * 2
    parts = [(1, 1.0, 3.5), (2.76, 0.5, 2.2), (5.40, 0.25, 1.2), (8.93, 0.12, 0.7), (1.003, 0.6, 3.5)]
    return on * sum(a * np.exp(-tt / d) * np.sin(2 * np.pi * f * r * tt) for r, a, d in parts)


# Real recordings of traditional instruments, free to use: CC0 / public domain, or CC BY with the credit
# line below (it goes into every caption and description). Wikimedia Commons files are fetched through
# Special:FilePath, Freesound ones from their public preview. start = a steady 25 s+ stretch chosen by
# loudness and checked for talking. langs = the communities each one fits; "en" gets a pan-Indian mix.
COMMONS = "https://commons.wikimedia.org/wiki/Special:FilePath/"
FS = "https://cdn.freesound.org/previews/"
TRACKS = {
    # veena (Commons, CC0)
    "veena-pranatarthi": (COMMONS + "Pranatarthi_Haram_by_Veena_Raja_Rao_and_Veena_Gopala_Rao.ogg", 149,
                          "Pranatarthi Haram, Veena Raja Rao and Veena Gopala Rao (veena)", "CC0, Wikimedia Commons", "te en"),
    "veena-haratanaya": (COMMONS + "Veena_Kinhal_-_01_-_Haratanaya_Sree.ogg", 227,
                         "Haratanaya Sree, Veena Kinhal (veena)", "CC0, Wikimedia Commons", "kn te"),
    "veena-nilotpala": (COMMONS + "Shri_Nilotpala_Nayike,_rendered_on_the_Veena_by_L_Ramakishnan.ogg", 261,
                        "Shri Nilotpala Nayike, L Ramakrishnan (veena)", "CC0, Wikimedia Commons", "kn ml"),
    "veena-kiravani": (COMMONS + "Kiravani-L_Ramakrishnan.ogg", 746,
                       "Kiravani, L Ramakrishnan (veena)", "CC0, Wikimedia Commons", "ml kn"),
    "veena-viriboni": (COMMONS + "Viriboni,_rendered_on_the_Veena.ogg", 10,
                       "Viriboni, Pushpa Srivatsan (veena)", "CC0, Wikimedia Commons", "te"),
    # Carnatic concerts, Chennai / Hyderabad (CompMusic recordings by Xavier Serra, CC BY 4.0)
    "venu-flute": (FS + "125/125852_43-hq.mp3", 176,
                   "Venu flute alapana, T Sashidhar, Music Academy Madras, rec. Xavier Serra", "CC BY 4.0, freesound.org/s/125852", "ta en kn ml hi gu"),
    "flute-violin-mridangam": (FS + "125/125851_43-hq.mp3", 407,
                               "T Sashidhar (flute), V V Ravi (violin), R Ramesh (mridangam), rec. Xavier Serra",
                               "CC BY 4.0, freesound.org/s/125851", "kn te"),
    "violin-ravi": (FS + "125/125854_43-hq.mp3", 207,
                    "Violin alapana, V V Ravi, Music Academy Madras, rec. Xavier Serra", "CC BY 4.0, freesound.org/s/125854", "ta ml"),
    "violin-vasu": (FS + "125/125856_43-hq.mp3", 182,
                    "Violin Vasu, raga improvisation at IIIT Hyderabad, rec. Xavier Serra", "CC BY 4.0, freesound.org/s/125856", "te"),
    "violin-sowmya": (FS + "125/125977_43-hq.mp3", 15,
                      "Violin solo in an S Sowmya concert, IIT Madras, rec. Xavier Serra", "CC BY 4.0, freesound.org/s/125977", "ml"),
    "mridangam-kanjira": (FS + "125/125976_43-hq.mp3", 253,
                          "Mridangam and kanjira, S Sowmya concert, IIT Madras, rec. Xavier Serra", "CC BY 4.0, freesound.org/s/125976", "ta"),
    "mridangam-akshay": (FS + "180/180613_43-hq.mp3", 165,
                         "Mridangam solo, Akshay Anantapadmanabhan, Chennai, rec. Xavier Serra", "CC BY 4.0, freesound.org/s/180613", "kn"),
    "violin-lavanya": (COMMONS + "Kharaharapriya.wav", 55,
                       "Kharaharapriya on violin, Lavanya Kothandaraman, Mylapore", "CC BY 3.0, Wikimedia Commons", "ta"),
    # temple and festival music
    "nadaswaram-temple": (FS + "125/125857_43-hq.mp3", 30,
                          "Nadaswaram and thavil at a Chennai temple, rec. Xavier Serra", "CC BY 4.0, freesound.org/s/125857", "ta en"),
    "nadaswaram-temple2": (FS + "125/125858_43-hq.mp3", 5,
                           "Nadaswaram and thavil at a Chennai temple, rec. Xavier Serra", "CC BY 4.0, freesound.org/s/125858", "ta"),
    "nadaswaram-wedding": (FS + "320/320245_43-hq.mp3", 122,
                           "Wedding nadaswaram and thavil, Chennai, rec. Xavier Serra", "CC BY 4.0, freesound.org/s/320245", "ta te"),
    "nadaswaram-gangireddu": (FS + "683/683487_3335721-hq.mp3", 41,
                              "Nadaswaram with the Gangireddu / Kole Basava ox, Bengaluru", "CC BY 4.0, freesound.org/s/683487", "kn te"),
    "thavil-nadaswaram-deeparadhana": (COMMONS + "Thakil_%26_Nadaswaram_during_temple_Deeparadhana.ogg", 188,
                                       "Thakil and nadaswaram at temple deeparadhana, rec. Vis M", "CC BY 4.0, Wikimedia Commons", "ml"),
    "chenda-melam": (COMMONS + "Chenda_melam_at_temple_02.ogg", 404,
                     "Chenda melam at a Kerala temple, rec. Vis M", "CC BY 4.0, Wikimedia Commons", "ml en"),
    # Hindustani and North / West Indian
    "sitar-alap": (FS + "125/125985_43-hq.mp3", 102,
                   "Sitar alap, Sourav Ganguly, ITC Sangeet Research Academy, rec. Xavier Serra", "CC BY 4.0, freesound.org/s/125985", "hi gu en"),
    "tabla-talwalkar": (FS + "125/125995_43-hq.mp3", 110,
                        "Tabla, Pandit Suresh Talwalkar with pakhawaj and harmonium, rec. Xavier Serra", "CC BY 4.0, freesound.org/s/125995", "hi gu"),
    "tabla-talwalkar2": (FS + "125/125997_43-hq.mp3", 107,
                         "Tabla, Pandit Suresh Talwalkar with pakhawaj and harmonium, rec. Xavier Serra", "CC BY 4.0, freesound.org/s/125997", "hi gu"),
    "dhol-tasha": (FS + "712/712286_6742895-hq.mp3", 298,
                   "Dhol tasha, Thane, Maharashtra, rec. prospekt42", "CC0, freesound.org/s/712286", "gu hi en"),
}


def track_pool(lang: str) -> list:
    return [k for k, v in TRACKS.items() if lang in v[4].split()] or list(TRACKS)


def track_for(d: date, lang: str | None = None):
    # A different recording for each post of the day (SHORTS_SLOT 0, 1, 2), walking through the community's
    # pool day by day, so neither Instagram nor viewers hear the same audio again soon. SHORTS_TRACK forces one.
    lang = lang or CUR["L"]["code"]
    key = os.environ.get("SHORTS_TRACK")
    if key not in TRACKS:
        pool = track_pool(lang)
        key = pool[(d.toordinal() * 3 + int(os.environ.get("SHORTS_SLOT", "0"))) % len(pool)]
    return (key,) + TRACKS[key]


def music(path: Path, secs: float, d: date) -> str:
    """Write the post's music to path (wav). Returns a credit line, or "" when the synthesized tanpura was used."""
    key, url, start, credit, lic, _ = track_for(d)
    cache = FONT_DIR / ("music-" + key + Path(url.split("?")[0]).suffix.replace("%26", ""))
    old = FONT_DIR / url.rsplit("/", 1)[-1]  # files cached under their Commons name by earlier versions
    if not cache.exists() and old.exists():
        cache = old
    try:
        if not cache.exists():
            req = urllib.request.Request(url, headers={"User-Agent": "nripanchang-shorts/1.0 (https://nripanchang.com)"})
            data = urllib.request.urlopen(req, timeout=90).read()
            FONT_DIR.mkdir(parents=True, exist_ok=True)
            cache.write_bytes(data)
        subprocess.run([ffmpeg_bin(), "-y", "-loglevel", "error", "-ss", str(start), "-t", f"{secs:.2f}", "-i", str(cache),
                        "-af", f"highpass=f=40,loudnorm=I=-16:TP=-1.5,afade=t=in:d=0.5,afade=t=out:st={max(0, secs - 1.5):.2f}:d=1.5",
                        "-ac", "2", "-ar", "44100", str(path)], check=True)
        print(f"music: {key}", file=sys.stderr)
        return f"Music: {credit} ({lic})"
    except Exception as exc:  # offline or blocked: fall back to the tanpura alone
        print(f"music fallback ({key}): {exc}", file=sys.stderr)
        drone(path, secs)
        return ""


def drone(path: Path, secs: float, sr: int = 44100) -> None:
    """Fallback background music, synthesized here: tanpura and a temple bell at the start."""
    t = np.arange(int(secs * sr)) / sr
    def norm(x):
        return x / max(1e-9, np.abs(x).max())
    out = norm(_tanpura(t, secs)) + 0.25 * norm(_bell(t, 0.05))
    out *= np.minimum(1, np.minimum(t / 0.05, (secs - t) / 1.5))
    pcm = (np.clip(norm(out) * 0.7, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(sr), w.writeframes(pcm.tobytes())


def ffmpeg_bin() -> str:
    if shutil.which("ffmpeg"):
        return "ffmpeg"
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


# ---------- formats ----------
# Research notes (Dec 2026): hook in the first 1-2 s, 15-30 s, loopable, on-screen text (most watch muted),
# 2-3 hashtags, regional-language words in titles (+14% views on temple channels), festival uploads within
# 3 days (+23% views), and for Reels: watch time, likes per reach and DM sends ("send this to your family").
GROUPS = [("USA", "dallas-tx"), ("Canada", "toronto-on"), ("UK", "london-uk"), ("Gulf", "dubai-uae"),
          ("Singapore", "singapore"), ("Australia", "sydney-au")]
RACE = [("Bay Area", "san-jose-ca"), ("Dallas", "dallas-tx"), ("New Jersey", "edison-nj"),
        ("Toronto", "toronto-on"), ("London", "london-uk"), ("Dubai", "dubai-uae"), ("Sydney", "sydney-au")]


def ease(p: float) -> float:
    p = min(1.0, max(0.0, p))
    return 1 - (1 - p) ** 3


def mix(c1: str, c2: str, a: float) -> tuple:
    a = min(1.0, max(0.0, a))
    h = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
    return tuple(round(u + (v - u) * a) for u, v in zip(h(c1), h(c2)))


def pop(dr, y, text, f, fill, t, t0, bg=LEAF, dur=0.35, rise=40, x0=0, x1=W):
    """Text that fades in from the background colour while rising a little."""
    text = dayify(text)
    if t < t0:
        return
    a = ease((t - t0) / dur)
    centered(dr, int(y + (1 - a) * rise), text, f, mix(bg, fill, a), x0, x1)


def event_groups(name: str, d: date) -> list[tuple[str, date]]:
    by = {c.slug: c for c in CITIES}
    out = []
    for label, slug in GROUPS:
        c = by[slug]
        days = [compute_day(c, d + timedelta(n - 5)) for n in range(14)]
        hit = [days[e["i"]]["date"] for e in all_events(days, c.tz, CUR["L"]) if e["en"] == name]
        if hit:
            out.append((label, date.fromisoformat(hit[0])))
    return out


def fmt_event(x: dict):
    """When a festival or Ekadashi is 0-2 days away: the same day falls on different dates by country."""
    e, d = x["next"], x["d"]
    groups = event_groups(e["en"], d)
    usa = dict(groups).get(comm()["home"], date.fromisoformat(e["date"]))
    gap = (usa - d).days
    when = "is today" if gap == 0 else "is tomorrow" if gap == 1 else "is in 2 days"
    differs = len({g[1] for g in groups}) > 1
    te, num = (lambda s, w="Medium": font("te", s, w)), (lambda s, w="Regular": font("num", s, w))

    def hook(t):
        im = Image.new("RGB", (W, H), TURMERIC); dr = ImageDraw.Draw(im)
        pop(dr, 640, e["te"], te(120, "SemiBold"), RED, t, 0.0, TURMERIC)
        pop(dr, 840, e["en"], num(84, "Bold"), INK, t, 0.15, TURMERIC)
        pop(dr, 960, when + " " + comm()["where"], num(66, "Medium"), INK, t, 0.4, TURMERIC)
        if differs:
            pop(dr, 1180, "...but not everywhere.", num(86, "Bold"), RED, t, 1.1, TURMERIC)
        return im

    def table(t):
        im, dr = leaf(e["en"]); y = 480
        pop(dr, 470, "Which day is it for you?", num(60, "SemiBold"), INK, t, 0.0)
        y = 610
        for k, (label, dt) in enumerate(groups):
            t0 = 0.35 + 0.45 * k
            if t >= t0:
                a = ease((t - t0) / 0.35); dx = int((1 - a) * 120)
                col = GREEN if dt == usa else RED
                dr.text((140 + dx, y), label, font=num(56, "SemiBold"), fill=mix(LEAF, INK, a))
                s = dt.strftime("%a %b ") + str(dt.day)
                r = dr.textbbox((0, 0), s, font=num(56, "Bold"))
                dr.text((W - 140 - (r[2] - r[0]) + dx, y), s, font=num(56, "Bold"), fill=mix(LEAF, col, a))
                dr.line((140, y + 100, W - 140, y + 100), fill=mix(LEAF, RULE, a), width=3)
            y += 125
        pop(dr, y + 30, "Local dates, by local sunrise", num(44), MUTED, t, 0.35 + 0.45 * len(groups))
        return im

    def why(t):
        im, dr = leaf("Why the dates differ")
        # a sun rising over a horizon line
        a = ease(t / 2.0); cy = int(900 - 260 * a)
        dr.ellipse((W // 2 - 110, cy - 110, W // 2 + 110, cy + 110), fill=mix(LEAF, "#e8902a", min(1, t * 2)))
        dr.rectangle((70, 900, W - 70, 1000), fill=LEAF)
        dr.line((140, 900, W - 140, 900), fill=INK, width=6)
        pop(dr, 960, "A tithi is counted at", num(60, "Medium"), INK, t, 0.6)
        pop(dr, 1040, "YOUR sunrise,", num(84, "Bold"), RED, t, 1.0)
        pop(dr, 1150, "not India's.", num(84, "Bold"), INK, t, 1.4)
        pop(dr, 1300, "India-based calendars can be a day off abroad.", num(40), MUTED, t, 2.0)
        return im

    def cta(t):
        im = Image.new("RGB", (W, H), INK); dr = ImageDraw.Draw(im)
        pop(dr, 560, "Send this to your", num(76, "Medium"), LEAF, t, 0.0, INK)
        pop(dr, 660, "family group", num(110, "Bold"), TURMERIC, t, 0.2, INK)
        pop(dr, 1000, "Your city's exact date and times", num(54), LEAF, t, 0.7, INK)
        pop(dr, 1090, "nripanchang.com", num(96, "Bold"), TURMERIC, t, 0.9, INK)
        pop(dr, 1240, f"{N_CITIES} cities · {N_LANGS} languages · free", num(38), "#e8d9bd", t, 1.2, INK)
        return im

    segs = [(2.6, hook), (5.2 if differs else 3.5, table)]
    if differs:
        segs.append((4.0, why))
    segs.append((3.4, cta))
    us_s, other = usa.strftime("%b ") + str(usa.day), [g for g in groups if g[1] != usa]
    if other:
        o = other[0][1]
        title = f"{e['en']}: {comm()['home']} {us_s}, but {' & '.join(sorted((g for g, _ in other), key=['UK', 'Australia', 'Gulf', 'Singapore', 'Canada', 'USA'].index)[:2])} {o.strftime('%b ')}{o.day} | {e['te']} #shorts"
    else:
        title = f"{e['en']} {usa.year}: {usa.strftime('%A %b ')}{usa.day} in {comm()['home']} | {e['te']} #shorts"
    lines = [f"{e['en']} ({e['te']}) by country, from local sunrise:"]
    lines += [f"{g}: {dt.strftime('%A %b ')}{dt.day}" for g, dt in groups]
    lines += ["", "A tithi is counted at your own sunrise, so dates from India-based calendars can be a day off abroad.",
              "Exact date and times for your city: " + site_url("event"),
              "", f"#Ekadashi #{CUR['L']['en']}Panchangam #NRI" if e["kind"] == "ekadashi" else f"#{CUR['L']['en']}Panchangam #Festival #NRI"]
    return segs, dict(title=title[:100], description="\n".join(lines))


def fmt_race(x: dict):
    """Rahu Kalam windows for 8 cities drawn as bars on one clock: same day, different windows."""
    d = x["d"]; by = {c.slug: c for c in CITIES}
    te, num = (lambda s, w="Medium": font("te", s, w)), (lambda s, w="Regular": font("num", s, w))
    def mins(s):
        hm, ap = s.split(); h, m = map(int, hm.split(":")); return (h % 12 + (12 if ap == "PM" else 0)) * 60 + m
    rows = []
    for label, slug in RACE:
        span = compute_day(by[slug], d)["rahu"]; a, b = span.split(" to ")
        rows.append((label, mins(a), mins(b), span))
    lo = min(r[1] for r in rows) // 60 * 60; hi = -(-max(r[2] for r in rows) // 60) * 60
    X0, X1 = 330, W - 110

    def hook(t):
        im = Image.new("RGB", (W, H), TURMERIC); dr = ImageDraw.Draw(im)
        pop(dr, 640, CUR["L"]["labels"]["rahu"], te(110, "SemiBold"), RED, t, 0.0, TURMERIC)
        pop(dr, 860, "Same day.", num(100, "Bold"), INK, t, 0.3, TURMERIC)
        pop(dr, 990, f"{len(rows)} different", num(100, "Bold"), INK, t, 0.8, TURMERIC)
        pop(dr, 1120, "Rahu Kalams.", num(100, "Bold"), RED, t, 1.2, TURMERIC)
        return im

    def chart(t):
        im, dr = leaf("Rahu Kalam today")
        pop(dr, 440, d.strftime("%A, %B ") + str(d.day) + ", local time", num(46, "Medium"), MUTED, t, 0.0)
        y0 = 620
        for hh in range(lo, hi + 1, 60):
            x = X0 + (X1 - X0) * (hh - lo) / (hi - lo)
            dr.line((x, y0 - 10, x, y0 + 125 * len(rows)), fill=RULE, width=2)
            lab = f"{(hh // 60 - 1) % 12 + 1} {'AM' if hh < 720 else 'PM'}"
            centered(dr, y0 - 56, lab, num(34), MUTED, int(x - 80), int(x + 80))
        for k, (label, a, b, span) in enumerate(rows):
            y = y0 + 125 * k; t0 = 0.4 + 0.5 * k
            dr.text((110, y + 18), label, font=num(44, "SemiBold"), fill=INK if t >= t0 else mix(LEAF, INK, 0.25))
            if t >= t0:
                p = ease((t - t0) / 0.6)
                xa = X0 + (X1 - X0) * (a - lo) / (hi - lo); xb = X0 + (X1 - X0) * (b - lo) / (hi - lo)
                dr.rounded_rectangle((xa, y + 10, xa + max(8, (xb - xa) * p), y + 80), 14, fill=RED)
                if p >= 1:
                    s = span.replace(" AM", "").replace(" PM", "")
                    centered(dr, y + 86, s, num(28, "Medium"), MUTED, int(xa - 60), int(xb + 60))
        return im

    def cta(t):
        im = Image.new("RGB", (W, H), INK); dr = ImageDraw.Draw(im)
        pop(dr, 600, "It follows your", num(76, "Medium"), LEAF, t, 0.0, INK)
        pop(dr, 700, "local sunrise", num(110, "Bold"), TURMERIC, t, 0.2, INK)
        pop(dr, 1000, "Today's Rahu Kalam for your city", num(54), LEAF, t, 0.7, INK)
        pop(dr, 1090, "nripanchang.com", num(96, "Bold"), TURMERIC, t, 0.9, INK)
        pop(dr, 1240, "Send it to someone planning a puja today", num(40), "#e8d9bd", t, 1.3, INK)
        return im

    ds = d.strftime("%b ") + str(d.day)
    lines = [f"Rahu Kalam today, {d.strftime('%A, %B ')}{d.day}, in local time:"]
    lines += [f"{r[0]}: {r[3]}" for r in rows]
    lines += ["", "Rahu Kalam is one eighth of the daytime, so it moves with each city's sunrise and sunset.",
              "Your city's Rahu Kalam, Yamagandam and tithi: " + site_url("rahu"),
              "", f"#RahuKalam #{CUR['L']['en']}Panchangam #NRI"]
    return ([(2.4, hook), (0.4 + 0.5 * len(rows) + 2.4, chart), (3.2, cta)],
            dict(title=f"Rahu Kalam today ({ds}) in USA, UK, Dubai, Sydney | {CUR['L']['labels']['rahu']} #shorts"[:100],
                 description="\n".join(lines)))


def fmt_daily(x: dict):
    """The original four-leaf daily panchangam, with a hook card first."""
    d = x["d"]; num = lambda s, w="Regular": font("num", s, w)
    te = lambda s, w="Medium": font("te", s, w)

    def hook(t):
        im = Image.new("RGB", (W, H), TURMERIC); dr = ImageDraw.Draw(im)
        pop(dr, 600, TODAY_NATIVE[CUR["L"]["code"]], te(104, "SemiBold"), RED, t, 0.0, TURMERIC)
        pop(dr, 800, "Today's panchangam", num(84, "Bold"), INK, t, 0.25, TURMERIC)
        pop(dr, 920, "in 15 seconds", num(84, "Bold"), INK, t, 0.6, TURMERIC)
        return im
    still = [(lambda im: (lambda t: im))(im) for im in scenes(x)]
    m = meta(x)
    L = CUR["L"]
    m["title"] = m["title"].replace(f"{L['en']} Panchangam today", f"{TODAY_NATIVE[L['code']]} | {L['en']} Panchangam")[:100]
    return [(1.8, hook)] + [(3.4, f) for f in still], m


# ---------- experiment formats (Dec 2026): chat, quiz, facts ----------
MOM = {"te": "Amma", "ta": "Amma", "kn": "Amma", "ml": "Amma", "hi": "Mummy", "gu": "Mummy"}
# Each community is shown its own diaspora: where most of its families live, its word for mom, its own
# "send this to the family group" line and hashtags (research notes: marketing-agent/community-concepts.md).
COMM = {
    "te": dict(home="USA", where="in the USA", mom="అమ్మ", send="ఫ్యామిలీ గ్రూప్‌కి పంపండి",
               quiz=[("Bay Area", "san-jose-ca"), ("Dallas", "dallas-tx"), ("New Jersey", "edison-nj"), ("Sydney", "sydney-au")],
               tags="#TeluguNRI #TeluguInUSA"),
    "ta": dict(home="USA", where="in the USA", mom="அம்மா", send="குடும்ப குழுவுக்கு அனுப்புங்கள்",
               quiz=[("Bay Area", "san-jose-ca"), ("Toronto", "toronto-on"), ("Singapore", "singapore"), ("London", "london-uk")],
               tags="#TamilNRI #TamilDiaspora"),
    "kn": dict(home="USA", where="in the USA", mom="ಅಮ್ಮ", send="ಕುಟುಂಬದ ಗುಂಪಿಗೆ ಕಳುಹಿಸಿ",
               quiz=[("Bay Area", "san-jose-ca"), ("Seattle", "seattle-wa"), ("London", "london-uk"), ("Sydney", "sydney-au")],
               tags="#Kannadiga #KannadaNRI"),
    "ml": dict(home="Gulf", where="in the Gulf", mom="അമ്മ", send="ഫാമിലി ഗ്രൂപ്പിലേക്ക് അയക്കൂ",
               quiz=[("Dubai", "dubai-uae"), ("Doha", "doha-qatar"), ("London", "london-uk"), ("Melbourne", "melbourne-au")],
               tags="#Pravasi #MalayaliNRI #GulfMalayali"),
    "hi": dict(home="USA", where="in the USA", mom="मम्मी", send="फैमिली ग्रुप में भेजें",
               quiz=[("New York", "new-york-ny"), ("Toronto", "toronto-on"), ("London", "london-uk"), ("Dubai", "dubai-uae")],
               tags="#DesiInUSA #HinduCalendar"),
    "gu": dict(home="USA", where="in the USA", mom="મમ્મી", send="ફેમિલી ગ્રુપમાં મોકલો",
               quiz=[("New Jersey", "edison-nj"), ("Chicago", "chicago-il"), ("London", "london-uk"), ("Toronto", "toronto-on")],
               tags="#Gujju #GujaratiNRI #KemCho"),
}


def comm() -> dict:
    return COMM.get(CUR["L"]["code"], COMM["te"])
CHAT_BG, ME, THEM = "#efe6d6", "#d6efc4", "#ffffff"


def event_dates(name: str, d: date, horizon: int = 14) -> list[tuple[str, date]]:
    """[(place, local date)] for India (the language's reference city) and the GROUPS countries."""
    ref = REF_CITIES[CUR["L"]["ref_city"]]
    days = [compute_day(ref, d + timedelta(n - 5)) for n in range(horizon + 5)]
    hit = [days[e["i"]]["date"] for e in all_events(days, ref.tz, CUR["L"]) if e["en"] == name and e["i"] >= 3]
    out = [("India", date.fromisoformat(hit[0]))] if hit else []
    return out + event_groups(name, d)


def wrap(dr, text, f, width):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if dr.textlength(t, font=f) <= width or not cur:
            cur = t
        else:
            lines.append(cur); cur = w_
    return lines + ([cur] if cur else [])


def bubble(dr, y, text, me, who, f, small, a=1.0):
    pad, maxw = 34, 700
    lines = wrap(dr, text, f, maxw)
    lh = int(f.size * 1.3)
    tw = max(dr.textlength(l, font=f) for l in lines)
    bw, bh = int(tw + 2 * pad), lh * len(lines) + 2 * pad - 10 + (52 if who else 0)
    x = W - 70 - bw if me else 70
    col = mix(CHAT_BG, ME if me else THEM, a)
    dr.rounded_rectangle((x, y, x + bw, y + bh), 28, fill=col)
    ty = y + pad - 6
    if who:
        dr.text((x + pad, ty), who, font=small, fill=mix(CHAT_BG, RED, a)); ty += 52
    for l in lines:
        dr.text((x + pad, ty), l, font=f, fill=mix(CHAT_BG, INK, a)); ty += lh
    return y + bh + 26


def fmt_chat(x: dict):
    """A family-group chat that argues about which day the festival is. Relatable, made to be forwarded."""
    e, d = x["next"], x["d"]
    if not e or e["days"] > 7:
        raise ValueError("no festival or Ekadashi within 7 days")
    places = dict(event_dates(e["en"], d))
    home = comm()["home"]
    usa, ind = places.get(home), places.get("India")
    if not usa:
        raise ValueError(f"no {home} date")
    other = next(((p, dt) for p, dt in places.items() if dt != usa and p != home), None)
    if not other:
        raise ValueError("same date everywhere")
    code = CUR["L"]["code"]; nat = e["te"]
    wd = lambda dt: dt.strftime("%A")
    num = lambda s, w="Regular": font("num", s, w)
    if other[0] == "India":
        who, where = comm()["mom"], "India"
        msgs = [(False, who, f"{e['en']} is on {wd(other[1])}! Keep the fast."),
                (True, None, f"{MOM[code]}, here it's {wd(usa)}."),
                (False, who, f"The calendar from home says {wd(other[1])}."),
                (True, None, "Then who is right??")]
    else:
        who = f"Cousin ({other[0]})"
        msgs = [(False, who, f"{e['en']} fast is on {wd(other[1])}, right?"),
                (True, None, f"No, {wd(usa)}!"),
                (False, who, f"My calendar says {wd(other[1])}..."),
                (True, None, "Then who is right??")]

    def chat(t):
        im = Image.new("RGB", (W, H), CHAT_BG); dr = ImageDraw.Draw(im)
        dr.rectangle((0, 0, W, 250), fill=INK)
        dr.text((70, 90), "Family group", font=num(60, "Bold"), fill=LEAF)
        dr.text((70, 170), f"{MOM[code]}, cousins, you ({comm()['quiz'][0][0]})", font=num(38), fill="#e8d9bd")
        pop(dr, 300, nat, font("te", 64, "SemiBold"), RED, t, 0.0, CHAT_BG)
        y = 430
        for k, (me, wh, txt) in enumerate(msgs):
            t0 = 0.3 + 1.6 * k
            if t < t0 - 0.6:
                break
            if t < t0:  # typing dots
                for j in range(3):
                    on = int((t * 4) + j) % 3 == 0
                    cx = (W - 200 if me else 130) + 40 * j
                    dr.ellipse((cx, y + 20, cx + 28, y + 48), fill=INK if on else MUTED)
                break
            y = bubble(dr, y, txt, me, wh, num(64, "Medium"), font("te", 42, "SemiBold") if wh and wh.startswith(comm()["mom"]) else num(42, "SemiBold"),
                       ease((t - t0) / 0.25))
        return im

    rows = [(p, dt) for p, dt in event_dates(e["en"], d) if p in ("India", "USA", "UK", "Australia", "Gulf", "Singapore")][:5]

    def answer(t):
        im, dr = leaf("Both are right")
        pop(dr, 450, e["en"], num(64, "Bold"), INK, t, 0.0)
        pop(dr, 540, nat, font("te", 64, "SemiBold"), RED, t, 0.1)
        y = 690
        for k, (p, dt) in enumerate(rows):
            t0 = 0.4 + 0.35 * k
            if t >= t0:
                a = ease((t - t0) / 0.3)
                dr.text((140, y), p, font=num(56, "SemiBold"), fill=mix(LEAF, INK, a))
                s = dt.strftime("%a %b ") + str(dt.day)
                r = dr.textlength(s, font=num(56, "Bold"))
                dr.text((W - 140 - r, y), s, font=num(56, "Bold"), fill=mix(LEAF, GREEN if dt == usa else RED, a))
            y += 110
        pop(dr, y + 40, "A tithi is counted at", num(52, "Medium"), INK, t, 0.6 + 0.35 * len(rows))
        pop(dr, y + 120, "YOUR sunrise.", num(80, "Bold"), RED, t, 0.9 + 0.35 * len(rows))
        return im

    segs = [(0.3 + 1.6 * len(msgs) + 0.8, chat), (2.4 + 0.35 * len(rows), answer), (3.2, cta_card("family group"))]
    us_s = usa.strftime("%b ") + str(usa.day)
    cap = [f"{nat}: is it {wd(usa)} or {wd(other[1])}? 😅",
           "", f"Every family group has this argument. {e['en']} is {wd(usa)} {us_s} {comm()['where']}, "
           f"but {wd(other[1])} in {other[0]}. A tithi is counted at your own sunrise, so both are right.",
           "", "Send this to the family group that argues about it 🙏",
           f"Exact date for your city: link in bio, nripanchang.com{CUR['L']['prefix']}/",
           "", f"#{'Ekadashi' if e['kind'] == 'ekadashi' else e['en'].split()[0]} #{CUR['L']['site'].replace(' ', '')} {comm()['tags']}"]
    return segs, dict(title=f"{e['en']}: {wd(usa)} or {wd(other[1])}? Every family group | {nat} #shorts"[:100],
                      description="\n".join(cap[2:3] + ["", "Exact date for your city: " + site_url("chat")]),
                      caption="\n".join(cap))


def cta_card(line: str):
    def cta(t):
        num = lambda s, w="Regular": font("num", s, w)
        im = Image.new("RGB", (W, H), INK); dr = ImageDraw.Draw(im)
        pop(dr, 560, "Send this to your", num(76, "Medium"), LEAF, t, 0.0, INK)
        pop(dr, 660, line, num(110, "Bold"), TURMERIC, t, 0.2, INK)
        pop(dr, 1000, "Your city's exact dates and times", num(54), LEAF, t, 0.7, INK)
        pop(dr, 1090, "nripanchang.com", num(96, "Bold"), TURMERIC, t, 0.9, INK)
        pop(dr, 1240, f"{N_CITIES} cities · {N_LANGS} languages · free", num(40), "#e8d9bd", t, 1.2, INK)
        pop(dr, 380, comm()["send"], font("te", 56, "SemiBold"), "#e8d9bd", t, 0.0, INK)
        return im
    return cta


def fmt_quiz(x: dict):
    """Guess-the-answer: which city's Rahu Kalam starts earliest (local clock)? Answer after a 3-2-1."""
    d = x["d"]; by = {c.slug: c for c in CITIES}
    num = lambda s, w="Regular": font("num", s, w)
    picks = comm()["quiz"]
    def mins(s):
        hm, ap = s.split(); h, m = map(int, hm.split(":")); return (h % 12 + (12 if ap == "PM" else 0)) * 60 + m
    rows = [(lab, compute_day(by[s], d)["rahu"]) for lab, s in picks]
    best = min(range(4), key=lambda i: mins(rows[i][1].split(" to ")[0]))

    def q(t):
        im = Image.new("RGB", (W, H), TURMERIC); dr = ImageDraw.Draw(im)
        pop(dr, 230, "QUIZ", num(120, "Bold"), RED, t, 0.0, TURMERIC)
        pop(dr, 400, CUR["L"]["labels"]["rahu"], font("te", 80, "SemiBold"), INK, t, 0.1, TURMERIC)
        pop(dr, 520, "Where does Rahu Kalam", num(64, "SemiBold"), INK, t, 0.3, TURMERIC)
        pop(dr, 600, "start earliest today?", num(64, "SemiBold"), INK, t, 0.3, TURMERIC)
        pop(dr, 690, "(local clock time)", num(42), MUTED, t, 0.5, TURMERIC)
        reveal = t >= 5.4
        for k, (lab, span) in enumerate(rows):
            t0 = 0.8 + 0.25 * k
            if t < t0:
                continue
            a = ease((t - t0) / 0.3); y = 800 + 175 * k
            col = (GREEN if k == best else "#c9b48a") if reveal else LEAF
            dr.rounded_rectangle((120, y, W - 120, y + 145), 26, fill=mix(TURMERIC, col, a))
            fg = LEAF if reveal and k == best else INK
            dr.text((170, y + 38), f"{'ABCD'[k]}   {lab}", font=num(60, "Bold"), fill=mix(TURMERIC, fg, a))
            if reveal:
                s = span.split(" to ")[0]
                dr.text((W - 170 - dr.textlength(s, font=num(52, "SemiBold")), y + 45), s, font=num(52, "SemiBold"), fill=fg)
        if 2.4 <= t < 5.4:
            n = 3 - int((t - 2.4) // 1.0)
            dr.ellipse((W // 2 - 95, 1560, W // 2 + 95, 1750), fill=INK)
            centered(dr, 1590, str(n), num(110, "Bold"), TURMERIC)
        elif reveal:
            pop(dr, 1560, f"{rows[best][0]}!", num(90, "Bold"), GREEN, t, 5.4, TURMERIC)
            pop(dr, 1680, "Comment what you guessed", num(48, "Medium"), INK, t, 5.9, TURMERIC)
        return im

    segs = [(8.2, q), (3.2, cta_card("puja planner"))]
    lines = ["Quiz: where does Rahu Kalam start earliest today, by local clock?"] + \
            [f"{'ABCD'[k]}) {lab}" for k, (lab, _) in enumerate(rows)]
    cap = [f"{CUR['L']['labels']['rahu']} quiz 🕰️ Guess before the answer!"] + lines[:1] + lines[1:] + \
          ["", "Comment your guess 👇 Then check your own city's Rahu Kalam: link in bio, "
           f"nripanchang.com{CUR['L']['prefix']}/", "", f"#RahuKalam #{CUR['L']['site'].replace(' ', '')} {comm()['tags']}"]
    return segs, dict(title=f"Quiz: where does Rahu Kalam start first today? | {CUR['L']['labels']['rahu']} #shorts"[:100],
                      description="\n".join(lines + ["", "Your city's Rahu Kalam: " + site_url("quiz")]),
                      caption="\n".join(cap))


def fmt_facts(x: dict):
    """'3 things NRIs get wrong about the panchang', each with a live example from today's data."""
    d = x["d"]; by = {c.slug: c for c in CITIES}
    num = lambda s, w="Regular": font("num", s, w)
    (hn, hs), (fn_, fs) = comm()["quiz"][0], comm()["quiz"][-1]
    dal, syd = compute_day(by[hs], d)["rahu"], compute_day(by[fs], d)["rahu"]
    e = x["next"]
    ex2 = "Ekadashi, Sankranti and festivals can fall a day apart from India."
    if e and e["days"] <= 14:
        pl = dict(event_dates(e["en"], d, 20))
        if pl.get("India") and pl.get(comm()["home"]) and pl["India"] != pl[comm()["home"]]:
            ex2 = f"{e['en']}: India {pl['India'].strftime('%a %b ')}{pl['India'].day}, {comm()['home']} {pl[comm()['home']].strftime('%a %b ')}{pl[comm()['home']].day}."
        elif pl.get(comm()["home"]) and any(v != pl[comm()["home"]] for v in pl.values()):
            o = next(k for k, v in pl.items() if v != pl[comm()["home"]])
            ex2 = f"{e['en']}: {comm()['home']} {pl[comm()['home']].strftime('%a %b ')}{pl[comm()['home']].day}, {o} {pl[o].strftime('%a %b ')}{pl[o].day}."
    ref = REF_CITIES[CUR["L"]["ref_city"]]
    def conv(span):  # India's Rahu Kalam today, read off a Dallas clock
        out = []
        for part in span.split(" to "):
            t_ = datetime.strptime(f"{d} {part}", "%Y-%m-%d %I:%M %p").replace(tzinfo=ZoneInfo(ref.tz))
            out.append(t_.astimezone(ZoneInfo(by[hs].tz)).strftime("%I:%M %p").lstrip("0"))
        return " to ".join(out)
    facts = [("Rahu Kalam is not", "a fixed clock time", f"{DAY_WORD}: {hn} {dal}. {fn_} {syd}."),
             ("Your festival date", "can differ from India", ex2),
             ("Converting India's time", "doesn't work", f"{ref.name}'s Rahu Kalam on a {hn} clock: {conv(compute_day(ref, d)['rahu'])}. {hn}'s real one: {dal}.")]

    def hook(t):
        im = Image.new("RGB", (W, H), TURMERIC); dr = ImageDraw.Draw(im)
        pop(dr, 560, "3 panchang mistakes", num(88, "Bold"), INK, t, 0.0, TURMERIC)
        pop(dr, 680, "NRIs make", num(120, "Bold"), RED, t, 0.25, TURMERIC)
        pop(dr, 880, CUR["L"]["site"], font("num", 56, "Medium"), INK, t, 0.6, TURMERIC)
        return im

    def card(k):
        a1, a2, ex = facts[k]
        def f(t):
            im, dr = leaf(f"Mistake {k + 1} of 3")
            pop(dr, 620, a1, num(70, "SemiBold"), INK, t, 0.0)
            pop(dr, 720, a2, num(84, "Bold"), RED, t, 0.25)
            yy = 950
            for l in wrap(dr, ex, num(50, "Medium"), W - 300):
                pop(dr, yy, l, num(50, "Medium"), MUTED, t, 0.8); yy += 72
            return im
        return f

    segs = [(2.0, hook)] + [(3.6, card(k)) for k in range(3)] + [(3.2, cta_card("family group"))]
    lines = [f"{i + 1}. {a} {b}. {c}" for i, (a, b, c) in enumerate(facts)]
    cap = ["3 panchang mistakes NRIs make (number 3 catches everyone) 👇", ""] + lines + \
          ["", "Save this, and send it to someone who still uses a calendar from India 🙏",
           f"Correct times for your city: link in bio, nripanchang.com{CUR['L']['prefix']}/",
           "", f"#Panchang #{CUR['L']['site'].replace(' ', '')} {comm()['tags']}"]
    return segs, dict(title=f"3 panchang mistakes NRIs make | {CUR['L']['site']} #shorts"[:100],
                      description="\n".join(lines + ["", "Your city: " + site_url("facts")]),
                      caption="\n".join(cap))


def tidbit_pool(lang: str) -> list:
    from tidbits import TIDBITS
    return [t for t in TIDBITS if lang in t.get("langs", lang).split()]


def fmt_tidbit(x: dict):
    """One true, interesting thing about how the panchang works (tools/tidbits.py). No site push on screen:
    the last card invites a follow for tomorrow's tidbit; the caption carries one quiet link line."""
    d = x["d"]
    num = lambda s, w="Regular": font("num", s, w)
    pool = tidbit_pool(CUR["L"]["code"])
    want = os.environ.get("SHORTS_TIDBIT")
    order = list(LANGS).index(CUR["L"]["code"]) if CUR["L"]["code"] in LANGS else 0
    tb = next((t for t in pool if t["id"] == want), None) or \
        pool[(d.toordinal() * 5 + order * 7 + int(os.environ.get("SHORTS_SLOT", "0")) * 3) % len(pool)]
    cards = tb["today"](x) if tb.get("today") else tb["cards"]

    def page(header):
        im = Image.new("RGB", (W, H), TURMERIC); dr = ImageDraw.Draw(im)
        dr.rounded_rectangle((70, 300, W - 70, H - 300), 18, fill=LEAF)
        dr.rounded_rectangle((70, 300, W - 70, 470), 18, fill=RED)
        dr.rectangle((70, 450, W - 70, 470), fill=RED)
        for xx in range(110, W - 100, 46):
            dr.ellipse((xx, 284, xx + 14, 298), fill=INK)
        centered(dr, 340, header, num(64, "SemiBold"), LEAF)
        centered(dr, 150, "Panchang tidbit", num(64, "Bold"), INK)
        return im, dr

    def hook(t):
        im = Image.new("RGB", (W, H), TURMERIC); dr = ImageDraw.Draw(im)
        pop(dr, 300, "Panchang tidbit", num(56, "SemiBold"), INK, t, 0.0, TURMERIC)
        y = 640
        for i, line in enumerate(tb["hook"]):
            for l in wrap(dr, line, num(100, "Bold"), W - 160):
                pop(dr, y, l, num(100, "Bold"), INK if i == 0 else RED, t, 0.15 + 0.25 * i, TURMERIC); y += 130
        return im

    def card(k):
        kick, big, body = cards[k]
        def f(t):
            im, dr = page(f"{k + 1} of {len(cards)}")
            bl = wrap(dr, big, num(96, "Bold"), W - 220); ll = wrap(dr, body, num(52, "Medium"), W - 260)
            y = 470 + (H - 300 - 470 - (120 + 120 * len(bl) + 60 + 74 * len(ll))) // 2  # centre on the leaf
            pop(dr, y, kick, num(64, "SemiBold"), MUTED, t, 0.0); y += 120
            for l in bl:
                pop(dr, y, l, num(96, "Bold"), RED, t, 0.25); y += 120
            y += 60
            for l in ll:
                pop(dr, y, l, num(52, "Medium"), INK, t, 0.8); y += 74
            return im
        return f

    def outro(t):
        im = Image.new("RGB", (W, H), INK); dr = ImageDraw.Draw(im)
        pop(dr, 640, "One panchang tidbit", num(84, "Bold"), LEAF, t, 0.0, INK)
        pop(dr, 760, "every day", num(110, "Bold"), TURMERIC, t, 0.2, INK)
        pop(dr, 960, "Follow · Save · Share", num(60, "Medium"), LEAF, t, 0.6, INK)
        pop(dr, 1500, "NRI Panchang", num(48, "SemiBold"), "#e8d9bd", t, 0.9, INK)
        return im

    segs = [(2.4, hook)] + [(4.2, card(k)) for k in range(len(cards))] + [(2.4, outro)]
    lines = [f"{i + 1}. {a}: {b}. {c}" for i, (a, b, c) in enumerate(cards)]
    word = CUR["L"]["en"]
    cap = [tb["lead"], ""] + lines + ["", "Save it for later and send it to someone who'd enjoy it 🙏",
           "One panchang tidbit every day. Follow for tomorrow's.", "",
           f"(Panchang for your city: link in bio)", "",
           f"#Panchang #PanchangTidbit #{word}Panchangam #Hindu #HinduCalendar #DidYouKnow {comm()['tags']}"]
    title = f"{tb['hook'][0]} {tb['hook'][1]} | Panchang tidbit #shorts"
    return segs, dict(title=title[:100], tidbit=tb["id"],
                      description="\n".join([tb["lead"], ""] + lines + ["", "Panchang for your city: " + site_url("tidbit")]),
                      caption="\n".join(cap))


def choose(x: dict):
    e = x["next"]
    if e and e["days"] <= 2:
        return "event", fmt_event(x)
    return ("race", fmt_race(x)) if x["d"].toordinal() % 2 == 0 else ("daily", fmt_daily(x))


FORMATS = {"event": fmt_event, "race": fmt_race, "daily": fmt_daily, "chat": fmt_chat, "quiz": fmt_quiz,
           "facts": fmt_facts, "tidbit": fmt_tidbit}


CTA_TEXT = "Like & follow for daily updates"
CTA_SECS = 3.0


def with_cta(fn, secs: float):
    """Wrap the last segment: a red 'Like & follow' pill with a heart rises over its final CTA_SECS seconds."""
    f = font("num", 50, "SemiBold")
    tw = ImageDraw.Draw(Image.new("RGB", (8, 8))).textlength(CTA_TEXT, font=f)
    pw, ph = int(tw + 190), 104
    pill = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pill)
    pd.rounded_rectangle((0, 0, pw - 1, ph - 1), ph // 2, fill=RED)
    cx, cy, r = 62, ph // 2 + 2, 17  # heart: two circles and a triangle
    pd.ellipse((cx - 2 * r + 2, cy - r - 8, cx + 2, cy + r - 8 - 6), fill=LEAF)
    pd.ellipse((cx - 2, cy - r - 8, cx + 2 * r - 2, cy + r - 8 - 6), fill=LEAF)
    pd.polygon([(cx - 2 * r + 3, cy - 6), (cx + 2 * r - 3, cy - 6), (cx, cy + r + 8)], fill=LEAF)
    pd.text((112, ph // 2), CTA_TEXT, font=f, fill=LEAF, anchor="lm")
    y0 = H - 600

    def g(t):
        im = fn(t)
        dt = t - (secs - CTA_SECS)
        if dt < 0:
            return im
        im = (im if isinstance(im, Image.Image) else Image.fromarray(np.asarray(im, dtype=np.uint8))).convert("RGB").copy()
        k = min(1.0, dt / 0.35)
        im.paste(pill, ((W - pw) // 2, int(y0 + (1 - k) * 60)), pill)
        if k >= 1.0:  # then a small line naming the other languages
            names = " · ".join(LANG_NAMES[c] for c in LANG_NAMES if c != CUR["L"]["code"] and c in LANGS)
            sf = font("num", 29, "Medium")
            d2 = ImageDraw.Draw(im)
            sw = d2.textlength("Also in " + names, font=sf)
            d2.rounded_rectangle(((W - sw) / 2 - 28, y0 + ph + 22, (W + sw) / 2 + 28, y0 + ph + 86), 30, fill=INK)
            d2.text((W / 2, y0 + ph + 54), "Also in " + names, font=sf, fill=LEAF, anchor="mm")
        return im
    return g


def render(segs, out: Path, d: date) -> str:
    if segs:  # every Reel ends asking for a like and a follow (user ask 2026-12-21)
        secs, fn = segs[-1]
        segs = list(segs[:-1]) + [(secs, with_cta(fn, secs))]
    fade = 8
    total = sum(s for s, _ in segs)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        credit = music(tmp / "a.wav", total, d)
        ff = ffmpeg_bin()
        proc = subprocess.Popen([ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                                 "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                                 "-crf", "20", "-preset", "veryfast", "-threads", "2", str(tmp / "v.mp4")],
                                stdin=subprocess.PIPE)
        for i, (secs, fn) in enumerate(segs):
            n = round(secs * FPS)
            for k in range(n):
                f = np.asarray(fn(k / FPS), dtype=np.uint8)
                if i + 1 < len(segs) and k >= n - fade:  # crossfade into the next segment's first frame
                    a = (k - (n - fade) + 1) / fade
                    g = np.asarray(segs[i + 1][1](0.0), dtype=np.uint8)
                    f = ((f.astype(np.uint16) * round((1 - a) * 256) + g.astype(np.uint16) * round(a * 256)) >> 8).astype(np.uint8)
                proc.stdin.write(f.tobytes())
        proc.stdin.close()
        if proc.wait():
            raise SystemExit("ffmpeg failed")
        # mux the music in a second pass (one pass with a piped video and -shortest cut videos short)
        subprocess.run([ff, "-y", "-loglevel", "error", "-i", str(tmp / "v.mp4"), "-i", str(tmp / "a.wav"),
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)], check=True)
        # Cover for the grid: the opening card fully drawn (frame 0 is an empty page while its text fades in).
        # Pass it to Instagram as cover_url; frame 0 left the profile grid blank (founder screenshot 2026-12-21).
        secs0, fn0 = segs[0]
        tc = secs0 - (CTA_SECS + 0.1 if len(segs) == 1 else 0.4)
        cover = Image.fromarray(np.asarray(fn0(max(0.0, tc)), dtype=np.uint8))
        cover.save(out.with_suffix(".cover.jpg"), quality=90)
    return credit


def meta(x: dict) -> dict:
    d, day = x["d"], x["day"]
    ds = d.strftime("%a %b ") + str(d.day) + d.strftime(", %Y")
    e = x["next"]
    L = CUR["L"]
    lines = [f"{L['en']} panchangam for {d.strftime('%A, %B ')}{d.day}, {d.year}.",
             f"Tithi: {day['tithi'][0]['en']} ({day['tithi'][0]['te']}) till {day['tithi'][0]['end']} US Central.",
             f"Nakshatra: {day['nakshatra'][0]['en']} till {day['nakshatra'][0]['end']}.",
             "Rahu Kalam: " + "; ".join(f"{c} {s}" for c, s in x["rahu"]) + "."]
    if e:
        lines.append(f"Next: {e['en']} on {date.fromisoformat(e['date']).strftime('%b ')}{date.fromisoformat(e['date']).day}.")
    lines += ["", f"Exact sunrise-based times for {N_CITIES} cities in the USA, Canada, UK, Europe, Australia, the Gulf, Singapore and Malaysia,"
              f" in {N_LANGS} languages: " + site_url("daily"),
              "", f"#{L['en']}Panchangam #Panchangam #RahuKalam #Tithi #{L['en']}USA"]
    return dict(title=f"{L['en']} Panchangam today, {ds} | Tithi, Rahu Kalam for USA #shorts"[:100],
                description="\n".join(lines),
                tags=[f"{L['en'].lower()} panchangam", "panchangam today", "rahu kalam today", "tithi today",
                      f"{L['en'].lower()} calendar usa",
                      "nri panchang", "ekadashi"])



def main() -> None:
    d = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else datetime.now(ZoneInfo("America/New_York")).date()
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(f"short-{d}.mp4")
    lang = os.environ.get("SHORTS_LANG")
    if not lang:  # today's language, unless another language has a festival or Ekadashi within 2 days
        k = d.toordinal() % len(ROTATION)
        order = ROTATION[k:] + ROTATION[:k]
        lang = order[0]
        for cand in order:
            CUR["L"] = LANGS[cand]
            nx = data_for(d)["next"]
            if nx and nx["days"] <= (2 if cand == order[0] else 1):
                lang = cand
                break
    CUR["L"] = LANGS[lang]
    x = data_for(d)
    fmt = os.environ.get("SHORTS_FORMAT")
    try:
        kind, (segs, m) = (fmt, FORMATS[fmt](x)) if fmt else choose(x)
    except ValueError as err:  # chat needs a festival within 7 days whose date differs somewhere
        print(f"{fmt} not possible today ({err}); using quiz", file=sys.stderr)
        kind, (segs, m) = "quiz", fmt_quiz(x)
    credit = render(segs, out, d)
    base = meta(x)
    m = dict(base, **m, format=kind, lang=lang)
    if "caption" not in m:  # Instagram caption: no clickable links there, so point to the bio
        body = m["description"].split("\n#")[0].replace(site_url(kind), f"link in bio, nripanchang.com{CUR['L']['prefix']}/")
        m["caption"] = (body + "\n\nSend this to your family group 🙏\n\n"
                        f"#{CUR['L']['site'].replace(' ', '')} {comm()['tags']} #Panchang")
    m["description"] = m["description"].replace("\n\n#", "\n\n👍 Like and subscribe for daily panchang updates.\n\n#", 1)
    m["caption"] = m["caption"].replace("\n\n#", "\n\n❤️ Like and follow @nripanchang for daily updates.\n\n#", 1)
    for k, line in (("description", "👍 Like and subscribe for daily panchang updates."),
                    ("caption", "❤️ Like and follow @nripanchang for daily updates.")):
        if line not in m[k]:
            m[k] += "\n\n" + line
    also = other_langs_line(lang)
    m["description"] = m["description"].replace("👍 Like and subscribe", f"🌐 {also}\n👍 Like and subscribe", 1)
    m["caption"] = m["caption"].replace("❤️ Like and follow", f"🌐 {also}\n❤️ Like and follow", 1)
    for k in ("title", "description", "caption"):
        m[k] = dayify(m[k])
    if credit:
        m["description"] += "\n\n" + credit
        m["caption"] += "\n\n" + credit
    print(json.dumps(dict(m, file=str(out)), ensure_ascii=False))


if __name__ == "__main__":
    main()
