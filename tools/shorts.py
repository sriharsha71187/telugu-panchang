"""Make a 12-20 second vertical video (YouTube Short) of today's Telugu panchangam from the site's engine.

    python tools/shorts.py [YYYY-MM-DD] [out.mp4]

Date defaults to today in US Eastern time. Needs Pillow with raqm (for Telugu shaping), numpy, and ffmpeg
on PATH or the imageio-ffmpeg package. Fonts (Anek Telugu, Fraunces: SIL OFL) are fetched from the
google/fonts repository on first use. Writes the video and prints a JSON line with title and description.
"""
from __future__ import annotations

import json
import os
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
from engine.panchang import compute_day  # noqa: E402

W, H, FPS, SECS = 1080, 1920, 30, 15
TURMERIC, LEAF, INK, MUTED, RED, GREEN, RULE = "#f4c247", "#fffcf3", "#2a1608", "#6b5640", "#b8261a", "#1d5a39", "#e3d3b2"
FONT_DIR = Path(os.environ.get("SHORTS_FONTS", Path.home() / ".cache" / "nripanchang-fonts"))
FONTS = {"te": "ofl/anektelugu/AnekTelugu%5Bwdth,wght%5D.ttf", "num": "ofl/fraunces/Fraunces%5BSOFT,WONK,opsz,wght%5D.ttf"}
MAIN = "dallas-tx"  # tithi/nakshatra end times are shown for US Central, and labelled so
RAHU_CITIES = ["san-jose-ca", "dallas-tx", "chicago-il", "edison-nj", "toronto-on"]
SHORT_NAME = {"san-jose-ca": "Bay Area", "dallas-tx": "Dallas", "chicago-il": "Chicago", "edison-nj": "New Jersey",
              "toronto-on": "Toronto"}


def font(kind: str, size: int, weight: str = "Regular") -> ImageFont.FreeTypeFont:
    p = FONT_DIR / Path(FONTS[kind]).name
    if not p.exists():
        FONT_DIR.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve("https://raw.githubusercontent.com/google/fonts/main/" + FONTS[kind], p)
    f = ImageFont.truetype(str(p), size, layout_engine=ImageFont.Layout.RAQM)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def data_for(d: date) -> dict:
    by = {c.slug: c for c in CITIES}
    main = by[MAIN]
    days = [compute_day(main, d + timedelta(n - 5)) for n in range(70)]
    today = days[5]
    upcoming = [dict(e, date=days[e["i"]]["date"], days=e["i"] - 5) for e in all_events(days, main.tz)
                if e["i"] >= 5 and e["kind"] in ("festival", "ekadashi")]
    upcoming.sort(key=lambda e: e["i"])
    rahu = [(SHORT_NAME[s], compute_day(by[s], d)["rahu"]) for s in RAHU_CITIES]
    return dict(d=d, day=today, next=upcoming[0] if upcoming else None, rahu=rahu)


def centered(dr: ImageDraw.ImageDraw, y: int, text: str, f, fill, x0: int = 0, x1: int = W) -> int:
    l, t, r, b = dr.textbbox((0, 0), text, font=f)
    dr.text(((x0 + x1 - (r - l)) / 2 - l, y), text, font=f, fill=fill)
    return y + (b - t)


