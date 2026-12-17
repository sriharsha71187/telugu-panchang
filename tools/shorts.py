"""Make a 15-second vertical video (YouTube Short) of today's Telugu panchangam from the site's engine.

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


def drone(path: Path, secs: float, sr: int = 44100) -> None:
    """Soft tanpura-like drone (Sa-Pa-Sa-Sa plucks with harmonics), synthesized here."""
    t = np.arange(int(secs * sr)) / sr
    sa = 130.81  # C3
    out = np.zeros_like(t)
    for k, f in enumerate([sa * 1.5, sa * 2, sa * 2, sa]):
        for start in np.arange(k * 0.6, secs, 2.4):
            m = t >= start
            tt = t[m] - start
            env = np.exp(-tt / 1.8) * (1 - np.exp(-tt * 60))
            tone = sum(np.sin(2 * np.pi * f * h * tt) / h ** 1.2 for h in range(1, 9))
            out[m] += 0.12 * env * tone
    out *= np.minimum(1, np.minimum(t / 1.0, (secs - t) / 1.5))
    pcm = (np.clip(out / max(1e-9, np.abs(out).max()) * 0.5, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(sr), w.writeframes(pcm.tobytes())


def ffmpeg_bin() -> str:
    if shutil.which("ffmpeg"):
        return "ffmpeg"
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def render(x: dict, out: Path) -> None:
    sc = scenes(x)
    per, fade = SECS * FPS // len(sc), 12
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        drone(tmp / "a.wav", SECS)
        frames = [np.asarray(s, dtype=np.uint8) for s in sc]  # uint8 keeps memory low (runs in 1 GB sandboxes)
        ff = ffmpeg_bin()
        proc = subprocess.Popen([ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                                 "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                                 "-crf", "20", "-preset", "veryfast", "-threads", "2", str(tmp / "v.mp4")],
                                stdin=subprocess.PIPE)
        for i, f in enumerate(frames):
            for k in range(per):
                if i + 1 < len(frames) and k >= per - fade:
                    a = (k - (per - fade) + 1) / fade
                    f2 = (f.astype(np.uint16) * round((1 - a) * 256) + frames[i + 1].astype(np.uint16) * round(a * 256)) >> 8
                    proc.stdin.write(f2.astype(np.uint8).tobytes())
                else:
                    proc.stdin.write(f.tobytes())
        proc.stdin.close()
        if proc.wait():
            raise SystemExit("ffmpeg failed")
        # mux the drone in a second pass (one pass with a piped video and -shortest cut videos short)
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
    render(x, out)
    print(json.dumps(dict(meta(x), file=str(out)), ensure_ascii=False))


if __name__ == "__main__":
    main()
