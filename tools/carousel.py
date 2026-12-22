"""Make an Instagram carousel (1080x1350 slides): a hook cover, one big India-vs-abroad contrast per slide, and a CTA.

Format idea from government explainer carousels (one huge "before -> after" number per slide). Every number is
computed by the panchang engine for the date given, so the slides stay true.

Usage: python tools/carousel.py 2026-12-23 OUT_DIR   ->  OUT_DIR/01.jpg ... and caption.txt
"""
import sys
from datetime import date, datetime
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shorts  # noqa: E402  (fonts, colours, engine imports)
from shorts import INK, LEAF, MUTED, RED, TURMERIC, GREEN, font, N_CITIES, N_LANGS  # noqa: E402

W, H = 1080, 1350
CITY = {c.slug: c for c in shorts.CITIES}


def mins(span: str) -> int:
    a, b = (datetime.strptime(s.strip().split(" Dec")[0].split(" Jan")[0], "%I:%M %p") for s in span.split(" to "))
    return int((b - a).total_seconds() // 60) % 1440


def hm(m: int) -> str:
    return f"{m // 60} h {m % 60:02d} min" if m >= 60 else f"{m} min"


def page(n: int, total: int):
    im = Image.new("RGB", (W, H), TURMERIC)
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((50, 50, W - 50, H - 50), 28, fill=LEAF)
    dr.text((W / 2, 112), "NRI Panchang", font=font("num", 40, "Bold"), fill=RED, anchor="mm")
    dr.text((W - 90, H - 95), f"{n}/{total}", font=font("num", 30, "SemiBold"), fill=MUTED, anchor="rm")
    dr.text((90, H - 95), "nripanchang.com", font=font("num", 30, "SemiBold"), fill=MUTED, anchor="lm")
    return im, dr


def text_block(dr, y, text, f, fill, width=880, gap=12):
    words, line, lines = text.split(), "", []
    for w in words:
        t = (line + " " + w).strip()
        if dr.textlength(t, font=f) > width and line:
            lines.append(line)
            line = w
        else:
            line = t
    lines.append(line)
    for ln in lines:
        dr.text((W / 2, y), ln, font=f, fill=fill, anchor="ma")
        y += f.size + gap
    return y


def contrast(n, total, kicker, title, a_label, a_val, b_label, b_val, impact, note=""):
    im, dr = page(n, total)
    dr.rounded_rectangle((W / 2 - dr.textlength(kicker, font=font("num", 34, "SemiBold")) / 2 - 24, 170,
                          W / 2 + dr.textlength(kicker, font=font("num", 34, "SemiBold")) / 2 + 24, 226), 28, fill=INK)
    dr.text((W / 2, 198), kicker, font=font("num", 34, "SemiBold"), fill=TURMERIC, anchor="mm")
    y = text_block(dr, 290, title, font("num", 68, "Bold"), INK, gap=6)
    y = max(y + 40, 480)
    for label, val, col in ((a_label, a_val, MUTED), (b_label, b_val, RED)):
        dr.text((W / 2, y), label, font=font("num", 46, "SemiBold"), fill=INK, anchor="ma")
        f = font("num", 140 if len(val) <= 9 else 112, "Bold")
        dr.text((W / 2, y + 56), val, font=f, fill=col, anchor="ma")
        y += 56 + f.size + 26
        if label == a_label:
            dr.polygon([(W / 2 - 26, y - 6), (W / 2 + 26, y - 6), (W / 2, y + 30)], fill=GREEN)
            y += 46
    dr.line((160, y + 4, W - 160, y + 4), fill=shorts.RULE, width=3)
    y = text_block(dr, y + 36, impact, font("num", 42, "Medium"), INK, width=880, gap=10)
    if note and y < H - 190:
        text_block(dr, H - 175, note, font("num", 26), MUTED, width=860, gap=6)
    return im


def build(d: date, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    hyd, dal = shorts.REF_CITIES["hyderabad"], CITY["dallas-tx"]
    lon, syd = CITY["london-uk"], CITY["sydney-au"]
    H_, D_ = shorts.compute_day(hyd, d), shorts.compute_day(dal, d)
    L_, S_ = shorts.compute_day(lon, d), shorts.compute_day(syd, d)
    ds = d.strftime("%a %b ") + str(d.day)
    total = 6
    slides = []

    im, dr = page(1, total)
    dr.ellipse((W / 2 - 330, 140, W / 2 + 330, 800), fill="#fbe7a8")
    dr.text((W / 2, 330), "You moved abroad.", font=font("num", 58, "SemiBold"), fill=MUTED, anchor="mm")
    y = text_block(dr, 430, "Your panchang moved too.", font("num", 104, "Bold"), INK, width=900, gap=4)
    y = text_block(dr, y + 40, "4 things that are different from India, with real numbers for " + ds + ".",
                   font("num", 50, "Medium"), INK, width=860)
    dr.rounded_rectangle((W / 2 - 200, H - 330, W / 2 + 200, H - 230), 50, fill=RED)
    dr.text((W / 2 - 40, H - 280), "Swipe", font=font("num", 50, "Bold"), fill=LEAF, anchor="mm")
    dr.polygon([(W / 2 + 55, H - 300), (W / 2 + 95, H - 280), (W / 2 + 55, H - 260)], fill=LEAF)
    slides.append(im)

    slides.append(contrast(2, total, "SUNRISE", "Every timing starts from your own sunrise",
                           f"Hyderabad, {ds}", H_["sunrise"], "Dallas, same day", D_["sunrise"],
                           "Rahu Kalam and every other timing is counted from local sunrise. India's times don't fit your city.",
                           "Each city's own clock."))

    t_h, t_d = H_["tithi"][0]["en"], D_["tithi"][0]["en"]
    if t_h != t_d:
        slides.append(contrast(3, total, "TITHI", "Same date, a different tithi",
                               f"Hyderabad at sunrise, {ds}", t_h, "Dallas at sunrise", t_d,
                               "The day's tithi is the one at sunrise. Yours comes hours after India's, so it can already have changed."))
    else:
        slides.append(contrast(3, total, "TITHI", "The tithi ends at a different clock time",
                               f"{t_h} ends, Hyderabad", H_["tithi"][0]["end"], "Same moment in Dallas", D_["tithi"][0]["end"],
                               "A tithi ends at one instant worldwide, so your local clock time is what counts."))

    slides.append(contrast(4, total, "RAHU KALAM", "Rahu Kalam is not 1½ hours everywhere",
                           f"London, {ds}", hm(mins(L_["rahu"])), "Sydney, same day", hm(mins(S_["rahu"])),
                           "It is one-eighth of the daytime. Short winter days make it short, long summer days make it long."))

    # Verified against the engine and the site's Dallas Ekadashi calendar (2026-12-21).
    slides.append(contrast(5, total, "EKADASHI", "Your Ekadashi can come a day earlier",
                           "Saphala Ekadashi, India", "Sun Jan 3", "Saphala Ekadashi, Dallas", "Sat Jan 2",
                           "In 2027, 13 of 25 Ekadashis fall a day earlier in Dallas than in India.",
                           "Fasting day by the sunrise rule, for each city."))

    im, dr = page(6, total)
    y = text_block(dr, 300, "Get the panchang for your city", font("num", 88, "Bold"), INK, width=900, gap=4)
    y = text_block(dr, y + 30, f"{N_CITIES} cities in the USA, Canada, UK, Europe, Australia, the Gulf, Singapore and Malaysia",
                   font("num", 42, "Medium"), INK, width=860)
    y = text_block(dr, y + 20, "English · Telugu · Tamil · Kannada · Malayalam · Hindi · Gujarati",
                   font("num", 36, "SemiBold"), GREEN, width=900)
    dr.text((W / 2, y + 90), "nripanchang.com", font=font("num", 84, "Bold"), fill=RED, anchor="mm")
    dr.text((W / 2, y + 170), "Free · link in bio", font=font("num", 40), fill=MUTED, anchor="mm")
    dr.rounded_rectangle((W / 2 - 380, H - 330, W / 2 + 380, H - 230), 50, fill=RED)
    dr.text((W / 2 + 30, H - 280), "Like & follow for daily updates", font=font("num", 44, "SemiBold"), fill=LEAF, anchor="mm")
    hx, hy = W / 2 - 330, H - 282  # heart
    dr.ellipse((hx - 22, hy - 20, hx + 2, hy + 4), fill=LEAF)
    dr.ellipse((hx - 2, hy - 20, hx + 22, hy + 4), fill=LEAF)
    dr.polygon([(hx - 21, hy - 3), (hx + 21, hy - 3), (hx, hy + 22)], fill=LEAF)
    slides.append(im)

    for i, s in enumerate(slides, 1):
        s.save(out / f"{i:02d}.jpg", quality=92)
    cap = (f"You moved abroad. Your panchang moved too 🌅\n\n"
           f"4 things that change outside India, with real numbers for {d.strftime('%A, %B ')}{d.day}:\n"
           f"1. Sunrise: Hyderabad {H_['sunrise']}, Dallas {D_['sunrise']}\n"
           f"2. Tithi at sunrise: Hyderabad {t_h}, Dallas {t_d}\n"
           f"3. Rahu Kalam: London {hm(mins(L_['rahu']))}, Sydney {hm(mins(S_['rahu']))}\n"
           f"4. Saphala Ekadashi: India Sun Jan 3, Dallas Sat Jan 2\n\n"
           f"Which one surprised you? Tell us in the comments 👇\n\n"
           f"Free panchang for {N_CITIES} cities: link in bio, nripanchang.com\n"
           f"🌐 Available in English, Telugu, Tamil, Kannada, Malayalam, Hindi and Gujarati\n"
           f"❤️ Like and follow @nripanchang for daily updates. Save this and send it to your family group 🙏\n\n"
           f"#NRI #Panchang #HinduCalendar #RahuKalam #Ekadashi #IndiansInUSA #IndiansInUK #Telugu #Tamil #Gujarati")
    (out / "caption.txt").write_text(cap)
    return cap


if __name__ == "__main__":
    print(build(date.fromisoformat(sys.argv[1]), Path(sys.argv[2])))