def leaf(header: str) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    """Turmeric page with a cream calendar leaf and a red header strip, like the site."""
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
    centered(dr, H - 190, "Panchangam for 42 cities outside India", font("num", 40), INK)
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
    centered(dr, 1210, f"{day['month']['te']} · {'శుక్ల' if day['paksha'] == 'Shukla' else 'కృష్ణ'} పక్షం", te(66), GREEN)
    centered(dr, 1310, f"{day['month']['en']} {day['paksha']} Paksha", num(46), MUTED)
    out.append(im)

    im, dr = leaf("Tithi & Nakshatra")
    centered(dr, 470, "తిథి  ·  Tithi", te(52), MUTED)
    centered(dr, 550, t["te"], te(130, "SemiBold"), RED)
    centered(dr, 720, f"{t['en']} till {t['end']}", num(56, "Medium"), INK)
    dr.line((160, 860, W - 160, 860), fill=RULE, width=4)
    centered(dr, 900, "నక్షత్రం  ·  Nakshatra", te(52), MUTED)
    centered(dr, 980, n["te"], te(130, "SemiBold"), GREEN)
    centered(dr, 1150, f"{n['en']} till {n['end']}", num(56, "Medium"), INK)
    centered(dr, 1300, f"Sunrise {day['sunrise']} · Sunset {day['sunset']}", num(44), MUTED)
    centered(dr, 1370, "Times for Dallas (US Central)", num(40), MUTED)
    out.append(im)

    im, dr = leaf("Rahu Kalam today")
    centered(dr, 460, "రాహు కాలం", te(96, "SemiBold"), RED)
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
MOHANAM = {"S": 1, "R": 9 / 8, "G": 5 / 4, "P": 3 / 2, "D": 5 / 3, "S'": 2, "R'": 9 / 4, ".D": 5 / 6, ".P": 3 / 4}
# An original phrase in raga Mohanam (S R2 G3 P D2), 2 beats a second. "-" holds the previous note.
MELODY = "G - P D | S' - D P | G - R G | P - - - | D P G R | S - - -".replace("|", "").split()
BEAT = 0.5
# Adi talam strokes, one per beat (8 beats a cycle): tha, dhi, nam, thom, rest
STROKES = ["thom", "nam", "dhi", "nam", "tha", "nam", "dhi", "-"]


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


def _veena(t: np.ndarray, sr: int) -> np.ndarray:
    """Plucked melody with short glides between notes and a gentle shake on held notes."""
    out = np.zeros_like(t)
    notes, prev = [], None
    for sym in MELODY:
        if sym == "-":
            notes[-1][1] += 1
        else:
            notes.append([sym, 1])
    pos = 0.6
    for sym, beats in notes:
        dur = beats * BEAT
        f = 2 * SA * MOHANAM[sym]
        n = int((dur + 0.6) * sr)
        tt = np.arange(n) / sr
        start_f = prev if prev else f
        glide = start_f + (f - start_f) * np.clip(tt / 0.07, 0, 1)
        shake = 1 + (0.012 * np.sin(2 * np.pi * 5.5 * tt) * np.clip((tt - 0.35) / 0.3, 0, 1) if beats >= 3 else 0)
        phase = 2 * np.cumsum(np.pi * glide * shake) / sr
        tone = sum(np.exp(-tt * (1.2 + 0.9 * h)) / h * np.sin(h * phase) for h in range(1, 9))
        env = (1 - np.exp(-tt * 400)) * np.exp(-tt / max(0.6, dur * 0.8))
        i0 = int(pos * sr)
        seg = (tone * env)[: max(0, len(out) - i0)]
        out[i0:i0 + len(seg)] += seg
        pos += dur
        prev = f
    return out


def _mridangam(t: np.ndarray, sr: int) -> np.ndarray:
    out = np.zeros_like(t)
    rng = np.random.default_rng(7)

    def hit(kind: str, tt: np.ndarray) -> np.ndarray:
        right = sum(np.exp(-tt * (5 + 2 * h)) / h * np.sin(2 * np.pi * 2 * SA * h * tt) for h in range(1, 5))
        left = np.exp(-tt * 9) * np.sin(2 * np.pi * (70 + 25 * np.exp(-tt * 12)) * tt)
        click = rng.normal(0, 1, len(tt)) * np.exp(-tt * 180)
        return {"nam": 0.8 * right + 0.15 * click, "dhi": 0.6 * right + 0.6 * left + 0.2 * click,
                "thom": 1.1 * left + 0.1 * click, "tha": np.exp(-tt * 45) * np.sin(2 * np.pi * 180 * tt) + 0.3 * click}[kind]

    n = int(0.8 * sr)
    tt = np.arange(n) / sr
    for b, start in enumerate(np.arange(0.6, t[-1] - 1.0, BEAT)):
        kind = STROKES[b % len(STROKES)]
        if kind == "-":
            continue
        i0 = int(start * sr)
        seg = hit(kind, tt)[: len(out) - i0]
        out[i0:i0 + len(seg)] += seg
    return out


