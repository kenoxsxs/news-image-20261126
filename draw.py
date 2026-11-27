"""draw.py — illustrated-newspaper renderer for news-image-20261126.

Draws the 26 November 2026 world-news page in the style of the 21-25 Nov
winning entries: cream paper, serif masthead, red TODAY line, colour-coded
region chips, a UTC timeline strip, 13 illustrated feature cards (each with
a flat vector scene drawn in PIL primitives), a compact rest-of-day list,
a world map with numbered pins, a FIELDS count line, a DATE CHECK box and
a badge-legend footer. Pure Pillow, no network, fully deterministic.

All text is >= 11 px. Headlines are DejaVu Serif Bold; labels and banners
are DejaVu Sans Bold; body copy is DejaVu Sans.
"""

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 14
CW = W - 2 * MARGIN  # 996 content width

PAPER = (247, 242, 231)
INK = (26, 26, 26)
MUTED = (90, 84, 72)
RED = (163, 22, 33)
NAVY = (31, 56, 100)
CARD = (255, 253, 247)
CARD_LINE = (196, 188, 172)
LIGHT = (232, 226, 212)

REGION = {
    "EUROPE": (31, 78, 156), "MIDDLE EAST": (217, 115, 13),
    "AFRICA": (176, 42, 48), "EAST ASIA": (15, 118, 110),
    "N. AMERICA": (107, 33, 168), "S. ASIA": (21, 128, 61),
    "SE ASIA": (133, 77, 14), "LATAM": (190, 24, 93),
    "OCEANIA": (8, 145, 178), "WORLD": (71, 85, 105),
}

BADGE = {
    "CONFIRMED": (29, 78, 216), "OFFICIAL": (21, 128, 61),
    "REPORTED": (194, 65, 12), "CLAIM": (185, 28, 28),
}

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"


def _font(name, size):
    return ImageFont.truetype(FONT_DIR + name, size)


def fonts():
    return {
        "serif": _font("DejaVuSerif-Bold.ttf", 48),
        "serif22": _font("DejaVuSerif-Bold.ttf", 22),
        "serif17": _font("DejaVuSerif-Bold.ttf", 17),
        "sans": _font("DejaVuSans.ttf", 11),
        "sans13": _font("DejaVuSans.ttf", 13),
        "sans_b": _font("DejaVuSans-Bold.ttf", 11),
        "sans_b13": _font("DejaVuSans-Bold.ttf", 13),
        "sans_b16": _font("DejaVuSans-Bold.ttf", 16),
        "kicker": _font("DejaVuSans-Bold.ttf", 12),
    }


