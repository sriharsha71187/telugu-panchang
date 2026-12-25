"""Make the pictures of the birth chart page: planet surfaces (static/kundli/*.webp) and the bright stars (stars.json).

Usage: python tools/kundli_art.py stars.6.json      (needs numpy and pillow)
The surfaces are drawn here from layered noise, not taken from photographs. stars.6.json is the star list of
d3-celestial (Olaf Frohn, BSD-3-Clause): https://github.com/ofrohn/d3-celestial
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

OUT = Path(__file__).parent.parent / "static" / "kundli"
W, H = 512, 256
lon, lat = np.meshgrid(np.linspace(0, 2 * math.pi, W, endpoint=False), np.linspace(math.pi / 2, -math.pi / 2, H))
BALL = np.stack([np.cos(lat) * np.cos(lon), np.sin(lat), np.cos(lat) * np.sin(lon)], -1)  # points on the ball: no seam, no pinched poles


def noise(p, seed):
    """Smooth value noise on 3D points, 0..1."""
    grid = np.random.default_rng(seed).random((32, 32, 32))
    i = np.floor(p).astype(int)
    f = p - i
    f = f * f * (3 - 2 * f)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = np.abs(1 - dx - f[..., 0]) * np.abs(1 - dy - f[..., 1]) * np.abs(1 - dz - f[..., 2])
                out = out + w * grid[(i[..., 0] + dx) % 32, (i[..., 1] + dy) % 32, (i[..., 2] + dz) % 32]
    return out


def fbm(scale, seed, octaves=5, p=BALL):
    total = sum(noise(p * scale * 2**k + 50, seed + k) / 2**k for k in range(octaves))
    return total / (2 - 2 ** (1 - octaves))


def ramp(v, *stops):
    v = np.clip(v, 0, 1)
    at = [s[0] for s in stops]
    return np.stack([np.interp(v, at, [int(s[1][k:k + 2], 16) for s in stops]) for k in (1, 3, 5)], -1)


def norm(v):
    lo, hi = np.percentile(v, (1, 99))
    return np.clip((v - lo) / (hi - lo), 0, 1)


def craters(n, seed, big):
    """Shading of n bowl-shaped craters with bright rims."""
    r = np.random.default_rng(seed)
    out = np.zeros((H, W))
    for _ in range(n):
        c = r.normal(size=3)
        c /= np.linalg.norm(c)
        size = big * r.pareto(2.2) * 0.35 + 0.018
        d = np.arccos(np.clip(BALL @ c, -1, 1)) / min(size, big)
        out += np.where(d < 1, -0.16 * (1 - d**4), 0) + 0.2 * np.exp(-((d - 1.05) / 0.16) ** 2)
    return out


def save(name, rgb):
    Image.fromarray(np.clip(rgb, 0, 255).astype("uint8")).save(OUT / f"{name}.webp", quality=82, method=6)


def bands(stops, wobble, seed):
    y = lat / math.pi + 0.5 + wobble * (fbm(2.2, seed) - 0.5) + wobble * 0.5 * (fbm(7, seed + 9) - 0.5)
    return ramp(y, *stops)


def surfaces():
    cells = np.abs(fbm(9, 3) - 0.5) * 2
    save("sun", ramp(1 - norm(cells) * 0.75 + (fbm(3, 5) - 0.5) * 0.5, (0, "#d9480a"), (0.45, "#f28a13"), (0.8, "#ffc02e"), (1, "#ffe98a")))
    seas = norm(fbm(1.5, 21))
    save("moon", ramp(seas, (0, "#77757a"), (0.35, "#93908f"), (0.5, "#c9c5bd"), (1, "#e9e5da")) * (1 + craters(170, 4, 0.16) + 0.16 * (fbm(12, 8) - 0.5))[..., None])
    land = norm(fbm(1.7, 31))
    mars = ramp(land, (0, "#5f2416"), (0.35, "#96401f"), (0.65, "#c4602f"), (1, "#e39a63")) * (1 + craters(60, 6, 0.1) * 0.6 + 0.2 * (fbm(11, 35) - 0.5))[..., None]
    ice = np.clip((np.abs(lat) - 1.31 + 0.25 * (fbm(5, 38) - 0.5)) * 14, 0, 1)[..., None]
    save("mars", mars * (1 - ice) + np.array([246, 238, 228]) * ice)
    save("mercury", ramp(norm(fbm(3, 41)), (0, "#5b5148"), (0.5, "#8d7f70"), (1, "#c2b29c")) * (1 + craters(260, 9, 0.1))[..., None])
    swirl = BALL * np.array([1, 3.2, 1])
    save("venus", ramp(norm(fbm(1.6, 51, p=swirl) + 0.12 * np.sin(lat * 6)), (0, "#c08a3e"), (0.45, "#e3bd78"), (0.8, "#f5e2b4"), (1, "#fff6dc")))
    jup = bands([(0, "#8a6f5a"), (0.14, "#a98a6c"), (0.24, "#d9c3a0"), (0.31, "#a5613a"), (0.38, "#b9784c"), (0.42, "#efe2c8"), (0.54, "#f3e8d2"),
                 (0.58, "#9c5530"), (0.66, "#b06d43"), (0.7, "#e6d3b3"), (0.8, "#c3a07a"), (0.88, "#a48465"), (1, "#7d6552")], 0.055, 61)
    dx = np.arccos(np.clip(np.cos(lon - 3.6), -1, 1)) / 0.36 * np.cos(lat)
    spot = np.exp(-((dx**2 + ((lat + 0.38) / 0.15) ** 2) ** 2))[..., None]
    save("jupiter", jup * (1 - spot) + np.array([186, 74, 44]) * spot)
    save("saturn", bands([(0, "#a58f66"), (0.2, "#c9b07d"), (0.35, "#e0ca98"), (0.5, "#f0dfb4"), (0.62, "#d8bf8a"), (0.75, "#cdb27c"), (1, "#97835e")], 0.02, 71))
    # Saturn's ring, inner edge at the left: brightness and gaps along the radius
    x = np.linspace(0, 1, 256)
    rng = np.random.default_rng(7)
    fine = np.interp(x, np.linspace(0, 1, 60), rng.random(60))
    alpha = np.interp(x, [0, 0.05, 0.25, 0.3, 0.68, 0.7, 0.75, 0.77, 0.96, 1], [0, 0.25, 0.45, 0.95, 0.95, 0.08, 0.08, 0.8, 0.7, 0]) * (0.75 + 0.25 * fine)
    tone = ramp(0.4 + 0.6 * fine, (0, "#8d7850"), (1, "#f2e2b8"))
    strip = np.repeat(np.concatenate([tone, alpha[:, None] * 255], -1)[None], 4, 0)
    Image.fromarray(strip.astype("uint8"), "RGBA").save(OUT / "ring.png")


def stars(src):
    e = math.radians(23.4393)
    rows = []
    for f in json.load(open(src, encoding="utf-8"))["features"]:
        mag = f["properties"]["mag"]
        if mag > 4.7:
            continue
        ra, dec = (math.radians(v) for v in f["geometry"]["coordinates"])
        x, y, z = math.cos(dec) * math.cos(ra), math.cos(dec) * math.sin(ra), math.sin(dec)
        y, z = y * math.cos(e) + z * math.sin(e), z * math.cos(e) - y * math.sin(e)
        rows.append([round(math.degrees(math.atan2(y, x)) % 360, 1), round(math.degrees(math.asin(z)), 1), round(mag, 1)])
    # J2000 ecliptic longitude, latitude, brightness
    (OUT / "stars.json").write_text(json.dumps(sorted(rows, key=lambda r: r[2]), separators=(",", ":")))
    print(len(rows), "stars")


if __name__ == "__main__":
    surfaces()
    stars(sys.argv[1])
