#!/usr/bin/env python3
"""Draw the new-logo PNGs: favicons, app icons, logo PNG and the link-preview image (og-image).
Run from the repository root:  python3 _build/images.py"""
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
A = ROOT / "assets"
NAVY, GREEN, WHITE = (11, 46, 94), (34, 180, 85), (255, 255, 255)
GL = {
    "T": (80, [("k", "M0 0H80V22H51V100H29V22H0Z")]),
    "B": (84, [("g", "M22 0H62L84 22V75H62V58H22V75H0V22Z M22 22V38H62V22Z"), ("k", "M0 78H84L62 100H0Z")]),
    "C": (78, [("k", "M18 0H78V22H26L22 26V74L26 78H78V100H18L0 82V18Z")]),
    "W": (118, [("k", "M0 0H22V78H48V30H70V78H96V0H118V100H0Z")]),
    "I": (22, [("g", "M0 0H22V100H0Z")]),
    "N": (82, [("k", "M0 0H24L60 62V0H82V100H58L22 38V100H0Z")]),
}


def polys(d):
    """M/H/V/L/Z path -> list of point lists (first = outer, rest = holes)."""
    out, cur, x, y = [], None, 0.0, 0.0
    for cmd, args in re.findall(r"([MHVLZ])([^MHVLZ]*)", d):
        n = [float(v) for v in re.findall(r"-?\d+\.?\d*", args)]
        if cmd == "M":
            x, y = n[0], n[1]; cur = [(x, y)]; out.append(cur)
        elif cmd == "H":
            x = n[0]; cur.append((x, y))
        elif cmd == "V":
            y = n[0]; cur.append((x, y))
        elif cmd == "L":
            x, y = n[0], n[1]; cur.append((x, y))
    return out


def draw_glyphs(dr, letters, ox, oy, s, ink, bg):
    for x, parts in letters:
        for c, d in parts:
            ps = polys(d)
            col = GREEN if c == "g" else ink
            for i, p in enumerate(ps):
                dr.polygon([(ox + (x + px) * s, oy + py * s) for px, py in p], fill=col if i == 0 else bg)


def runs():
    x, out = 0, []
    for word, gap in (("TBC", 40), ("TWIN", 0)):
        for ch in word:
            w, parts = GL[ch]; out.append((x, parts)); x += w + 12
        if gap:
            x += gap - 12
    return out, x - 12


def font(names, size):
    for n in names:
        for base in ("/System/Library/Fonts/Supplemental/", "/System/Library/Fonts/", "/Library/Fonts/"):
            try:
                return ImageFont.truetype(base + n, size)
            except OSError:
                pass
    return ImageFont.load_default()


def icon(size, pad=0.16, radius=0.2):
    S = size * 4
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * radius), fill=WHITE)
    s = S * (1 - 2 * pad) / 100
    ox = (S - 84 * s) / 2
    draw_glyphs(dr, [(0, GL["B"][1])], ox, S * pad, s, NAVY, WHITE)
    return im.resize((size, size), Image.LANCZOS)


def logo_png(width=1200):
    letters, W = runs()
    S = 4; s = width * S / W
    H = int(152 * s)
    im = Image.new("RGBA", (width * S, H), (255, 255, 255, 0))
    dr = ImageDraw.Draw(im)
    draw_glyphs(dr, letters, 0, 0, s, NAVY, (255, 255, 255, 0))
    f = font(["Arial Bold.ttf", "Arial.ttf"], int(20 * s))
    text = "AI CONSULTATION BOUTIQUE"
    # spread letters across the full width, like the SVG textLength
    widths = [dr.textlength(ch, font=f) for ch in text]
    gap = (width * S - sum(widths)) / (len(text) - 1)
    x = 0
    for ch, w in zip(text, widths):
        dr.text((x, 128 * s), ch, font=f, fill=NAVY); x += w + gap
    return im.resize((width, H // S), Image.LANCZOS)


def og():
    Wd, Ht, S = 1200, 630, 2
    im = Image.new("RGB", (Wd * S, Ht * S), WHITE)
    glow = Image.new("RGB", (Wd * S, Ht * S), WHITE)
    g = ImageDraw.Draw(glow)
    g.ellipse([-500 * S, -500 * S, 600 * S, 400 * S], fill=(226, 234, 246))
    g.ellipse([800 * S, -200 * S, 1500 * S, 400 * S], fill=(250, 240, 222))
    g.ellipse([450 * S, 380 * S, 1000 * S, 800 * S], fill=(228, 246, 234))
    im = Image.blend(im, glow.filter(ImageFilter.GaussianBlur(120 * S)), 1)
    lg = logo_png(980 * S)
    im.paste(lg, ((Wd * S - lg.width) // 2, 120 * S), lg)
    dr = ImageDraw.Draw(im)
    f1 = font(["Georgia.ttf"], 44 * S)
    t1 = "AI Transformation, with certainty."
    dr.text(((Wd * S - dr.textlength(t1, font=f1)) / 2, 380 * S), t1, font=f1, fill=NAVY)
    f2 = font(["Arial Bold.ttf", "Arial.ttf"], 20 * S)
    t2 = "CLAUDE PARTNER NETWORK  ·  AWS PARTNER  ·  NVIDIA PARTNER"
    dr.text(((Wd * S - dr.textlength(t2, font=f2)) / 2, 520 * S), t2, font=f2, fill=(74, 91, 117))
    dr.rectangle([0, Ht * S - 10 * S, Wd * S, Ht * S], fill=NAVY)
    return im.resize((Wd, Ht), Image.LANCZOS)


if __name__ == "__main__":
    icon(32).save(A / "favicon-32.png")
    icon(180, radius=0).save(A / "apple-touch-icon.png")
    icon(192).save(A / "icon-192.png")
    icon(512).save(A / "icon-512.png")
    icon(48).save(A / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    lp = logo_png(1200)
    bg = Image.new("RGB", lp.size, WHITE); bg.paste(lp, (0, 0), lp); bg.save(A / "tbctwin-logo.png")
    og().save(A / "og-image.png", optimize=True)
    print("images written")
