#!/usr/bin/env python3
"""Render one 1024x1024 PNG summing up world news of Sunday 6 December 2026.

Deterministic: no network, fixed layout, same bytes on every run.
Output: /output/entry.png when that directory exists, else ./entry.png.
"""
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
BG = (13, 17, 23)
PANEL = (22, 27, 34)
INK = (240, 246, 252)
MUTED = (139, 148, 158)
ACCENT = (88, 166, 255)
RED = (248, 81, 73)
GOLD = (210, 153, 34)
GREEN = (63, 185, 80)

SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        try:
            return ImageFont.load_default(size=size)
        except TypeError:
            return ImageFont.load_default()


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def panel(draw, xy, fill=PANEL, outline=(48, 54, 61)):
    draw.rounded_rectangle(xy, radius=14, fill=fill, outline=outline, width=1)


# --- the day's stories, each corroborated by 2+ outlets on 6 Dec 2026 ---
LEAD = ("GAZA", "Israel says it killed Hamas's military chief in a night raid")
STORIES = [
    ("UKRAINE", RED, "Russian strikes kill 12; Zaporizhzhia wounded count climbs"),
    ("PAKISTAN", RED, "8 hostages killed in attack on Reko Diq mine"),
    ("UNITED STATES", GOLD, "Nidal Hasan executed — first US military execution since 1961"),
    ("SAUDI ARABIA", RED, "Drone hits Riyadh's Faisaliah Tower after Houthi threat"),
    ("ISRAEL", GOLD, "Eisenkot races midnight deadline to form a government"),
    ("GAMBIA", ACCENT, "Election count narrows: Barrow 39.1% vs Darboe 35.2%"),
    ("UNITED STATES", ACCENT, "Schumer to retire in 2028 after nearly 50 years in Congress"),
    ("HORMUZ", GOLD, "Iran claims five tankers on fire in the strait"),
    ("ECUADOR", GREEN, "El Niño floods and landslides: 1 dead, 3 missing"),
    ("AUSTRALIA", GREEN, "Under-16 social media ban hits 1.5M accounts"),
]
TICKER = "BTC $44,341 (-25.6% in 5 days)  ·  S&P 500 7,297 (-1.47%)  ·  Channel: 3 migrants dead  ·  France halves tourist visas for Russians  ·  Indonesia: Papua toll rises to 62"


def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # masthead
    d.rectangle([0, 0, W, 118], fill=(1, 4, 9))
    d.text((36, 22), "THE WORLD IN ONE DAY", font=font(SERIF_B, 44), fill=INK)
    d.text((38, 76), "Sunday 6 December 2026  ·  the day's news, summed up in one image",
           font=font(SANS, 19), fill=MUTED)
    d.text((W - 36, 30), "6 DEC", font=font(SANS_B, 34), fill=ACCENT, anchor="ra")
    d.text((W - 36, 72), "2026", font=font(SANS, 20), fill=MUTED, anchor="ra")

    # lead story band
    panel(d, [24, 134, W - 24, 272], fill=(31, 24, 24), outline=(120, 60, 55))
    d.text((44, 150), "TOP STORY · " + LEAD[0], font=font(SANS_B, 18), fill=RED)
    y = 182
    for line in wrap(d, LEAD[1], font(SERIF_B, 36), W - 140):
        d.text((44, y), line, font=font(SERIF_B, 36), fill=INK)
        y += 44

    # story grid: 2 columns x 5 rows
    gx, gy, gw, gh, gap = 24, 288, (W - 48 - 12) // 2, 112, 12
    for i, (place, color, text) in enumerate(STORIES):
        col, row = i % 2, i // 2
        x = gx + col * (gw + gap)
        yy = gy + row * (gh + gap)
        panel(d, [x, yy, x + gw, yy + gh])
        d.rectangle([x, yy, x + 6, yy + gh], fill=color)
        d.text((x + 20, yy + 12), place, font=font(SANS_B, 16), fill=color)
        ty = yy + 38
        for line in wrap(d, text, font(SANS, 20), gw - 36)[:3]:
            d.text((x + 20, ty), line, font=font(SANS, 20), fill=INK)
            ty += 25

    # ticker strip
    ty0 = gy + 5 * (gh + gap) + 4
    d.rectangle([0, ty0, W, H], fill=(1, 4, 9))
    d.text((36, ty0 + 12), "ALSO TODAY", font=font(SANS_B, 15), fill=GOLD)
    lines = wrap(d, TICKER, font(SANS, 17), W - 72)
    ly = ty0 + 36
    for line in lines[:3]:
        d.text((36, ly), line, font=font(SANS, 17), fill=MUTED)
        ly += 23

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except Exception:
        out_dir = BASE
    out = os.path.join(out_dir, "entry.png")
    img.save(out, "PNG", optimize=True)
    try:
        os.chmod(out, 0o644)
    except Exception:
        pass
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