def wrap(draw, text, font, max_w, max_lines):
    """Word-wrap to <= max_lines lines; add an ellipsis only if truncated."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
            if len(lines) == max_lines:
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
    if len(lines) == max_lines:
        joined = " ".join(lines)
        if len(joined) < len(text):
            last = lines[-1]
            while last and draw.textlength(last + "\u2026", font=font) > max_w:
                last = last.rsplit(" ", 1)[0] if " " in last else ""
            lines[-1] = last + "\u2026"
    return lines


def text(draw, xy, s, font, fill=INK):
    draw.text(xy, s, font=font, fill=fill)


def centre(draw, cx, y, s, font, fill=INK):
    draw.text((cx - draw.textlength(s, font=font) / 2, y), s, font=font, fill=fill)


def badge(draw, x, y, label, font):
    """Confidence badge; returns width used."""
    w = int(draw.textlength(label, font=font)) + 12
    h = 14
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=BADGE[label])
    draw.text((x + 6, y + 2), label, font=font, fill=(255, 255, 255))
    return w


def chip(draw, x, y, label, count, font):
    """Region chip; returns width used."""
    s = "%s %d" % (label, count)
    w = int(draw.textlength(s, font=font)) + 12
    h = 18
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=REGION[label])
    draw.text((x + 6, y + 3), s, font=font, fill=(255, 255, 255))
    return w

# ---------------------------------------------------------------------------
# Illustrations: flat vector scenes, PIL primitives only. Each takes
# (draw, x, y, w, h) and fills that box. Keep 2-4 colours per scene.
# ---------------------------------------------------------------------------


def scene_kuwait(d, x, y, w, h):
    """Night radar station: dark sky, big pale dish, building, drone, blast."""
    d.rectangle([x, y, x + w, y + h], fill=(24, 32, 54))
    for sx, sy in ((x + 12, y + 8), (x + 120, y + 6), (x + 170, y + 12)):
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 255, 255))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(52, 44, 34))
    d.rectangle([x + 8, y + h - 26, x + 52, y + h - 12], fill=(90, 84, 76))
    for wx in range(x + 14, x + 48, 12):
        d.rectangle([wx, y + h - 22, wx + 6, y + h - 17],
                    fill=(252, 211, 77))
    d.polygon([(x + 62, y + h - 12), (x + 92, y + h - 12),
               (x + 86, y + 16), (x + 68, y + 16)], fill=(190, 194, 202))
    d.arc([x + 60, y + 4, x + 94, y + 34], 200, 340, fill=(255, 255, 255),
          width=3)
    d.line([x + 77, y + 19, x + 77, y + h - 12], fill=(220, 220, 220), width=2)
    # drone silhouette with dashed path
    dx, dy = x + w - 78, y + 10
    for i in range(5):
        d.line([dx - 34 + i * 8, dy + 14, dx - 30 + i * 8, dy + 14],
               fill=(160, 160, 170), width=1)
    d.polygon([(dx, dy + 6), (dx + 40, dy + 6), (dx + 46, dy + 9),
               (dx + 40, dy + 12), (dx, dy + 12)], fill=(15, 15, 15))
    d.line([dx + 10, dy + 2, dx + 30, dy + 2], fill=(15, 15, 15), width=2)
    # blast star
    bx, by = x + w - 24, y + h - 28
    d.polygon([(bx, by - 11), (bx + 4, by - 4), (bx + 11, by - 3),
               (bx + 5, by + 3), (bx + 7, by + 11), (bx, by + 6),
               (bx - 7, by + 11), (bx - 5, by + 3), (bx - 11, by - 3),
               (bx - 4, by - 4)], fill=(239, 68, 68))
    d.ellipse([bx - 14, by - 13, bx + 14, by + 13], outline=(251, 146, 60),
              width=2)


def scene_eu(d, x, y, w, h):
    """EU flag blue, ring of gold stars, bank columns."""
    d.rectangle([x, y, x + w, y + h], fill=(0, 51, 153))
    cx, cy = x + w // 2, y + h // 2 - 4
    import math
    for k in range(12):
        a = math.pi * 2 * k / 12 - math.pi / 2
        sx, sy = cx + int(34 * math.cos(a)), cy + int(20 * math.sin(a))
        d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(255, 204, 0))
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(0, 40, 120))
    for i in range(4):
        px = x + 16 + i * 26
        d.rectangle([px, y + h - 30, px + 8, y + h - 16], fill=(255, 255, 255))


def scene_gaza(d, x, y, w, h):
    """Dusk skyline, buildings, smoke columns."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 148, 84))
    d.ellipse([x + w - 34, y + 6, x + w - 10, y + 30], fill=(252, 211, 77))
    base = y + h
    for bx, bw, bh in ((x + 6, 26, 34), (x + 36, 20, 48), (x + 60, 30, 28),
                       (x + 94, 22, 42)):
        d.rectangle([bx, base - bh, bx + bw, base], fill=(74, 52, 44))
        for wy in range(base - bh + 6, base - 4, 10):
            d.rectangle([bx + 5, wy, bx + 10, wy + 5], fill=(252, 211, 77))
    for sx in (x + 46, x + 104):
        d.ellipse([sx, y + 8, sx + 16, y + 22], fill=(120, 113, 108))
        d.ellipse([sx + 3, y + 2, sx + 13, y + 12], fill=(140, 134, 128))


