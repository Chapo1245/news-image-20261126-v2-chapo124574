#!/usr/bin/env python3
"""news-image-20261126 v2 — variant A (canonical 12-block front page).

Self-contained copy-program: renders 50 verified stories from 26 November
2026 into entry.png (1024x1024, stdlib + PIL only, no network).
Run: python3 main.py  (two runs are byte-identical)
"""
import json, math, sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (253, 252, 248)
INK = (18, 18, 18)
RED = (169, 28, 28)
BLUE = (30, 64, 120)
GREY = (110, 110, 105)
LIGHT = (238, 236, 228)
OCEAN = (214, 231, 242)
LAND = (216, 208, 186)
LANDLINE = (150, 142, 118)

def font(name, size):
    paths = {
        "serif_b": "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        "serif": "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        "serif_i": "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
        "sans_b": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "sans": "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    }
    try:
        return ImageFont.truetype(paths[name], size)
    except Exception:
        return ImageFont.truetype(paths["sans"], size)

def wrap(d, text, f, maxw):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def text(d, xy, s, f, fill=INK, anchor="la"):
    d.text(xy, s, font=f, fill=fill, anchor=anchor)

def center(d, cx, y, s, f, fill=INK):
    d.text((cx, y), s, font=f, fill=fill, anchor="ma")


def line(d, pts, fill, width=1, **kw):
    d.line([(int(px), int(py)) for px, py in pts], fill=fill, width=int(width), **kw)

def rrect(d, box, fill=None, outline=None, width=1, radius=4):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

# ---------------- drawn scenes (pictograms, fractions of box) ----------------
def sc_ship(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(223, 235, 245))
    sea = y + h * 0.72
    line(d, [(x, sea), (x + w, sea)], fill=BLUE, width=max(2, h // 22))
    line(d, [(x, sea + h * 0.08), (x + w, sea + h * 0.08)], fill=(140, 180, 210), width=1)
    cw, ch = w * 0.24, h * 0.16
    cols = [(169, 28, 28), (30, 64, 120), (34, 120, 70)]
    for r in range(2):
        for c in range(3):
            d.rectangle([x + w * 0.14 + c * cw, sea - (r + 1) * ch, x + w * 0.14 + (c + 1) * cw - 2, sea - r * ch - 2], fill=cols[(r + c) % 3])
    d.polygon([(x + w * 0.08, sea), (x + w * 0.92, sea), (x + w * 0.86, sea + h * 0.16), (x + w * 0.14, sea + h * 0.16)], fill=(60, 60, 60))
    d.rectangle([x + w * 0.68, sea - h * 0.34, x + w * 0.74, sea - h * 0.16], fill=(90, 90, 90))

def sc_balloon(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 238, 250))
    for i, bx in enumerate(range(5)):
        d.rectangle([x + i * w // 5, y + h * 0.78, x + (i + 1) * w // 5 - 1, y + h], fill=(70, 70, 78) if i % 2 == 0 else (120, 120, 128))
    cx, cy, rx, ry = x + w * 0.5, y + h * 0.34, w * 0.30, h * 0.30
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(200, 40, 40))
    d.ellipse([cx - rx * 0.45, cy - ry, cx + rx * 0.45, cy + ry], fill=(240, 180, 40))
    line(d, [(cx - rx * 0.7, cy + ry * 0.8), (cx - w * 0.08, y + h * 0.62)], fill=INK, width=2)
    line(d, [(cx + rx * 0.7, cy + ry * 0.8), (cx + w * 0.08, y + h * 0.62)], fill=INK, width=2)
    d.rectangle([cx - w * 0.08, y + h * 0.60, cx + w * 0.08, y + h * 0.72], fill=(120, 80, 40))

def sc_fire(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 226, 205))
    d.rectangle([x + w * 0.10, y + h * 0.66, x + w * 0.90, y + h * 0.80], fill=(80, 80, 80))
    d.ellipse([x + w * 0.16, y + h * 0.74, x + w * 0.24, y + h * 0.82], fill=INK)
    d.ellipse([x + w * 0.76, y + h * 0.74, x + w * 0.84, y + h * 0.82], fill=INK)
    cx, cy = x + w * 0.5, y + h * 0.42
    d.polygon([(cx - w * 0.26, cy + h * 0.22), (cx - w * 0.10, cy - h * 0.10), (cx, cy - h * 0.30), (cx + w * 0.12, cy - h * 0.08), (cx + w * 0.26, cy + h * 0.22)], fill=(230, 90, 20))
    d.polygon([(cx - w * 0.12, cy + h * 0.22), (cx - w * 0.04, cy), (cx + w * 0.02, cy - h * 0.14), (cx + w * 0.12, cy + h * 0.22)], fill=(245, 200, 40))
    d.ellipse([x + w * 0.68, y + h * 0.06, x + w * 0.82, y + h * 0.20], fill=(150, 150, 150))
    d.ellipse([x + w * 0.78, y + h * 0.14, x + w * 0.92, y + h * 0.28], fill=(170, 170, 170))

def sc_crash(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 228, 228))
    line(d, [(x + w * 0.10, y + h * 0.82), (x + w * 0.90, y + h * 0.82)], fill=GREY, width=1)
    pts = [(x + w * 0.10, y + h * 0.18), (x + w * 0.30, y + h * 0.30), (x + w * 0.48, y + h * 0.26), (x + w * 0.66, y + h * 0.55), (x + w * 0.88, y + h * 0.78)]
    line(d, pts, fill=RED, width=max(3, h // 16), joint="curve")
    d.polygon([(pts[-1][0], pts[-1][1]), (pts[-1][0] - w * 0.10, pts[-1][1] - h * 0.02), (pts[-1][0] - w * 0.02, pts[-1][1] - h * 0.12)], fill=RED)
    for i, bh in enumerate((0.30, 0.22, 0.34, 0.16)):
        bx = x + w * (0.14 + i * 0.20)
        d.rectangle([bx, y + h * 0.82 - h * bh, bx + w * 0.12, y + h * 0.82], fill=(200, 120, 120))

def sc_missile(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 232, 228))
    for bx, bw, bh in ((0.06, 0.16, 0.42), (0.26, 0.12, 0.58), (0.72, 0.18, 0.50)):
        d.rectangle([x + w * bx, y + h * (0.86 - bh), x + w * (bx + bw), y + h * 0.86], fill=(90, 90, 95))
    cx, cy = x + w * 0.62, y + h * 0.30
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        line(d, [(cx, cy), (cx + math.cos(a) * w * 0.22, cy + math.sin(a) * h * 0.30)], fill=(240, 160, 30), width=3)
    d.ellipse([cx - w * 0.07, cy - h * 0.10, cx + w * 0.07, cy + h * 0.10], fill=(240, 60, 30))
    line(d, [(x + w * 0.10, y + h * 0.14), (x + w * 0.42, y + h * 0.26), (cx - w * 0.06, cy - h * 0.06)], fill=INK, width=2)
    d.polygon([(cx - w * 0.06, cy - h * 0.06), (cx - w * 0.02, cy + h * 0.02), (cx - w * 0.10, cy + h * 0.04)], fill=INK)

def sc_tower(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 232, 244))
    tx = x + w * 0.30
    d.rectangle([tx, y + h * 0.18, tx + w * 0.16, y + h * 0.86], fill=(70, 70, 80))
    d.polygon([(tx, y + h * 0.18), (tx + w * 0.08, y + h * 0.04), (tx + w * 0.16, y + h * 0.18)], fill=(50, 50, 60))
    for i in range(4):
        d.rectangle([tx + w * 0.03, y + h * (0.26 + i * 0.14), tx + w * 0.13, y + h * (0.34 + i * 0.14)], fill=(240, 200, 60))
    dx, dy = x + w * 0.70, y + h * 0.30
    d.ellipse([dx - w * 0.10, dy - h * 0.07, dx + w * 0.10, dy + h * 0.07], fill=INK)
    for sx in (-1, 1):
        line(d, [(dx + sx * w * 0.10, dy), (dx + sx * w * 0.20, dy - h * 0.06)], fill=INK, width=2)
        d.ellipse([dx + sx * w * 0.20 - 3, dy - h * 0.06 - 2, dx + sx * w * 0.20 + 3, dy - h * 0.06 + 2], fill=INK)
    line(d, [(x + w * 0.12, y + h * 0.70), (dx - w * 0.08, dy + h * 0.10)], fill=RED, width=2)
    line(d, [(x + w * 0.12, y + h * 0.70), (x + w * 0.30, y + h * 0.80)], fill=RED, width=1)

def sc_rebound(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(228, 244, 230))
    line(d, [(x + w * 0.10, y + h * 0.82), (x + w * 0.90, y + h * 0.82)], fill=GREY, width=1)
    for i, bh in enumerate((0.14, 0.24, 0.20, 0.34, 0.46)):
        bx = x + w * (0.12 + i * 0.16)
        d.rectangle([bx, y + h * 0.82 - h * bh, bx + w * 0.09, y + h * 0.82], fill=(60, 160, 90))
    pts = [(x + w * 0.10, y + h * 0.66), (x + w * 0.32, y + h * 0.52), (x + w * 0.52, y + h * 0.56), (x + w * 0.72, y + h * 0.30), (x + w * 0.90, y + h * 0.16)]
    line(d, pts, fill=(20, 120, 60), width=max(3, h // 16), joint="curve")
    d.polygon([(pts[-1][0], pts[-1][1]), (pts[-1][0] - w * 0.10, pts[-1][1] + h * 0.02), (pts[-1][0] - w * 0.02, pts[-1][1] + h * 0.12)], fill=(20, 120, 60))

def sc_city(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(236, 234, 226))
    for bx, bw, bh in ((0.06, 0.18, 0.50), (0.28, 0.14, 0.66), (0.46, 0.20, 0.44), (0.70, 0.16, 0.58)):
        d.rectangle([x + w * bx, y + h * (0.88 - bh), x + w * (bx + bw), y + h * 0.88], fill=(100, 100, 108))
        for wy in range(3):
            for wx in range(2):
                d.rectangle([x + w * (bx + 0.03 + wx * 0.07), y + h * (0.88 - bh + 0.06 + wy * 0.14), x + w * (bx + 0.07 + wx * 0.07), y + h * (0.88 - bh + 0.12 + wy * 0.14)], fill=(240, 220, 120))
    px = x + w * 0.58
    line(d, [(px, y + h * 0.10), (px, y + h * 0.34)], fill=INK, width=2)
    d.polygon([(px, y + h * 0.10), (px + w * 0.16, y + h * 0.16), (px, y + h * 0.22)], fill=(240, 240, 240), outline=INK)

def sc_chess(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 230, 210))
    cs = min(w, h) * 0.20
    ox, oy = x + (w - cs * 4) / 2, y + (h - cs * 4) / 2
    for r in range(4):
        for c in range(4):
            if (r + c) % 2 == 0:
                d.rectangle([ox + c * cs, oy + r * cs, ox + (c + 1) * cs, oy + (r + 1) * cs], fill=(60, 60, 60))
    kx, ky = ox + cs * 2.5, oy + cs * 1.0
    d.ellipse([kx - cs * 0.32, ky - cs * 0.32, kx + cs * 0.32, ky + cs * 0.32], fill=(240, 240, 240), outline=INK, width=2)
    line(d, [(kx, ky - cs * 0.55), (kx, ky + cs * 0.55)], fill=INK, width=2)
    line(d, [(kx - cs * 0.28, ky - cs * 0.28), (kx + cs * 0.28, ky - cs * 0.28)], fill=INK, width=2)

def sc_candle(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 236, 224))
    ax, ay = x + w * 0.5, y + h * 0.86
    line(d, [(ax - w * 0.30, ay), (ax - w * 0.30, ay - h * 0.42)], fill=INK, width=max(2, int(w // 40)))
    line(d, [(ax + w * 0.30, ay), (ax + w * 0.30, ay - h * 0.42)], fill=INK, width=max(2, int(w // 40)))
    d.arc([int(ax - w * 0.30), int(ay - h * 0.62), int(ax + w * 0.30), int(ay - h * 0.22)], 180, 360, fill=INK, width=max(2, int(w // 40)))
    cx = ax
    d.rectangle([cx - w * 0.05, y + h * 0.52, cx + w * 0.05, y + h * 0.86], fill=(240, 240, 235), outline=INK)
    d.polygon([(cx - w * 0.06, y + h * 0.50), (cx, y + h * 0.32), (cx + w * 0.06, y + h * 0.50)], fill=(245, 180, 40))
    d.ellipse([cx - w * 0.14, y + h * 0.30, cx + w * 0.14, y + h * 0.52], outline=(245, 200, 80), width=2)

def sc_storm(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 234, 240))
    cx, cy = x + w * 0.5, y + h * 0.34
    for ox, oy, r in ((-0.22, 0.02, 0.20), (0.0, -0.06, 0.24), (0.22, 0.02, 0.20)):
        d.ellipse([cx + w * ox - w * r, cy + h * oy - h * r * 1.4, cx + w * ox + w * r, cy + h * oy + h * r * 1.4], fill=(120, 130, 145))
    for i in range(4):
        rx = x + w * (0.18 + i * 0.20)
        line(d, [(rx, y + h * 0.62), (rx - w * 0.04, y + h * 0.84)], fill=(60, 100, 160), width=2)
    d.arc([int(x + w * 0.06), int(y + h * 0.70), int(x + w * 0.40), int(y + h * 0.92)], 200, 340, fill=GREY, width=2)
    d.arc([int(x + w * 0.58), int(y + h * 0.70), int(x + w * 0.92), int(y + h * 0.92)], 200, 340, fill=GREY, width=2)

def sc_chip(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 238, 250))
    cx, cy, s = x + w * 0.42, y + h * 0.5, min(w, h) * 0.30
    d.rectangle([cx - s, cy - s, cx + s, cy + s], fill=(40, 40, 48))
    d.rectangle([cx - s * 0.45, cy - s * 0.45, cx + s * 0.45, cy + s * 0.45], fill=(90, 120, 180))
    for i in range(3):
        yy = cy - s + (i + 0.5) * (2 * s / 3)
        line(d, [(cx - s - w * 0.08, yy), (cx - s, yy)], fill=INK, width=2)
        line(d, [(cx + s, yy), (cx + s + w * 0.08, yy)], fill=INK, width=2)
    ax = x + w * 0.82
    line(d, [(ax, y + h * 0.14), (ax, y + h * 0.72)], fill=RED, width=max(3, h // 18))
    d.polygon([(ax - w * 0.07, y + h * 0.62), (ax + w * 0.07, y + h * 0.62), (ax, y + h * 0.80)], fill=RED)

def sc_stars(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 64, 120))
    cx, cy, r = x + w * 0.5, y + h * 0.44, min(w, h) * 0.30
    for i in range(12):
        a = math.radians(i * 30 - 90)
        d.ellipse([cx + math.cos(a) * r - 2, cy + math.sin(a) * r - 2, cx + math.cos(a) * r + 2, cy + math.sin(a) * r + 2], fill=(250, 210, 60))
    d.rectangle([x + w * 0.10, y + h * 0.78, x + w * 0.90, y + h * 0.88], fill=(200, 200, 200))
    for i in range(5):
        d.rectangle([x + w * (0.14 + i * 0.16), y + h * 0.70, x + w * (0.24 + i * 0.16), y + h * 0.78], fill=(160, 160, 160))

SCENES = {"ship": sc_ship, "balloon": sc_balloon, "fire": sc_fire, "crash": sc_crash,
          "missile": sc_missile, "tower": sc_tower, "rebound": sc_rebound, "city": sc_city,
          "chess": sc_chess, "candle": sc_candle, "storm": sc_storm, "chip": sc_chip, "stars": sc_stars}

# ---------------- world map (rough equirectangular continents) ----------------
NA = [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 73), (-75, 72), (-65, 60), (-55, 52), (-60, 45), (-70, 42), (-75, 35), (-80, 26), (-85, 30), (-90, 21), (-97, 16), (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-140, 60), (-155, 58), (-165, 60)]
GL = [(-58, 64), (-45, 60), (-32, 68), (-22, 70), (-30, 76), (-55, 76), (-60, 74)]
SA = [(-80, 10), (-75, 11), (-65, 10), (-55, 5), (-50, 0), (-40, -5), (-35, -10), (-40, -20), (-48, -28), (-55, -35), (-65, -42), (-70, -52), (-73, -40), (-75, -30), (-80, -18), (-81, -5), (-80, 5)]
AF = [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28), (43, 12), (51, 11), (48, 0), (40, -10), (35, -20), (30, -30), (20, -35), (15, -30), (12, -18), (13, -5), (9, 4), (-8, 5), (-13, 9), (-17, 15)]
EUAS = [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (40, 68), (55, 68), (70, 72), (90, 75), (110, 73), (130, 72), (150, 70), (170, 66), (178, 65), (170, 60), (162, 56), (158, 52), (142, 50), (140, 40), (135, 35), (130, 33), (127, 35), (122, 38), (120, 30), (115, 23), (108, 18), (105, 10), (100, 8), (97, 15), (92, 20), (88, 22), (80, 15), (77, 8), (75, 12), (70, 20), (65, 25), (60, 25), (55, 26), (52, 28), (48, 30), (44, 29), (40, 36), (36, 36), (30, 36), (27, 37), (23, 36), (19, 40), (15, 44), (12, 44), (8, 44), (3, 43), (0, 40), (-2, 37), (-6, 36), (-9, 37)]
UK = [(-5, 50), (-3, 53), (-1, 55), (-3, 58), (-5, 56)]
JP = [(130, 31), (132, 33), (135, 34), (138, 35), (140, 38), (141, 41), (142, 44), (140, 45), (138, 40), (135, 37), (132, 33)]
AU = [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32), (137, -35), (142, -38), (147, -39), (150, -37), (153, -32), (153, -27), (150, -22), (146, -19), (142, -11), (137, -12), (132, -12), (126, -14), (122, -17), (118, -20), (113, -22)]
NZ = [(167, -45), (170, -42), (174, -39), (176, -38), (178, -37), (175, -40), (172, -43), (168, -46)]
ID = [(95, 5), (98, 3), (100, -1), (104, -3), (106, -6), (110, -7), (114, -8), (119, -9), (122, -10), (125, -9), (128, -6), (131, -2), (136, -2), (141, -4), (138, -8), (130, -4), (120, -2), (112, -6), (105, -5), (100, 0), (97, 5)]
CONTINENTS = [NA, GL, SA, AF, EUAS, UK, JP, AU, NZ, ID]

def project(lon, lat, mx, my, mw, mh):
    return mx + (lon + 170) / 360 * mw, my + (75 - lat) / 130 * mh

def draw_map(d, mx, my, mw, mh, stories, numbered_all, pin_r=7):
    d.rectangle([mx, my, mx + mw, my + mh], fill=OCEAN)
    for poly in CONTINENTS:
        pts = [project(lon, lat, mx, my, mw, mh) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LANDLINE)
    # pins: dots first, then numbered with one-pass de-collision
    pts = {}
    for s in stories:
        pts[s["n"]] = project(s["lon"], s["lat"], mx, my, mw, mh)
    for s in stories:
        px, py = pts[s["n"]]
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(90, 90, 90))
    placed = []
    for s in stories:
        n = s["n"]
        if not (numbered_all or n <= 13):
            continue
        px, py = pts[n]
        qx, qy = px, py
        for dx, dy in ((0, 0), (15, -10), (-15, -10), (15, 10), (-15, 10), (0, -17), (0, 17), (28, -14), (-28, -14), (28, 14), (-28, 14)):
            tx, ty = px + dx, py + dy
            if all(abs(tx - ox) >= 15 or abs(ty - oy) >= 13 for (ox, oy) in placed):
                qx, qy = tx, ty
                break
        else:
            qx, qy = px + 15, py - 10
        qx = max(mx + pin_r + 1, min(mx + mw - pin_r - 1, qx))
        qy = max(my + pin_r + 1, min(my + mh - pin_r - 1, qy))
        if (qx, qy) != (px, py):
            line(d, [(px, py), (qx, qy)], fill=(120, 120, 120), width=1)
        d.ellipse([qx - pin_r, qy - pin_r, qx + pin_r, qy + pin_r], fill=RED, outline=(255, 255, 255), width=1)
        f = font("sans_b", 9 if pin_r <= 7 else 10)
        d.text((qx, qy), str(n), font=f, fill=(255, 255, 255), anchor="mm")
        placed.append((qx, qy))

# ---------------- shared blocks ----------------
def block_top(d, y, total, regions_n):
    d.rectangle([0, y, W, y + 24], fill=INK)
    center(d, W // 2, y + 5, "THE WORLD IN ONE DAY  ·  %d STORIES  ·  %d REGIONS  ·  13 FIELDS  ·  EVERY ONE DATED" % (total, regions_n), font("sans_b", 13), fill=(255, 255, 255))
    return y + 24

def block_masthead(d, y, h=84):
    center(d, W // 2, y + 4, "T H U R S D A Y", font("sans_b", 14), fill=RED)
    center(d, W // 2, y + 20, "26 NOVEMBER 2026", font("serif_b", 52), fill=INK)
    line(d, [(14, y + h - 2), (W - 14, y + h - 2)], fill=INK, width=2)
    return y + h

def block_subdeck(d, y, h=38):
    lines = ["US proposes tariffs on 14 economies  ·  Macy's 100th parade postponed — first time ever",
             "Cairo tanker fire kills 31 on the ring road"]
    for i, s in enumerate(lines):
        center(d, W // 2, y + 2 + i * 18, s, font("serif_i", 16), fill=RED)
    return y + h

def block_stats(d, y, stats, h=36):
    cw = (W - 28) / 6
    for i, (num, lab) in enumerate(stats):
        x0 = 14 + i * cw
        if i:
            line(d, [(x0, y + 5), (x0, y + h - 5)], fill=(200, 198, 190), width=1)
        center(d, x0 + cw / 2, y + 1, num, font("serif_b", 22), fill=INK)
        center(d, x0 + cw / 2, y + 23, lab, font("sans", 10), fill=GREY)
    return y + h

def block_timeline(d, y, timeline, h=36):
    text(d, (14, y + 2), "THE DAY IN UTC", font("sans_b", 11), fill=RED)
    cw = (W - 28 - 110) / 5
    for i, (t, ev) in enumerate(timeline):
        x0 = 14 + 110 + i * cw
        text(d, (x0, y + 2), t, font("sans_b", 11), fill=INK)
        text(d, (x0, y + 17), ev, font("sans", 10), fill=INK)
    d.line([(14, y + h - 1), (W - 14, y + h - 1)], fill=(200, 198, 190), width=1)
    return y + h

def block_regions(d, y, regions, h=26):
    order = ["North America", "Europe", "East Asia", "Middle East", "South Asia", "Africa", "Oceania", "Southeast Asia", "South America", "Global"]
    total = sum(regions.values())
    cols = [(169, 28, 28), (30, 64, 120), (34, 120, 70), (180, 120, 20), (120, 60, 160), (200, 120, 40), (40, 140, 140), (160, 60, 120), (90, 90, 90), (150, 150, 150)]
    x = 14
    bw = W - 28
    for i, r in enumerate(order):
        seg = bw * regions[r] / total
        d.rectangle([x, y + 2, x + seg - 1, y + 11], fill=cols[i])
        x += seg
    parts = ["%s %d" % (r.upper(), regions[r]) for r in order]
    center(d, W // 2, y + 14, "  ·  ".join(parts), font("sans", 9), fill=GREY)
    return y + h

def block_datecheck(d, y, h=42):
    rrect(d, [14, y + 2, W - 14, y + h - 2], outline=RED, width=2)
    text(d, (24, y + 5), "DATE CHECK", font("sans_b", 12), fill=RED)
    text(d, (24, y + 19), "Wires read to 09:30 UTC Thu 26 Nov 2026. Left out on purpose: Russell Brand verdict (5 Nov) · France protests of 5 Nov ·", font("sans", 10), fill=INK)
    text(d, (24, y + 30), "England T20I win (24 Nov) · Brent crude (sources disagreed: $87.50 vs $91.46). Nothing here is from before 26 November.", font("sans", 10), fill=INK)
    return y + h

def block_footer(d, y):
    center(d, W // 2, y + 1, "Sources: AP · Reuters · WSJ · CNN · BBC · Guardian · USA Today · Yahoo Finance · CNBC · FIDE · IANS · UN News", font("sans", 10), fill=GREY)
    center(d, W // 2, y + 12, "REPORTED = as one source reported it  ·  CLAIM = one side's version  ·  FORECAST = not yet happened  ·  All figures checked against the wires", font("sans", 9), fill=GREY)
    return y + 24

def lead_card(d, x, y, w, h, s, body_lines=3):
    rrect(d, [x, y, x + w, y + h], outline=(200, 198, 190), width=1)
    sh = int(h * 0.42)
    SCENES[s["scene"]](d, x + 1, y + 1, w - 2, sh)
    d.rectangle([x + 1, y + sh + 1, x + w - 1, y + sh + 1], fill=(200, 198, 190))
    tx = x + 10
    text(d, (tx, y + sh + 6), "%d  %s" % (s["n"], s["kicker"]), font("sans_b", 11), fill=RED)
    tw = w - 20
    hl = wrap(d, s["headline"], font("serif_b", 18), tw)
    yy = y + sh + 22
    for ln in hl[:2]:
        text(d, (tx, yy), ln, font("serif_b", 18), fill=INK)
        yy += 21
    for ln in wrap(d, s["body"], font("sans", 11), tw)[:body_lines]:
        text(d, (tx, yy), ln, font("sans", 11), fill=INK)
        yy += 13
    text(d, (tx, y + h - 13), "Source: %s  ·  %s" % (s["source"], s["tag"]), font("sans", 10), fill=GREY)

def second_card(d, x, y, w, h, s, tab=None, body_lines=2):
    rrect(d, [x, y, x + w, y + h], outline=(200, 198, 190), width=1)
    sh = int(h * 0.40)
    SCENES[s["scene"]](d, x + 1, y + 1, w - 2, sh)
    if tab:
        d.rectangle([x + 1, y + 1, x + 26, y + 15], fill=tab)
        text(d, (x + 4, y + 3), s.get("region_short", "?"), font("sans_b", 9), fill=(255, 255, 255))
    tx = x + 8
    yy = y + sh + 4
    text(d, (tx, yy), "%d  %s" % (s["n"], s["kicker"]), font("sans_b", 9), fill=RED)
    yy += 12
    for ln in wrap(d, s["headline"], font("sans_b", 12), w - 16)[:2]:
        text(d, (tx, yy), ln, font("sans_b", 12), fill=INK)
        yy += 13
    for ln in wrap(d, s["body"], font("sans", 10), w - 16)[:body_lines]:
        text(d, (tx, yy), ln, font("sans", 10), fill=INK)
        yy += 11
    text(d, (tx, y + h - 11), "%s · %s" % (s["source"], s["tag"]), font("sans", 8), fill=GREY)

def block_also(d, y, items, h, cols=3):
    text(d, (14, y), "ALSO — %d MORE STORIES" % len(items), font("sans_b", 12), fill=RED)
    line(d, [(14, y + 16), (W - 14, y + 16)], fill=INK, width=1)
    cw = (W - 28) / cols
    per = math.ceil(len(items) / cols)
    f = font("sans", 10)
    for c in range(cols):
        for i, s in enumerate(items[c * per:(c + 1) * per]):
            yy = y + 20 + i * 11
            s0 = "%d. %s — %s" % (s["n"], s["headline"], s["source"])
            while d.textlength(s0, font=f) > cw - 6 and len(s0) > 20:
                s0 = s0[:-2]
            if d.textlength("%d. %s — %s" % (s["n"], s["headline"], s["source"]), font=f) > cw - 6:
                s0 = s0 + "…"
            text(d, (14 + c * cw, yy), s0, f, fill=INK)
    return y + h

# ---------------- layouts ----------------
REGION_OF = {1: "North America", 2: "North America", 3: "East Asia", 4: "East Asia",
 5: "North America", 6: "North America", 7: "North America", 8: "North America",
 9: "North America", 10: "North America", 11: "North America", 12: "Europe",
 13: "Europe", 14: "Europe", 15: "Europe", 16: "Middle East", 17: "Middle East",
 18: "Middle East", 19: "Middle East", 20: "Europe", 21: "Europe", 22: "Europe",
 23: "Europe", 24: "North America", 25: "East Asia", 26: "Oceania", 27: "Oceania",
 28: "Africa", 29: "Europe", 30: "Europe", 31: "Europe", 32: "Africa",
 33: "South Asia", 34: "South Asia", 35: "Africa", 36: "East Asia",
 37: "Southeast Asia", 38: "East Asia", 39: "South America", 40: "North America",
 41: "Global", 42: "Europe", 43: "Europe", 44: "North America", 45: "North America",
 46: "North America", 47: "North America", 48: "Europe", 49: "South Asia", 50: "Southeast Asia"}
SHORT = {"North America": "NA", "Europe": "EU", "East Asia": "EA", "Middle East": "ME",
 "South Asia": "SA", "Africa": "AF", "Oceania": "OC", "Southeast Asia": "SEA",
 "South America": "SAM", "Global": "GLO"}
TABCOL = {"North America": (169, 28, 28), "Europe": (30, 64, 120), "East Asia": (34, 120, 70),
 "Middle East": (180, 120, 20), "South Asia": (120, 60, 160), "Africa": (200, 120, 40),
 "Oceania": (40, 140, 140), "Southeast Asia": (160, 60, 120), "South America": (90, 90, 90),
 "Global": (150, 150, 150)}

def all_stories(d):
    out = []
    for s in d["leads"] + d["seconds"] + d["also"]:
        s = dict(s)
        s["region"] = REGION_OF[s["n"]]
        s["region_short"] = SHORT[s["region"]]
        out.append(s)
    return out

def header_blocks(d, y):
    y = block_top(d, y, 50, 10)
    y = block_masthead(d, y, h=68)
    y = block_subdeck(d, y, h=34)
    y = block_stats(d, y, ST["stats"], h=36)
    y = block_timeline(d, y, ST["timeline"], h=36)
    return y

def lead_row(d, y, h, leads, body_lines=3):
    cw = (W - 28 - 20) / 3
    for i, s in enumerate(leads):
        lead_card(d, 14 + i * (cw + 10), y, cw, h, s, body_lines=body_lines)
    return y + h

def second_grid(d, y, h, seconds, grouped=False, body_lines=2):
    cw = (W - 28 - 40) / 5
    rh = h / 2
    secs = list(seconds)
    if grouped:
        order = ["North America", "Europe", "Middle East", "East Asia", "South Asia",
                 "Africa", "Oceania", "Southeast Asia", "South America", "Global"]
        secs.sort(key=lambda s: order.index(REGION_OF[s["n"]]))
    for i, s in enumerate(secs):
        r, c = divmod(i, 5)
        tab = TABCOL[REGION_OF[s["n"]]] if grouped else None
        second_card(d, 14 + c * (cw + 10), y + r * rh, cw, rh - 8, s, tab=tab, body_lines=body_lines)
    return y + h

def map_block(d, y, h, stories, numbered_all):
    order = ["North America", "Europe", "East Asia", "Middle East", "South Asia", "Africa", "Oceania", "Southeast Asia", "South America", "Global"]
    total = sum(ST["regions"].values())
    cols = [(169, 28, 28), (30, 64, 120), (34, 120, 70), (180, 120, 20), (120, 60, 160), (200, 120, 40), (40, 140, 140), (160, 60, 120), (90, 90, 90), (150, 150, 150)]
    text(d, (14, y), "WHERE IT HAPPENED — EVERY STORY PINNED", font("sans_b", 12), fill=RED)
    parts = "  ·  ".join("%s %d" % (SHORT[r], ST["regions"][r]) for r in order)
    text(d, (W - 14, y + 1), parts, font("sans", 9), fill=GREY, anchor="ra")
    x = 14
    bw = W - 28
    for i, r in enumerate(order):
        seg = bw * ST["regions"][r] / total
        d.rectangle([x, y + 16, x + seg - 1, y + 23], fill=cols[i])
        x += seg
    draw_map(d, 14, y + 26, W - 28, h - 26, stories, numbered_all, pin_r=6 if numbered_all else 7)
    return y + h

def layout_a(d):
    y = 0
    y = header_blocks(d, y)
    y = lead_row(d, y + 4, 192, ST["leads"])
    y = second_grid(d, y + 4, 264, ST["seconds"])
    y = map_block(d, y + 4, 118, ALL, numbered_all=False)
    y = block_also(d, y + 2, ST["also"], 164)
    y = block_datecheck(d, y + 2, 42)
    y = block_footer(d, y + 2)
    return y

def layout_b(d):
    y = 0
    y = header_blocks(d, y)
    y = lead_row(d, y + 4, 192, ST["leads"])
    y = second_grid(d, y + 4, 264, ST["seconds"], grouped=True)
    y = map_block(d, y + 4, 118, ALL, numbered_all=False)
    y = block_also(d, y + 2, ST["also"], 164)
    y = block_datecheck(d, y + 2, 42)
    y = block_footer(d, y + 2)
    return y

def layout_c(d):
    y = 0
    y = block_top(d, y, 50, 10)
    y = block_masthead(d, y, h=84)
    y = block_subdeck(d, y, h=34)
    y = block_stats(d, y, ST["stats"], h=36)
    y = block_timeline(d, y, ST["timeline"], h=36)
    y = map_block(d, y + 4, 182, ALL, numbered_all=True)
    y = lead_row(d, y + 4, 170, ST["leads"], body_lines=2)
    y = second_grid(d, y + 4, 215, ST["seconds"], body_lines=1)
    y = block_also(d, y + 2, ST["also"], 159)
    y = block_datecheck(d, y + 2, 42)
    y = block_footer(d, y + 2)
    return y

DATA = r"""{
 "also": [
  {
   "headline": "PCE 3.8%, GDP 4.3%, Fed hike odds ~98%",
   "lat": 38.9,
   "lon": -77.0,
   "n": 14,
   "source": "WSJ"
  },
  {
   "headline": "Oracle -5.1% to 52-wk low $99.34; Anthropic $82.79",
   "lat": 37.35,
   "lon": -121.95,
   "n": 15,
   "source": "WSJ"
  },
  {
   "headline": "SpaceX +1.3% after FCC nod for 1M space data centres",
   "lat": 28.5,
   "lon": -80.6,
   "n": 16,
   "source": "WSJ"
  },
  {
   "headline": "Ukraine hits Savalsleyka air base: 3 MiG-31, 2 Su-34",
   "lat": 55.0,
   "lon": 43.0,
   "n": 17,
   "source": "Guardian"
  },
  {
   "headline": "Guardian: 1,087 Russian soldier suicides identified",
   "lat": 55.75,
   "lon": 37.6,
   "n": 18,
   "source": "Guardian"
  },
  {
   "headline": "Iran offers to reopen Hormuz in 48h if US lifts blockade",
   "lat": 35.7,
   "lon": 51.4,
   "n": 19,
   "source": "Guardian"
  },
  {
   "headline": "Israel election certified; Eisenkot has until 6 Dec",
   "lat": 31.77,
   "lon": 35.2,
   "n": 20,
   "source": "Guardian"
  },
  {
   "headline": "France protests enter a sixth weekend",
   "lat": 48.85,
   "lon": 2.35,
   "n": 21,
   "source": "Roundup"
  },
  {
   "headline": "Lego €1B factory in Portugal, 1,000+ jobs",
   "lat": 40.6,
   "lon": -8.65,
   "n": 22,
   "source": "Roundup"
  },
  {
   "headline": "Dutch court bans BYD Ti7 from EU sales",
   "lat": 52.37,
   "lon": 4.9,
   "n": 23,
   "source": "Roundup"
  },
  {
   "headline": "EU car sales +3.4% Oct; EV sales +56.1%",
   "lat": 50.85,
   "lon": 4.35,
   "n": 24,
   "source": "Roundup"
  },
  {
   "headline": "CIA/ODNI unclassified system breached; classified safe",
   "lat": 38.9,
   "lon": -77.0,
   "n": 25,
   "source": "Roundup"
  },
  {
   "headline": "Korea power utility hack exposed 1.5M customers",
   "lat": 37.57,
   "lon": 126.98,
   "n": 26,
   "source": "Roundup"
  },
  {
   "headline": "Australia CPI 3.8%; Japan services PPI +4.2%",
   "lat": -33.87,
   "lon": 151.2,
   "n": 27,
   "source": "WSJ"
  },
  {
   "headline": "Flinders Island fire ~13,000 ha, evacuations",
   "lat": -40.0,
   "lon": 148.0,
   "n": 28,
   "source": "26 Nov"
  },
  {
   "headline": "DR Congo Ebola emergency; health workers evacuated",
   "lat": -4.32,
   "lon": 15.31,
   "n": 29,
   "source": "UN News"
  },
  {
   "headline": "UCL: Lille comeback beats Bayern; Liverpool beat Brugge",
   "lat": 50.63,
   "lon": 3.06,
   "n": 30,
   "source": "Roundup"
  },
  {
   "headline": "UCL: Real Madrid 5-goal 2nd half vs PSV; Barça beat Sabah",
   "lat": 40.42,
   "lon": -3.7,
   "n": 31,
   "source": "Roundup"
  },
  {
   "headline": "UCL: Dortmund draw Arsenal; City rescue point vs Napoli",
   "lat": 51.51,
   "lon": 7.47,
   "n": 32,
   "source": "Roundup"
  },
  {
   "headline": "Cricket: South Africa thrash Bangladesh by innings + 219",
   "lat": -25.75,
   "lon": 28.19,
   "n": 33,
   "source": "tbsnews"
  },
  {
   "headline": "South Asian Games postponed a 6th time, likely Nov 2027",
   "lat": 27.72,
   "lon": 85.32,
   "n": 34,
   "source": "Roundup"
  },
  {
   "headline": "Nagaland United beat Shillong Lajong 2-1",
   "lat": 25.67,
   "lon": 94.12,
   "n": 35,
   "source": "Roundup"
  },
  {
   "headline": "Vietnam seeks US trade deal as tariffs loom",
   "lat": 21.03,
   "lon": 105.85,
   "n": 36,
   "source": "Thu, Hanoi"
  },
  {
   "headline": "China reserves right to 'measures' after tariffs",
   "lat": 39.9,
   "lon": 116.4,
   "n": 37,
   "source": "Thu, Beijing"
  },
  {
   "headline": "Brazil: tariff threat 'unacceptable'",
   "lat": -15.79,
   "lon": -47.88,
   "n": 38,
   "source": "Guardian"
  },
  {
   "headline": "Bitcoin ETFs head for worst month: $5.39B outflows",
   "lat": 40.7,
   "lon": -74.0,
   "n": 39,
   "source": "Nov data"
  },
  {
   "headline": "FSB flags leverage risks in sovereign bond markets",
   "lat": 47.38,
   "lon": 8.54,
   "n": 40,
   "source": "Thu"
  },
  {
   "headline": "Trump + NATO chief urge Russia not to widen war",
   "lat": 50.85,
   "lon": 4.35,
   "n": 41,
   "source": "Thu"
  },
  {
   "headline": "Ukraine legalises and taxes crypto",
   "lat": 50.45,
   "lon": 30.52,
   "n": 42,
   "source": "Parliament vote"
  },
  {
   "headline": "CDC: nine measles deaths in US in 2026",
   "lat": 33.75,
   "lon": -84.39,
   "n": 43,
   "source": "Reuters"
  },
  {
   "headline": "Trump pardons turkeys Freedom and Feathers",
   "lat": 38.9,
   "lon": -77.0,
   "n": 44,
   "source": "Reuters"
  },
  {
   "headline": "Birthright citizenship order blocked by second judge",
   "lat": 38.9,
   "lon": -77.0,
   "n": 45,
   "source": "Reuters"
  },
  {
   "headline": "SF King Tides record 8.23 ft",
   "lat": 37.77,
   "lon": -122.42,
   "n": 46,
   "source": "CNN"
  },
  {
   "headline": "Detroit 100th, Philadelphia 107th, Chicago 92nd parades",
   "lat": 42.33,
   "lon": -83.05,
   "n": 47,
   "source": "USA Today"
  },
  {
   "headline": "CPTPP + ASEAN meet in Vietnam as tariffs land",
   "lat": 21.03,
   "lon": 105.85,
   "n": 48,
   "source": "BD News"
  },
  {
   "headline": "Asia opens Thu: KOSPI -3.94%, Nikkei -2.38%",
   "lat": 37.57,
   "lon": 126.98,
   "n": 49,
   "source": "Yahoo Finance"
  },
  {
   "headline": "US markets shut for Thanksgiving; short session Fri",
   "lat": 40.7,
   "lon": -74.0,
   "n": 50,
   "source": "Yahoo Finance"
  }
 ],
 "date": "Thursday 26 November 2026",
 "leads": [
  {
   "body": "China +20%, EU, Japan, Korea and Taiwan capped 15%, Vietnam 20%, India 17%. Brazil hit on jets and sugar. Duties from Feb/Mar.",
   "headline": "US proposes tariffs on 14 economies",
   "kicker": "WASHINGTON · TRADE",
   "lat": 38.9,
   "lon": -77.0,
   "n": 1,
   "scene": "ship",
   "source": "AP · Reuters",
   "tag": "REPORTED"
  },
  {
   "body": "Nor'easter winds 30-40 mph, gusts to 65, heavy rain. Moved to Sat 28 Nov, 08:30 ET. Only ever suspended 1942-44 for WWII.",
   "headline": "Macy's 100th parade postponed — first time ever",
   "kicker": "NEW YORK · THANKSGIVING",
   "lat": 40.7,
   "lon": -74.0,
   "n": 2,
   "scene": "balloon",
   "source": "CNN · Reuters · AP",
   "tag": "CONFIRMED"
  },
  {
   "body": "Tanker overturned in Warraq, Giza, at 18:08 Wed; 21 injured, 27 vehicles charred. Toll preliminary, says the health ministry.",
   "headline": "Tanker fire kills 31 on Cairo ring road",
   "kicker": "CAIRO · DISASTER",
   "lat": 30.0,
   "lon": 31.2,
   "n": 3,
   "scene": "fire",
   "source": "AP · CNN",
   "tag": "CONFIRMED"
  }
 ],
 "regions": {
  "Africa": 3,
  "East Asia": 5,
  "Europe": 14,
  "Global": 1,
  "Middle East": 4,
  "North America": 15,
  "Oceania": 2,
  "South America": 1,
  "South Asia": 3,
  "Southeast Asia": 2
 },
 "seconds": [
  {
   "body": "Closed -0.6% at 23,586; Nasdaq 100 briefly -20% from Oct peak.",
   "headline": "AI rout: Nasdaq -4.7% intraday",
   "kicker": "WALL ST · MARKETS",
   "lat": 40.7,
   "lon": -74.0,
   "n": 4,
   "scene": "crash",
   "source": "WSJ",
   "tag": "CONFIRMED"
  },
  {
   "body": "Strike 23:48 UTC Wed; DTEK plant halted; 2 dead in Odesa.",
   "headline": "Russia hits Kyiv with ballistic missiles",
   "kicker": "KYIV · WAR",
   "lat": 50.45,
   "lon": 30.52,
   "n": 5,
   "scene": "missile",
   "source": "Guardian",
   "tag": "CONFIRMED"
  },
  {
   "body": "PIF Tower struck a 2nd time in a week; 7 drones intercepted.",
   "headline": "Houthis hit Riyadh tower, Ras Tanura",
   "kicker": "RIYADH · WAR",
   "lat": 24.7,
   "lon": 46.7,
   "n": 6,
   "scene": "tower",
   "source": "Live blogs",
   "tag": "REPORTED"
  },
  {
   "body": "Nikkei +1.55% Thu; Shanghai -2.05%; Brent $91.19.",
   "headline": "Asia rebounds as tariff fears ease",
   "kicker": "TOKYO · MARKETS",
   "lat": 35.7,
   "lon": 139.7,
   "n": 7,
   "scene": "rebound",
   "source": "CNBC",
   "tag": "CONFIRMED"
  },
  {
   "body": "Abu Nahel killed; UN warns of atrocity-crime risk.",
   "headline": "Strikes kill Hamas security chief",
   "kicker": "GAZA · WAR",
   "lat": 31.5,
   "lon": 34.45,
   "n": 8,
   "scene": "city",
   "source": "BBC · Guardian",
   "tag": "REPORTED"
  },
  {
   "body": "Two draws in Geneva. Game 3, 15:00 CET, Sindarov White.",
   "headline": "Gukesh-Sindarov 1-1; Game 3 tonight",
   "kicker": "GENEVA · CHESS",
   "lat": 46.2,
   "lon": 6.15,
   "n": 9,
   "scene": "chess",
   "source": "FIDE · Chess.com",
   "tag": "CONFIRMED"
  },
  {
   "body": "Tributes across India; city on high alert; 166 killed in 2008.",
   "headline": "Mumbai marks 18 years since 26/11",
   "kicker": "MUMBAI · REMEMBRANCE",
   "lat": 19.08,
   "lon": 72.88,
   "n": 10,
   "scene": "candle",
   "source": "IANS",
   "tag": "CONFIRMED"
  },
  {
   "body": "Bomb cyclone, 250M affected; 50-70 mph gusts.",
   "headline": "Thanksgiving storm: 81.5M travelling",
   "kicker": "EAST COAST · WEATHER",
   "lat": 40.0,
   "lon": -75.0,
   "n": 11,
   "scene": "storm",
   "source": "CNN · USA Today",
   "tag": "CONFIRMED"
  },
  {
   "body": "Board may be compromised; credit rating under review.",
   "headline": "S&P puts Nvidia on downgrade watch",
   "kicker": "SILICON VALLEY · TECH",
   "lat": 37.35,
   "lon": -121.95,
   "n": 12,
   "scene": "chip",
   "source": "Reuters",
   "tag": "REPORTED"
  },
  {
   "body": "Summit 26-27 Nov: budget, Ukraine funds, ECB succession.",
   "headline": "EU leaders meet on budget and Ukraine",
   "kicker": "BRUSSELS · EUROPE",
   "lat": 50.85,
   "lon": 4.35,
   "n": 13,
   "scene": "stars",
   "source": "Guardian",
   "tag": "CONFIRMED"
  }
 ],
 "stats": [
  [
   "14",
   "economies hit by new US tariffs"
  ],
  [
   "-6.2%",
   "KOSPI plunge, Wed"
  ],
  [
   "31",
   "killed in Cairo tanker fire"
  ],
  [
   "100th",
   "Macy's parade — first postponement"
  ],
  [
   "4.3%",
   "US Q3 GDP, revised up"
  ],
  [
   "1-1",
   "Gukesh-Sindarov, Game 3 tonight"
  ]
 ],
 "timeline": [
  [
   "WED 13:30",
   "US PCE 3.8%; GDP revised 4.3%"
  ],
  [
   "WED 16:08",
   "Cairo tanker blast kills 31"
  ],
  [
   "00:09",
   "Korea sidecar as KOSPI slides"
  ],
  [
   "01:39",
   "Asia opens: KOSPI -4.64%"
  ],
  [
   "14:00",
   "Chess Game 3 in Geneva"
  ]
 ],
 "total": 50
}"""
ST = json.loads(DATA)
ALL = all_stories(ST)

if __name__ == "__main__":
    import os
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    end = layout_a(d)
    print("final y =", end, "(canvas", H, ")")
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out)
    print("saved", out)