def drone(path: Path, secs: float, sr: int = 44100) -> None:
    """Background music, synthesized here (no samples or recordings): tanpura, veena in Mohanam, soft mridangam."""
    t = np.arange(int(secs * sr)) / sr
    def norm(x):
        return x / max(1e-9, np.abs(x).max())
    out = 0.28 * norm(_tanpura(t, secs)) + 0.6 * norm(_veena(t, sr)) + 0.22 * norm(_mridangam(t, sr))
    out *= np.minimum(1, np.minimum(t / 0.4, (secs - t) / 1.5))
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
        hit = [days[e["i"]]["date"] for e in all_events(days, c.tz) if e["en"] == name]
        if hit:
            out.append((label, date.fromisoformat(hit[0])))
    return out


def fmt_event(x: dict):
    """When a festival or Ekadashi is 0-2 days away: the same day falls on different dates by country."""
    e, d = x["next"], x["d"]
    groups = event_groups(e["en"], d)
    usa = dict(groups).get("USA", date.fromisoformat(e["date"]))
    gap = (usa - d).days
    when = "is today" if gap == 0 else "is tomorrow" if gap == 1 else "is in 2 days"
    differs = len({g[1] for g in groups}) > 1
    te, num = (lambda s, w="Medium": font("te", s, w)), (lambda s, w="Regular": font("num", s, w))

    def hook(t):
        im = Image.new("RGB", (W, H), TURMERIC); dr = ImageDraw.Draw(im)
        pop(dr, 640, e["te"], te(120, "SemiBold"), RED, t, 0.0, TURMERIC)
        pop(dr, 840, e["en"], num(84, "Bold"), INK, t, 0.15, TURMERIC)
        pop(dr, 960, when + " in the USA", num(66, "Medium"), INK, t, 0.4, TURMERIC)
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
        pop(dr, 1240, "42 cities · Telugu, Kannada, Tamil, Malayalam · free", num(38), "#e8d9bd", t, 1.2, INK)
        return im

    segs = [(2.6, hook), (5.2 if differs else 3.5, table)]
    if differs:
        segs.append((4.0, why))
    segs.append((3.4, cta))
    us_s, other = usa.strftime("%b ") + str(usa.day), [g for g in groups if g[1] != usa]
    if other:
        o = other[0][1]
        title = f"{e['en']}: USA {us_s}, but {' & '.join(sorted((g for g, _ in other), key=['UK', 'Australia', 'Gulf', 'Singapore', 'Canada'].index)[:2])} {o.strftime('%b ')}{o.day} | {e['te']} #shorts"
    else:
        title = f"{e['en']} {usa.year}: {usa.strftime('%A %b ')}{usa.day} in USA | {e['te']} #shorts"
    lines = [f"{e['en']} ({e['te']}) by country, from local sunrise:"]
    lines += [f"{g}: {dt.strftime('%A %b ')}{dt.day}" for g, dt in groups]
    lines += ["", "A tithi is counted at your own sunrise, so dates from India-based calendars can be a day off abroad.",
              "Exact date and times for your city: https://nripanchang.com/?utm_source=youtube&utm_medium=shorts&utm_campaign=event",
              "", "#Ekadashi #TeluguPanchangam #NRI" if e["kind"] == "ekadashi" else "#TeluguPanchangam #Festival #NRI"]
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
        pop(dr, 640, "రాహు కాలం", te(130, "SemiBold"), RED, t, 0.0, TURMERIC)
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
              "Your city's Rahu Kalam, Yamagandam and tithi: https://nripanchang.com/?utm_source=youtube&utm_medium=shorts&utm_campaign=rahu",
              "", "#RahuKalam #TeluguPanchangam #NRI"]
    return ([(2.4, hook), (0.4 + 0.5 * len(rows) + 2.4, chart), (3.2, cta)],
            dict(title=f"Rahu Kalam today ({ds}) in USA, UK, Dubai, Sydney | రాహు కాలం #shorts"[:100],
                 description="\n".join(lines)))