def scene_kim(d, x, y, w, h):
    """Dark sky, red star, white missile rising."""
    d.rectangle([x, y, x + w, y + h], fill=(30, 27, 75))
    for sx, sy in ((x + 10, y + 10), (x + 44, y + 6), (x + 96, y + 14)):
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 255, 255))
    cx = x + w // 2
    d.polygon([(cx, y + 8), (cx + 7, y + 22), (cx - 7, y + 22)], fill=(255, 255, 255))
    d.rectangle([cx - 9, y + 22, cx + 9, y + h - 18], fill=(226, 232, 240))
    d.rectangle([cx - 13, y + h - 24, cx - 9, y + h - 16], fill=(239, 68, 68))
    d.rectangle([cx + 9, y + h - 24, cx + 13, y + h - 16], fill=(239, 68, 68))
    d.polygon([(cx - 5, y + h - 16), (cx + 5, y + h - 16), (cx, y + h - 4)],
              fill=(251, 146, 60))
    d.ellipse([x + 8, y + h - 26, x + 24, y + h - 10], fill=(220, 38, 38))
    d.text((x + 12, y + h - 22), "*", font=_font("DejaVuSans-Bold.ttf", 12),
           fill=(255, 255, 255))


def scene_ecb(d, x, y, w, h):
    """Bank pediment and columns on deep blue, big euro sign."""
    d.rectangle([x, y, x + w, y + h], fill=(30, 64, 175))
    d.polygon([(x + 8, y + 22), (x + w - 8, y + 22), (x + w // 2, y + 6)],
              fill=(255, 255, 255))
    for i in range(4):
        px = x + 18 + i * 28
        d.rectangle([px, y + 24, px + 9, y + h - 10], fill=(255, 255, 255))
    d.rectangle([x + 8, y + h - 10, x + w - 8, y + h - 4], fill=(255, 255, 255))
    d.text((x + w - 40, y + h - 34), "\u20ac",
           font=_font("DejaVuSans-Bold.ttf", 26), fill=(252, 211, 77))


def scene_uk(d, x, y, w, h):
    """Pale sky, plane silhouette descending, dashed route."""
    d.rectangle([x, y, x + w, y + h], fill=(186, 218, 238))
    for cx0 in (x + 14, x + 70, x + 110):
        d.ellipse([cx0, y + 8, cx0 + 26, y + 18], fill=(255, 255, 255))
    px, py = x + w // 2 - 20, y + 18
    d.polygon([(px, py + 6), (px + 40, py + 6), (px + 46, py + 9),
               (px + 40, py + 12), (px, py + 12)], fill=(31, 56, 100))
    d.polygon([(px + 16, py + 6), (px + 24, py - 2), (px + 28, py + 6)],
              fill=(31, 56, 100))
    for i in range(6):
        d.line([x + 10 + i * 18, y + h - 8, x + 20 + i * 18, y + h - 8],
               fill=(31, 56, 100), width=2)
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(74, 124, 66))


def scene_ebola(d, x, y, w, h):
    """Teal field, spiked microbe, white hospital cross."""
    d.rectangle([x, y, x + w, y + h], fill=(13, 148, 136))
    cx, cy = x + w // 2 - 18, y + h // 2
    import math
    for k in range(8):
        a = math.pi * 2 * k / 8
        ex, ey = cx + int(20 * math.cos(a)), cy + int(20 * math.sin(a))
        d.line([cx, cy, ex, ey], fill=(153, 246, 228), width=3)
        d.ellipse([ex - 3, ey - 3, ex + 3, ey + 3], fill=(153, 246, 228))
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(19, 78, 74))
    hx, hy = x + w - 34, y + 8
    d.rectangle([hx, hy, hx + 26, hy + 26], fill=(255, 255, 255))
    d.rectangle([hx + 11, hy + 4, hx + 15, hy + 22], fill=(220, 38, 38))
    d.rectangle([hx + 4, hy + 11, hx + 22, hy + 15], fill=(220, 38, 38))


def scene_bok(d, x, y, w, h):
    """Light chart: rising bars and an arrow, won-green."""
    d.rectangle([x, y, x + w, y + h], fill=(236, 253, 245))
    bars = [(x + 14, 26), (x + 36, 20), (x + 58, 14), (x + 80, 8)]
    for bx, bh in bars:
        d.rectangle([bx, y + h - 12 - bh, bx + 16, y + h - 12], fill=(5, 150, 105))
    d.line([x + 10, y + h - 12, x + w - 8, y + h - 12], fill=(26, 26, 26), width=2)
    d.line([x + 14, y + h - 34, x + 36, y + h - 42, x + 58, y + h - 50,
            x + 84, y + h - 58], fill=(220, 38, 38), width=3)
    d.polygon([(x + 84, y + h - 58), (x + 78, y + h - 52), (x + 90, y + h - 50)],
              fill=(220, 38, 38))
    d.text((x + w - 30, y + 4), "%", font=_font("DejaVuSans-Bold.ttf", 16),
           fill=(5, 150, 105))


def scene_canada_ai(d, x, y, w, h):
    """Dark chip: square processor, pins, circuit traces."""
    d.rectangle([x, y, x + w, y + h], fill=(24, 24, 43))
    cx, cy = x + w // 2, y + h // 2
    for px, py in ((cx - 34, cy - 6), (cx + 26, cy - 6), (cx - 34, cy + 2),
                   (cx + 26, cy + 2)):
        d.line([px, py, px + 8 if px < cx else px - 8, py], fill=(139, 92, 246),
               width=2)
    d.rectangle([cx - 26, cy - 18, cx + 26, cy + 18], fill=(124, 58, 237))
    d.rectangle([cx - 14, cy - 10, cx + 14, cy + 10], fill=(237, 233, 254))
    d.text((cx - 5, cy - 9), "AI", font=_font("DejaVuSans-Bold.ttf", 11),
           fill=(76, 29, 149))
    for i in range(3):
        d.line([cx - 26, cy - 12 + i * 12, cx - 32, cy - 12 + i * 12],
               fill=(139, 92, 246), width=2)
        d.line([cx + 26, cy - 12 + i * 12, cx + 32, cy - 12 + i * 12],
               fill=(139, 92, 246), width=2)


def scene_court(d, x, y, w, h):
    """Courthouse: pediment, columns, gavel on warm stone."""
    d.rectangle([x, y, x + w, y + h], fill=(214, 196, 160))
    d.polygon([(x + 10, y + 18), (x + w - 10, y + 18), (x + w // 2, y + 4)],
              fill=(120, 96, 64))
    for i in range(4):
        px = x + 16 + i * 26
        d.rectangle([px, y + 20, px + 8, y + h - 12], fill=(250, 246, 236))
    d.rectangle([x + 8, y + h - 12, x + w - 8, y + h - 6], fill=(120, 96, 64))
    gx, gy = x + w - 30, y + h - 26
    d.rectangle([gx, gy, gx + 18, gy + 5], fill=(90, 60, 30))
    d.line([gx + 9, gy + 5, gx + 9, gy + 14], fill=(90, 60, 30), width=3)


def scene_iss(d, x, y, w, h):
    """Black space, stars, station with gold panels, thin Earth arc."""
    d.rectangle([x, y, x + w, y + h], fill=(10, 10, 26))
    for sx, sy in ((x + 8, y + 6), (x + 40, y + 10), (x + 90, y + 6),
                   (x + 118, y + 14), (x + 22, y + 18)):
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 255, 255))
    cx, cy = x + w // 2, y + 18
    d.rectangle([cx - 34, cy - 4, cx - 8, cy + 4], fill=(37, 99, 235))
    d.rectangle([cx + 8, cy - 4, cx + 34, cy + 4], fill=(37, 99, 235))
    d.rectangle([cx - 8, cy - 3, cx + 8, cy + 3], fill=(226, 232, 240))
    d.rectangle([cx - 2, cy + 3, cx + 2, cy + 10], fill=(226, 232, 240))
    # Earth horizon: thin blue strip + curved outline, kept inside the box.
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(37, 99, 235))
    d.arc([x - 40, y + h - 34, x + w + 40, y + h + 10], 200, 340,
          fill=(147, 197, 253), width=2)