def fmt_daily(x: dict):
    """The original four-leaf daily panchangam, with a hook card first."""
    d = x["d"]; num = lambda s, w="Regular": font("num", s, w)
    te = lambda s, w="Medium": font("te", s, w)

    def hook(t):
        im = Image.new("RGB", (W, H), TURMERIC); dr = ImageDraw.Draw(im)
        pop(dr, 600, "నేటి పంచాంగం", te(120, "SemiBold"), RED, t, 0.0, TURMERIC)
        pop(dr, 800, "Today's panchangam", num(84, "Bold"), INK, t, 0.25, TURMERIC)
        pop(dr, 920, "in 15 seconds", num(84, "Bold"), INK, t, 0.6, TURMERIC)
        return im
    still = [(lambda im: (lambda t: im))(im) for im in scenes(x)]
    m = meta(x)
    m["title"] = m["title"].replace("Telugu Panchangam today", "నేటి పంచాంగం | Telugu Panchangam")[:100]
    return [(1.8, hook)] + [(3.4, f) for f in still], m


def choose(x: dict):
    e = x["next"]
    if e and e["days"] <= 2:
        return "event", fmt_event(x)
    return ("race", fmt_race(x)) if x["d"].toordinal() % 2 == 0 else ("daily", fmt_daily(x))


def render(segs, out: Path) -> None:
    fade = 8
    total = sum(s for s, _ in segs)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        drone(tmp / "a.wav", total)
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
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(out)], check=True)


def meta(x: dict) -> dict:
    d, day = x["d"], x["day"]
    ds = d.strftime("%a %b ") + str(d.day) + d.strftime(", %Y")
    e = x["next"]
    lines = [f"Telugu panchangam for {d.strftime('%A, %B ')}{d.day}, {d.year}.",
             f"Tithi: {day['tithi'][0]['en']} ({day['tithi'][0]['te']}) till {day['tithi'][0]['end']} US Central.",
             f"Nakshatra: {day['nakshatra'][0]['en']} till {day['nakshatra'][0]['end']}.",
             "Rahu Kalam: " + "; ".join(f"{c} {s}" for c, s in x["rahu"]) + "."]
    if e:
        lines.append(f"Next: {e['en']} on {date.fromisoformat(e['date']).strftime('%b ')}{date.fromisoformat(e['date']).day}.")
    lines += ["", "Exact sunrise-based times for 42 cities in the USA, Canada, UK, Australia, the Gulf and Singapore,"
              " in Telugu, Kannada, Tamil and Malayalam: https://nripanchang.com/?utm_source=youtube&utm_medium=shorts",
              "", "#TeluguPanchangam #Panchangam #RahuKalam #Tithi #TeluguUSA #Shorts"]
    return dict(title=f"Telugu Panchangam today, {ds} | Tithi, Rahu Kalam for USA #shorts"[:100],
                description="\n".join(lines),
                tags=["telugu panchangam", "panchangam today", "rahu kalam today", "tithi today", "telugu calendar usa",
                      "nri panchang", "ekadashi"])



def main() -> None:
    d = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else datetime.now(ZoneInfo("America/New_York")).date()
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(f"short-{d}.mp4")
    x = data_for(d)
    fmt = os.environ.get("SHORTS_FORMAT")
    kind, (segs, m) = (fmt, {"event": fmt_event, "race": fmt_race, "daily": fmt_daily}[fmt](x)) if fmt else choose(x)
    render(segs, out)
    base = meta(x)
    m = dict(base, **m, format=kind)
    print(json.dumps(dict(m, file=str(out)), ensure_ascii=False))


if __name__ == "__main__":
    main()