def scene_nfl(d, x, y, w, h):
    """Green field, yard lines, goalposts, brown football."""
    d.rectangle([x, y, x + w, y + h], fill=(22, 101, 52))
    for i in range(1, 5):
        lx = x + i * (w // 5)
        d.line([lx, y, lx, y + h], fill=(255, 255, 255), width=1)
    d.line([x + 8, y + 10, x + 8, y + 26], fill=(250, 204, 21), width=3)
    d.line([x + 8, y + 10, x + 22, y + 10], fill=(250, 204, 21), width=3)
    d.line([x + w - 8, y + 10, x + w - 8, y + 26], fill=(250, 204, 21), width=3)
    d.line([x + w - 22, y + 10, x + w - 8, y + 10], fill=(250, 204, 21), width=3)
    cx, cy = x + w // 2, y + h // 2 + 8
    d.ellipse([cx - 20, cy - 9, cx + 20, cy + 9], fill=(146, 64, 14))
    d.line([cx - 12, cy, cx + 12, cy], fill=(255, 255, 255), width=2)
    for lx in (-8, -2, 4):
        d.line([cx + lx, cy - 3, cx + lx, cy + 3], fill=(255, 255, 255), width=1)


def scene_gas(d, x, y, w, h):
    """Orange sky, pipeline, valve wheel right, blue flame left."""
    d.rectangle([x, y, x + w, y + h], fill=(249, 115, 22))
    d.rectangle([x, y + h - 22, x + w, y + h - 12], fill=(124, 45, 18))
    d.rectangle([x + w // 2 - 24, y + 10, x + w // 2 - 16, y + h - 12],
                fill=(194, 65, 12))
    wx, wy = x + w - 26, y + 22
    d.ellipse([wx - 12, wy - 12, wx + 12, wy + 12], outline=(255, 255, 255),
              width=3)
    for a in range(0, 360, 60):
        import math
        ex, ey = wx + int(12 * math.cos(math.radians(a))), \
            wy + int(12 * math.sin(math.radians(a)))
        d.line([wx, wy, ex, ey], fill=(255, 255, 255), width=2)
    fx, fy = x + 20, y + h - 32
    d.polygon([(fx, fy - 12), (fx + 9, fy), (fx + 4, fy + 10), (fx - 4, fy + 10),
               (fx - 9, fy)], fill=(37, 99, 235))
    d.polygon([(fx, fy - 6), (fx + 4, fy), (fx, fy + 6), (fx - 4, fy)],
              fill=(147, 197, 253))


SCENES = {
    "kuwait": scene_kuwait, "eu": scene_eu, "gaza": scene_gaza,
    "kim": scene_kim, "ecb": scene_ecb, "uk": scene_uk, "ebola": scene_ebola,
    "bok": scene_bok, "canada_ai": scene_canada_ai, "court": scene_court,
    "iss": scene_iss, "nfl": scene_nfl, "gas": scene_gas,
}

# Continent polygons in a 400x112 map box, traced from rough lon/lat
# (x = (lon+180)*400/360, y = (90-lat)*112/180), simplified but with real
# proportions: recognisable N/S America, Europe + UK, Africa, Asia with
# Japan and Indonesia, Australia + New Zealand. Stylised, not surveyed.
CONTINENTS = [
    # North America
    [(13, 15), (44, 12), (94, 12), (106, 17), (133, 22), (141, 26),
     (122, 30), (117, 34), (110, 40), (100, 44), (92, 46), (83, 42),
     (72, 37), (61, 31), (61, 26), (44, 19), (17, 19)],
    # Greenland
    [(150, 19), (167, 14), (178, 12), (172, 9), (150, 9), (136, 16)],
    # South America
    [(114, 51), (133, 50), (142, 53), (161, 61), (156, 68), (147, 73),
     (136, 80), (128, 84), (122, 90), (119, 79), (122, 68), (111, 59),
     (111, 53)],
    # Europe
    [(189, 34), (190, 29), (198, 25), (200, 23), (209, 21), (211, 19),
     (220, 21), (223, 22), (231, 19), (233, 12), (244, 14), (236, 19),
     (231, 27), (226, 31), (221, 30), (213, 29), (203, 29), (198, 33)],
    # United Kingdom
    [(194, 25), (197, 22), (198, 21), (200, 22), (201, 24), (197, 25)],
    # Africa
    [(181, 47), (189, 37), (200, 34), (211, 33), (222, 36), (236, 37),
     (239, 39), (248, 49), (257, 49), (253, 56), (244, 62), (240, 68),
     (236, 73), (229, 77), (221, 78), (217, 73), (213, 67), (214, 62),
     (210, 53), (191, 53), (186, 50)],
    # Asia
    [(244, 14), (267, 12), (300, 9), (333, 11), (367, 12), (389, 14),
     (398, 16), (389, 19), (378, 22), (358, 25), (356, 31), (344, 34),
     (336, 37), (333, 42), (322, 44), (317, 50), (311, 51), (306, 46),
     (300, 42), (289, 44), (286, 51), (280, 44), (273, 40), (267, 40),
     (261, 40), (253, 37), (249, 32), (247, 28), (244, 22)],
    # Indonesia
    [(306, 53), (317, 56), (328, 59), (339, 61), (350, 59), (356, 57),
     (344, 56), (333, 55), (322, 53), (311, 53)],
    # Japan
    [(344, 37), (348, 35), (352, 34), (356, 32), (357, 30), (360, 29),
     (358, 31), (354, 34), (350, 35), (346, 37)],
    # Australia
    [(326, 70), (327, 75), (328, 78), (338, 77), (344, 76), (351, 78),
     (356, 80), (363, 80), (367, 79), (370, 73), (362, 68), (358, 63),
     (351, 64), (347, 64), (340, 65), (336, 67), (330, 68)],
    # New Zealand
    [(386, 84), (389, 82), (393, 81), (397, 80), (394, 79), (391, 82),
     (387, 84), (384, 85)],
]

# Pin positions (map px) keyed by research story number. Each pin sits on
# (or just beside) its story's real location; the crowded Europe cluster
# and the Korea / Toronto-Detroit pairs are nudged a few px so the 18 px
# pins stay readable. Colour comes from the story's region.
PINS = {
    2: (256, 34), 3: (202, 18), 9: (234, 42), 5: (332, 26), 4: (216, 28),
    7: (184, 14), 20: (217, 58), 6: (348, 38), 26: (112, 22), 21: (192, 32),
    36: (280, 20), 32: (102, 36), 33: (366, 78),
}


def draw_map(d, x, y, w, h, f, features):
    d.rectangle([x, y, x + w, y + h], fill=(220, 232, 240))
    for poly in CONTINENTS:
        pts = [(x + px * w / 400.0, y + py * h / 112.0) for px, py in poly]
        d.polygon(pts, fill=(216, 210, 196), outline=(150, 142, 126))
    for feat in features:
        px, py = PINS[feat["num"]]
        px = x + px * w / 400.0
        py = y + py * h / 112.0
        col = REGION[feat["region"]]
        d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=col,
                  outline=(255, 255, 255), width=1)
        num = str(feat["num"])
        nw = d.textlength(num, font=_font("DejaVuSans-Bold.ttf", 11))
        d.text((px - nw / 2, py - 6), num,
               font=_font("DejaVuSans-Bold.ttf", 11), fill=(255, 255, 255))


def _label_line(d, x, y, w, f, feat, num_r=8):
    """Number disc + PLACE · FIELD + confidence badge (right aligned)."""
    d.ellipse([x, y, x + 16, y + 16], fill=RED)
    num = str(feat["num"])
    nw = d.textlength(num, font=f["sans_b"])
    d.text((x + 8 - nw / 2, y + 2), num, font=f["sans_b"], fill=(255, 255, 255))
    bw = int(d.textlength(feat["badge"], font=f["sans_b"])) + 12
    badge(d, x + w - bw, y + 1, feat["badge"], f["sans_b"])
    lab = "%s · %s" % (feat["place"], feat["field"])
    max_lab = w - bw - 28
    while d.textlength(lab, font=f["sans_b"]) > max_lab and " · " in lab:
        lab = lab.split(" · ")[0]
    d.text((x + 21, y + 2), lab, font=f["sans_b"], fill=REGION[feat["region"]])


def _banner(d, x, y, label, font, fill):
    """Stat pill over the illustration's top-left corner."""
    w = int(d.textlength(label, font=font)) + 14
    d.rounded_rectangle([x, y, x + w, y + 17], radius=3, fill=fill)
    d.text((x + 7, y + 2), label, font=font, fill=(255, 255, 255))


def hero_card(d, x, y, w, h, f, feat):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=CARD_LINE, width=1)
    SCENES[feat["scene"]](d, x + 1, y + 1, w - 2, 54)
    _banner(d, x + 7, y + 7, feat["banner"], f["sans_b13"], feat["bcolor"])
    _label_line(d, x + 8, y + 60, w - 16, f, feat)
    hl = wrap(d, feat["headline"], f["serif22"], w - 16, 2)
    yy = y + 80
    for ln in hl:
        d.text((x + 8, yy), ln, font=f["serif22"], fill=INK)
        yy += 23
    body = wrap(d, feat["body"], f["sans"], w - 16, 3)
    yy = y + 128
    for ln in body:
        d.text((x + 8, yy), ln, font=f["sans"], fill=INK)
        yy += 12
    d.text((x + 8, y + h - 14), feat["src"], font=f["sans"], fill=MUTED)


def small_card(d, x, y, w, h, f, feat):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=CARD_LINE, width=1)
    SCENES[feat["scene"]](d, x + 1, y + 1, w - 2, 40)
    _banner(d, x + 6, y + 6, feat["banner"], f["sans_b"], feat["bcolor"])
    _label_line(d, x + 7, y + 45, w - 14, f, feat)
    hl = wrap(d, feat["headline"], f["serif17"], w - 14, 2)
    yy = y + 63
    for ln in hl:
        d.text((x + 7, yy), ln, font=f["serif17"], fill=INK)
        yy += 19
    body = wrap(d, feat["body"], f["sans"], w - 14, 2)
    yy = y + 101
    for ln in body:
        d.text((x + 7, yy), ln, font=f["sans"], fill=INK)
        yy += 12
    d.text((x + 7, y + h - 12), feat["src"], font=f["sans"], fill=MUTED)


def render_page(features, rest, chips, timeline, fields_line, date_check):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    f = fonts()
    y = 6
    text(d, (MARGIN, y), "THE WORLD IN ONE DAY", f["kicker"], RED)
    right = "38 STORIES · 10 REGIONS · 16 FIELDS · ALL FROM THU 26 NOV 2026"
    d.text((W - MARGIN - d.textlength(right, font=f["sans_b"]), y + 1),
           right, font=f["sans_b"], fill=MUTED)
    y = 22
    d.text((MARGIN, y), "Thursday 26 November 2026", font=f["serif"], fill=INK)
    y = 74
    today = ("TODAY: EU splits on €45B Ukraine loan · Two Italians killed in "
             "Kuwait drone attack · Kim orders wider nuclear deployment · "
             "Gaza strikes kill at least 9–10 · Bank of Korea lifts rate to 3.25%")
    for ln in wrap(d, today, f["sans_b13"], CW, 2):
        d.text((MARGIN, y), ln, font=f["sans_b13"], fill=RED)
        y += 16
    y += 2
    total = sum(int(d.textlength("%s %d" % c, font=f["sans_b"])) + 12
                for c in chips) + 5 * (len(chips) - 1)
    cx = MARGIN + (CW - total) // 2
    for c in chips:
        cx += chip(d, cx, y, c[0], c[1], f["sans_b"]) + 5
    y += 20
    d.rectangle([MARGIN, y, MARGIN + 44, y + 16], fill=RED)
    d.text((MARGIN + 5, y + 2), "UTC", font=f["sans_b"], fill=(255, 255, 255))
    tx = MARGIN + 52
    for t, lab in timeline:
        d.text((tx, y + 2), t, font=f["sans_b"], fill=RED)
        tx += int(d.textlength(t, font=f["sans_b"])) + 4
        d.text((tx, y + 2), lab, font=f["sans"], fill=INK)
        tx += int(d.textlength(lab, font=f["sans"])) + 16
    y += 19
    heroes, row1, row2 = features[:3], features[3:8], features[8:13]
    hw, hg, gap = 326, 170, 9
    for i, feat in enumerate(heroes):
        hero_card(d, MARGIN + i * (hw + gap), y, hw, hg, f, feat)
    y += hg + 3
    sw, sh, sgap = 193, 138, 8
    for i, feat in enumerate(row1):
        small_card(d, MARGIN + i * (sw + sgap), y, sw, sh, f, feat)
    y += sh + 3
    for i, feat in enumerate(row2):
        small_card(d, MARGIN + i * (sw + sgap), y, sw, sh, f, feat)
    y += sh + 3
    d.text((MARGIN, y), "THE REST OF THE DAY", font=f["sans_b13"], fill=RED)
    y += 17
    col_w, lx = 490, [MARGIN, MARGIN + 506]
    half = (len(rest) + 1) // 2
    for col in range(2):
        items = rest[col * half:(col + 1) * half] if col == 0 else rest[half:]
        yy = y
        for num, one, src, tag in items:
            s = "%d %s — %s%s" % (num, one, src, (" [%s]" % tag) if tag else "")
            d.text((lx[col], yy), s, font=f["sans13"], fill=INK)
            yy += 14
    y += half * 14 + 4
    d.text((MARGIN, y), "WHERE IT HAPPENED", font=f["sans_b"], fill=RED)
    d.text((MARGIN + 428, y), "FIELDS (16)", font=f["sans_b"], fill=RED)
    y += 15
    map_y = y
    draw_map(d, MARGIN, map_y, 400, 100, f, features)
    fx = MARGIN + 428
    fy = map_y
    for ln in wrap(d, fields_line, f["sans"], CW - 428, 4):
        d.text((fx, fy), ln, font=f["sans"], fill=INK)
        fy += 13
    d.text((fx, fy + 2), "Pins match the feature cards; pin colour = region.",
           font=f["sans"], fill=MUTED)
    y = map_y + 100 + 6
    box_y = y
    d.rectangle([MARGIN, box_y, W - MARGIN, box_y + 48], outline=RED, width=2)
    d.rectangle([MARGIN, box_y, MARGIN + 92, box_y + 18], fill=RED)
    d.text((MARGIN + 6, box_y + 3), "DATE CHECK", font=f["sans_b"],
           fill=(255, 255, 255))
    dy = box_y + 3
    for ln in wrap(d, date_check, f["sans"], CW - 104, 3):
        d.text((MARGIN + 100, dy), ln, font=f["sans"], fill=INK)
        dy += 13
    y = box_y + 48 + 6
    foot = ("Badges: CONFIRMED = 2+ outlets · OFFICIAL = on the record · "
            "REPORTED = not confirmed · CLAIM = one side says. Sources: "
            "Reuters, AP, BBC, CNN, Al Jazeera, Financial Times, WHO, UNCTAD, "
            "NASA. Drawn scenes, not photos.")
    for ln in wrap(d, foot, f["sans"], CW, 2):
        d.text((MARGIN, y), ln, font=f["sans"], fill=MUTED)
        y += 12
    return img, y
