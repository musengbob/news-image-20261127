#!/usr/bin/env python3
"""THE WORLD TODAY — Friday 27 November 2026.

Draws a dense one-page front page summing up the world's news of
Friday 27 November 2026 as a single 1024x1024 PNG. Every story was verified
against a primary source for 27 November 2026 (see STORIES.md); the Cairo
tanker fire happened on Wednesday 25 November and is shown only in the
"Not Today" box, never as 27 November news.

Deterministic: no randomness, no timestamps, no network. Running this script
twice writes byte-identical output.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 230)
INK = (22, 22, 22)
NAVY = (13, 27, 51)
NAVY2 = (20, 49, 92)
GOLD = (201, 162, 39)
GOLD_LT = (232, 197, 94)
RED = (179, 32, 44)
TEAL = (15, 118, 110)
GREEN = (27, 77, 46)
BLUE = (29, 78, 216)
ORANGE = (194, 65, 12)
PURPLE = (109, 40, 217)
CHARCOAL = (43, 43, 48)
MAP_BG = (226, 232, 226)
LAND = (176, 190, 158)
LAND_LINE = (120, 138, 105)
GREY = (90, 90, 86)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, fnt, max_w):
    """Greedy word wrap by pixel width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if d.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def text_block(d, x, y, lines, fnt, fill, leading=None):
    if leading is None:
        leading = int(fnt.size * 1.22)
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def rrect(d, box, fill=None, outline=None, width=1, radius=8):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


# ---------------------------------------------------------------- pictograms
def pic_eu(d, cx, cy, s):
    """Circle of gold stars on navy (EU summit table)."""
    import math
    for i in range(12):
        a = math.radians(i * 30 - 90)
        sx = cx + int(s * 0.62 * math.cos(a))
        sy = cy + int(s * 0.62 * math.sin(a))
        d.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=GOLD_LT)
    d.ellipse([cx - s * 0.30, cy - s * 0.30, cx + s * 0.30, cy + s * 0.30],
              outline=GOLD_LT, width=3)
    d.text((cx - 6, cy - 8), "EU", font=font(SANS_B, 15), fill=(255, 255, 255))


def pic_drone(d, cx, cy, s):
    """Quadcopter drone with radar arcs (Russia's drone night)."""
    d.line([cx - s * 0.7, cy - s * 0.45, cx + s * 0.7, cy + s * 0.45],
           fill=(255, 255, 255), width=4)
    d.line([cx - s * 0.7, cy + s * 0.45, cx + s * 0.7, cy - s * 0.45],
           fill=(255, 255, 255), width=4)
    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        px, py = cx + dx * s * 0.7, cy + dy * s * 0.45
        d.ellipse([px - 9, py - 4, px + 9, py + 4], fill=GOLD_LT)
    d.ellipse([cx - s * 0.34, cy - s * 0.22, cx + s * 0.34, cy + s * 0.22],
              fill=(255, 255, 255))
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=RED)
    for r in (s * 0.95, s * 1.15):
        d.arc([cx - r, cy - r, cx + r, cy + r], start=200, end=340,
              fill=GOLD_LT, width=3)


def pic_ballot(d, cx, cy, s):
    """Ballot box with a ticked paper (New Zealand election)."""
    # ticked paper, top-left of the box
    d.polygon([(cx - s * 0.62, cy - s * 0.78), (cx - s * 0.28, cy - s * 0.78),
               (cx - s * 0.28, cy - s * 0.38), (cx - s * 0.62, cy - s * 0.38)],
              fill=(255, 255, 255), outline=INK)
    d.line([cx - s * 0.56, cy - s * 0.6, cx - s * 0.47, cy - s * 0.5,
            cx - s * 0.34, cy - s * 0.72], fill=RED, width=4)
    # box
    d.rectangle([cx - s * 0.55, cy - s * 0.18, cx + s * 0.55, cy + s * 0.52],
                fill=(255, 255, 255), outline=INK, width=3)
    d.rectangle([cx - s * 0.28, cy - s * 0.18, cx + s * 0.28, cy - s * 0.11],
                fill=INK)
    # seat count, one centred string below the box
    label = "65 / 130"
    lf = font(SANS_B, 16)
    tw = d.textlength(label, font=lf)
    d.text((cx - tw / 2, cy + s * 0.6), label, font=lf, fill=(255, 255, 255))


def pic_shield(d, cx, cy, s):
    """Three linked shields (Mecca defence pact: Turkey, Pakistan, Saudi)."""
    for i, col in enumerate((TEAL, (255, 255, 255), GOLD_LT)):
        ox = (i - 1) * int(s * 0.5)
        d.polygon([(cx + ox - 13, cy - 16), (cx + ox + 13, cy - 16),
                   (cx + ox + 13, cy + 2), (cx + ox, cy + 18),
                   (cx + ox - 13, cy + 2)], fill=col, outline=INK)
    d.ellipse([cx - 3, cy - 8, cx + 3, cy - 2], fill=RED)


def pic_storm(d, cx, cy, s):
    """Storm cloud, lightning, rain (Thanksgiving nor'easter)."""
    d.ellipse([cx - s * 0.55, cy - s * 0.25, cx - s * 0.05, cy + s * 0.2],
              fill=(255, 255, 255))
    d.ellipse([cx - s * 0.25, cy - s * 0.45, cx + s * 0.35, cy + s * 0.15],
              fill=(255, 255, 255))
    d.ellipse([cx + s * 0.1, cy - s * 0.25, cx + s * 0.6, cy + s * 0.2],
              fill=(255, 255, 255))
    d.polygon([(cx + s * 0.05, cy + s * 0.1), (cx - s * 0.1, cy + s * 0.42),
               (cx + s * 0.02, cy + s * 0.42), (cx - s * 0.08, cy + s * 0.68),
               (cx + s * 0.22, cy + s * 0.22)], fill=GOLD_LT)
    for dx in (-0.55, -0.3):
        d.line([cx + dx * s, cy + s * 0.42, cx + (dx - 0.08) * s,
                cy + s * 0.62], fill=(200, 220, 240), width=3)


def pic_house_heart(d, cx, cy, s):
    """A house with a heart (nine children come home)."""
    d.polygon([(cx - s * 0.6, cy), (cx, cy - s * 0.55), (cx + s * 0.6, cy)],
              fill=RED)
    d.rectangle([cx - s * 0.45, cy - s * 0.02, cx + s * 0.45, cy + s * 0.55],
                fill=(255, 255, 255), outline=INK, width=2)
    d.rectangle([cx - s * 0.12, cy + s * 0.18, cx + s * 0.12, cy + s * 0.55],
                fill=INK)
    d.ellipse([cx - s * 0.28, cy + s * 0.28, cx - s * 0.05, cy + s * 0.5],
              fill=RED)
    d.ellipse([cx + s * 0.05, cy + s * 0.28, cx + s * 0.28, cy + s * 0.5],
              fill=RED)
    d.polygon([(cx - s * 0.28, cy + s * 0.36), (cx + s * 0.28, cy + s * 0.36),
               (cx, cy + s * 0.62)], fill=RED)


def pic_bowl(d, cx, cy, s):
    """A bowl with wheat stalks (hunger hotspots)."""
    for dx, tilt in ((-0.4, -8), (-0.15, -3), (0.15, 3), (0.4, 8)):
        x0 = cx + dx * s
        d.line([x0, cy + s * 0.1, x0 + tilt, cy - s * 0.5],
               fill=GOLD_LT, width=3)
        d.ellipse([x0 + tilt - 4, cy - s * 0.55, x0 + tilt + 4,
                   cy - s * 0.43], fill=GOLD_LT)
    d.polygon([(cx - s * 0.6, cy + s * 0.1), (cx + s * 0.6, cy + s * 0.1),
               (cx + s * 0.42, cy + s * 0.55), (cx - s * 0.42, cy + s * 0.55)],
              fill=(255, 255, 255))
    d.rectangle([cx - s * 0.6, cy + s * 0.02, cx + s * 0.6, cy + s * 0.14],
                fill=RED)


def pic_vote(d, cx, cy, s):
    """Ballot paper going into a box (Spain votes Sunday)."""
    d.polygon([(cx - s * 0.28, cy - s * 0.62), (cx + s * 0.08, cy - s * 0.62),
               (cx + s * 0.08, cy - s * 0.1), (cx - s * 0.28, cy - s * 0.1)],
              fill=(255, 255, 255), outline=INK)
    d.line([cx - s * 0.2, cy - s * 0.48, cx, cy - s * 0.48], fill=INK, width=2)
    d.line([cx - s * 0.2, cy - s * 0.34, cx, cy - s * 0.34], fill=INK, width=2)
    d.rectangle([cx - s * 0.55, cy - s * 0.08, cx + s * 0.55, cy + s * 0.55],
                fill=RED)
    d.rectangle([cx - s * 0.55, cy - s * 0.08, cx + s * 0.55, cy + s * 0.55],
                outline=INK, width=2)
    d.rectangle([cx - s * 0.25, cy - s * 0.08, cx + s * 0.25, cy - s * 0.01],
                fill=INK)


def pic_rubble(d, cx, cy, s):
    """Cracked building and a hand reaching out (Karachi survivor)."""
    d.polygon([(cx - s * 0.55, cy - s * 0.5), (cx - s * 0.1, cy - s * 0.5),
               (cx - s * 0.3, cy + s * 0.1), (cx - s * 0.55, cy + s * 0.1)],
              fill=(255, 255, 255), outline=INK)
    d.polygon([(cx + s * 0.05, cy - s * 0.35), (cx + s * 0.55, cy - s * 0.5),
               (cx + s * 0.55, cy + s * 0.1), (cx + s * 0.05, cy + s * 0.1)],
              fill=(200, 200, 195), outline=INK)
    d.polygon([(cx - s * 0.6, cy + s * 0.15), (cx - s * 0.2, cy + s * 0.35),
               (cx - s * 0.45, cy + s * 0.6), (cx - s * 0.65, cy + s * 0.45)],
              fill=GREY)
    d.polygon([(cx + s * 0.1, cy + s * 0.2), (cx + s * 0.5, cy + s * 0.35),
               (cx + s * 0.3, cy + s * 0.6), (cx - s * 0.05, cy + s * 0.55)],
              fill=(150, 150, 145))
    d.ellipse([cx + s * 0.05, cy + s * 0.42, cx + s * 0.2, cy + s * 0.57],
              fill=GOLD_LT)


def pic_barrel(d, cx, cy, s):
    """Oil barrel with a flame (Brent crude)."""
    d.rounded_rectangle([cx - s * 0.42, cy - s * 0.5, cx + s * 0.42,
                         cy + s * 0.55], radius=8, fill=(255, 255, 255),
                        outline=INK, width=2)
    d.line([cx - s * 0.42, cy - s * 0.2, cx + s * 0.42, cy - s * 0.2],
           fill=INK, width=3)
    d.line([cx - s * 0.42, cy + s * 0.22, cx + s * 0.42, cy + s * 0.22],
           fill=INK, width=3)
    d.polygon([(cx, cy - s * 0.85), (cx + s * 0.16, cy - s * 0.55),
               (cx + s * 0.05, cy - s * 0.55), (cx + s * 0.12, cy - s * 0.42),
               (cx - s * 0.12, cy - s * 0.42), (cx - s * 0.05, cy - s * 0.55),
               (cx - s * 0.16, cy - s * 0.55)], fill=GOLD_LT)


def pic_ball(d, cx, cy, s):
    """Football (Forest 3–2 Chelsea)."""
    d.ellipse([cx - s * 0.55, cy - s * 0.55, cx + s * 0.55, cy + s * 0.55],
              fill=(255, 255, 255), outline=INK, width=3)
    d.polygon([(cx - 6, cy - 8), (cx + 6, cy - 8), (cx + 9, cy + 1),
               (cx, cy + 8), (cx - 9, cy + 1)], fill=INK)
    for dx, dy in ((-0.42, -0.32), (0.42, -0.32), (-0.45, 0.32),
                   (0.45, 0.32), (0, -0.5)):
        d.ellipse([cx + dx * s - 3.5, cy + dy * s - 3.5, cx + dx * s + 3.5,
                   cy + dy * s + 3.5], fill=INK)


def pic_blast(d, cx, cy, s):
    """Blast starburst (Kuwait drone strike)."""
    import math
    pts = []
    for i in range(16):
        a = math.radians(i * 22.5)
        r = s * (0.62 if i % 2 == 0 else 0.3)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=GOLD_LT, outline=INK)
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=RED)


# ---------------------------------------------------------------- world map
# Simplified continent outlines as (lon, lat) points.
NORTH_AMERICA = [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80),
                 (-85, 80), (-80, 73), (-75, 72), (-65, 60), (-55, 52),
                 (-60, 45), (-70, 42), (-75, 35), (-80, 32), (-81, 25),
                 (-90, 21), (-95, 19), (-97, 16), (-92, 15), (-86, 13),
                 (-83, 9), (-79, 9), (-85, 11), (-90, 14), (-95, 16),
                 (-105, 20), (-110, 23), (-114, 29), (-120, 34), (-125, 40),
                 (-124, 48), (-130, 55), (-140, 60), (-155, 58), (-165, 60)]
GREENLAND = [(-55, 60), (-45, 60), (-40, 64), (-30, 68), (-25, 70),
             (-30, 74), (-45, 76), (-58, 74), (-60, 70)]
SOUTH_AMERICA = [(-79, 9), (-75, 10), (-70, 11), (-62, 10), (-55, 6),
                 (-50, 0), (-44, -3), (-38, -5), (-35, -8), (-40, -15),
                 (-48, -22), (-52, -32), (-58, -38), (-65, -41), (-68, -50),
                 (-70, -54), (-73, -50), (-73, -40), (-72, -30), (-70, -20),
                 (-75, -15), (-79, -8), (-81, -3), (-80, 1)]
AFRICA = [(-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15), (-15, 11),
          (-12, 8), (-8, 5), (-4, 5), (0, 6), (6, 4), (9, 4), (12, -1),
          (13, -5), (12, -12), (14, -18), (12, -25), (16, -29), (19, -34),
          (26, -34), (32, -29), (35, -24), (36, -18), (40, -15), (40, -10),
          (42, -4), (46, -1), (51, 2), (51, 11), (48, 11), (44, 11),
          (40, 15), (38, 18), (36, 22), (34, 27), (32, 31), (30, 31),
          (25, 32), (20, 32), (15, 33), (10, 34), (10, 37), (5, 37),
          (0, 36)]
EUROPE = [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-2, 48), (-4, 48),
          (-1, 49), (0, 50), (2, 51), (5, 53), (8, 55), (8, 57), (10, 59),
          (5, 60), (5, 62), (10, 64), (12, 66), (18, 69), (25, 71),
          (30, 70), (35, 68), (40, 68), (44, 68), (48, 68), (50, 69),
          (55, 68), (60, 69), (65, 68), (68, 66), (60, 62), (55, 58),
          (50, 55), (45, 52), (42, 48), (40, 45), (38, 44), (35, 44),
          (32, 44), (30, 46), (28, 44), (26, 40), (23, 38), (22, 37),
          (20, 40), (18, 40), (16, 38), (15, 40), (12, 42), (10, 44),
          (8, 44), (5, 43), (3, 42), (0, 39), (-2, 37), (-6, 36)]
ASIA = [(30, 36), (36, 36), (36, 33), (39, 31), (42, 29), (45, 29),
        (48, 30), (50, 29), (54, 27), (57, 26), (60, 25), (62, 25),
        (66, 25), (70, 24), (72, 20), (75, 15), (77, 8), (80, 7), (80, 13),
        (85, 19), (88, 22), (91, 22), (93, 17), (95, 16), (98, 10),
        (100, 8), (103, 2), (104, 1), (105, 9), (108, 11), (109, 15),
        (106, 20), (108, 21), (110, 20), (114, 22), (118, 24), (120, 28),
        (122, 32), (122, 37), (120, 40), (122, 42), (126, 40), (128, 38),
        (130, 42), (132, 43), (135, 44), (138, 46), (140, 45), (142, 50),
        (142, 55), (140, 60), (138, 65), (135, 70), (130, 72), (125, 73),
        (120, 73), (115, 73), (110, 74), (105, 77), (100, 77), (95, 76),
        (90, 75), (85, 74), (80, 73), (75, 72), (70, 72), (68, 70),
        (65, 68), (60, 69), (55, 68), (50, 69), (45, 68), (40, 68),
        (35, 68), (30, 70), (28, 71), (25, 71), (20, 69), (18, 69),
        (15, 68), (12, 66), (10, 64), (8, 62), (5, 60), (5, 58), (8, 57),
        (10, 55), (12, 54), (15, 54), (18, 55), (21, 55), (24, 58),
        (27, 59), (30, 60), (30, 62), (28, 65), (25, 66), (22, 65),
        (20, 63), (18, 60), (16, 58), (14, 56), (12, 54), (10, 52),
        (8, 50), (6, 48), (4, 46), (2, 44), (0, 43), (-2, 44), (-5, 43),
        (-8, 43), (-10, 40), (-9, 37), (-6, 36), (-2, 36), (0, 36),
        (5, 37), (10, 37), (12, 38), (15, 40), (18, 40), (20, 40),
        (23, 40), (26, 40), (28, 41), (30, 41), (30, 38), (28, 36)]
AUSTRALIA = [(114, -22), (114, -30), (115, -35), (118, -35), (124, -33),
             (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
             (145, -38), (150, -37), (153, -32), (153, -27), (150, -22),
             (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
             (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51)]
JAPAN = [(130, 31), (132, 33), (134, 34), (137, 35), (139, 35), (140, 38),
         (141, 40), (141, 44), (143, 43), (144, 44), (141, 45), (139, 42),
         (138, 38), (136, 36), (133, 34), (131, 32)]
NEW_ZEALAND = [(167, -45), (170, -42), (173, -40), (175, -38), (177, -38),
               (178, -37), (176, -40), (174, -41), (172, -43), (169, -46)]
CONTINENTS = [NORTH_AMERICA, GREENLAND, SOUTH_AMERICA, AFRICA, EUROPE,
              ASIA, AUSTRALIA, UK, JAPAN, NEW_ZEALAND]

# Map dots: (story number, lon, lat, label dx, label dy)
MAP_DOTS = [
    (1, 4.4, 50.8, 0, 0), (2, 30.5, 50.4, 0, 0), (3, 174.8, -41.3, 0, 0),
    (4, 32.9, 39.9, 0, 0), (5, -74.0, 40.7, 0, 0), (6, -3.7, 40.4, 0, 0),
    (7, 67.0, 24.9, 0, 0), (12, 47.5, 29.3, 0, 0), (13, 42.5, 17.0, 0, 0),
    (14, 34.5, 31.5, 0, 0), (15, 15.3, -4.3, 0, 0), (16, 31.6, 4.9, 0, 0),
    (18, 125.8, 39.0, 0, 0), (19, 36.8, -1.3, 0, 0), (20, -66.9, 10.5, 0, 0),
    (21, -75.7, 45.4, 4, -16), (23, 13.4, 52.5, 0, 0),
    (25, 121.5, 31.2, 16, 12), (29, 77.2, 28.6, 0, 0),
]


def project(lon, lat, x0, y0, x1, y1):
    x = x0 + (lon + 168.0) / 360.0 * (x1 - x0)
    y = y0 + (75.0 - lat) / 130.0 * (y1 - y0)
    return x, y


# ---------------------------------------------------------------- content
HEROES = [
    ("BRUSSELS", "EU SUMMIT ENDS WITH NO DEAL",
     "No budget deal, no \u20ac45bn Ukraine loan. 24 states backed it; "
     "next try 17\u201318 Dec.", NAVY2, pic_eu),
    ("KYIV", "155 DRONES IN ONE NIGHT",
     "83 jet Shaheds among them; 110 downed. Estonia warns; "
     "NATO jets scramble.", (91, 26, 26), pic_drone),
    ("WELLINGTON", "ONE SEAT SHORT",
     "65 of 130 \u2014 one short of a majority. The Opportunity "
     "Party\u2019s 7 seats decide who governs.", GREEN, pic_ballot),
]

BRIEFS = [
    ("TURKEY PACT", "Erdogan approves the Mecca defence pact with Pakistan "
     "and Saudi Arabia.", TEAL, pic_shield),
    ("DARK BLACK FRIDAY", "Nor\u2019easter leaves 500,000+ without power; "
     "Macy\u2019s parade postponed.", ORANGE, pic_storm),
    ("CHILDREN HOME", "Nine Ukrainian children return from Russia, mediated "
     "by Melania Trump.", PURPLE, pic_house_heart),
    ("HUNGER HOTSPOTS", "UN names 16 hotspots, up from 13; famine risk in "
     "Sudan and S. Sudan.", RED, pic_bowl),
    ("SPAIN VOTES SUNDAY", "Campaign ends; polls open Sunday 9am\u20138pm "
     "after a day of reflection.", BLUE, pic_vote),
    ("KARACHI SURVIVOR", "Man pulled alive after 54 hours; toll 7\u20138; "
     "building chief removed.", CHARCOAL, pic_rubble),
    ("BRENT $95.44", "Oil settles lower but takes its first weekly gain of "
     "November.", NAVY2, pic_barrel),
    ("FOREST 3\u20132 CHELSEA", "Gibbs-White double sinks Chelsea; third "
     "straight league defeat.", GREEN, pic_ball),
    ("KUWAIT STRIKE", "Two Italians killed in drone attack; Iran blamed, "
     "denies role.", (91, 26, 26), pic_blast),
]

NUMBERED = [
    "Houthi hit on Aramco Jazan refinery \u2014 reported Friday",
    "Gaza: Hamas weighs response after Thursday strikes",
    "Congo Ebola: WHO updates response plan (27 Nov)",
    "South Sudan lifts emergency in four states",
    "Nvidia: Jensen Huang back as CEO after 11 days",
    "Kim Jong Un calls for bigger nuclear arsenal",
    "Kenya cult leader convicted over 123 more deaths",
    "Venezuela to repeal law barring the opposition",
    "Canada upholds Quebec religious-symbols ban",
    "Myanmar: no full compliance with ICJ ruling",
    "Germany approves record budget, defence up",
    "Costa Rica bars UN rapporteur Albanese",
    "Markets rally as Shanghai jumps 3.7%",
    "Baidu unveils ERNIE 5.5 Flash, 280B MoE model",
    "Samsung: 10,000+ robots in chip fabs by 2030",
    "Xpeng unveils IRON humanoid robot",
    "India launches Chariot-1 AI models",
    "Japan to revise AI law, add penalties",
    "Tesla passes 1,000 Cybercabs in Texas",
    "Black Friday: 183m shoppers expected (NRF)",
    "Bremen 3\u20133 Gladbach: F\u00fcllkrug\u2019s late leveller",
    "U17 World Cup: Brazil 3\u20130, Japan 7\u20130",
    "C\u00f4te d\u2019Ivoire signs EBRD AI strategy pact",
    "Ghana plans $300m sovereign AI centre",
]

STATS = ["155 DRONES", "65/130 SEATS", "16 HOTSPOTS", "BRENT $95.44",
         "500,000+ IN THE DARK", "9 CHILDREN HOME"]


# ---------------------------------------------------------------- compose
def compose():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead
    d.rectangle([0, 0, W, 118], fill=NAVY)
    d.rectangle([0, 116, W, 118], fill=GOLD)
    title_f = font(SERIF_B, 62)
    t = "THE WORLD TODAY"
    d.text(((W - d.textlength(t, font=title_f)) / 2, 8), t,
           font=title_f, fill=(255, 255, 255))
    date_f = font(SANS_B, 29)
    dtxt = "FRIDAY  27  NOVEMBER  2026"
    dw = d.textlength(dtxt, font=date_f)
    d.text(((W - dw) / 2, 74), dtxt, font=date_f, fill=GOLD_LT)
    small_f = font(SANS, 13)
    d.text((24, 82), "ONE DAY \u00b7 ONE WORLD \u00b7 ONE PAGE",
           font=small_f, fill=(180, 190, 210))
    d.text((W - 24 - d.textlength("FRIDAY EDITION", font=small_f), 82),
           "FRIDAY EDITION", font=small_f, fill=(180, 190, 210))
    d.line([24, 100, 24 + 150, 100], fill=GOLD, width=2)
    d.line([W - 24 - 150, 100, W - 24, 100], fill=GOLD, width=2)

    # ---- heroes
    hx, hy, hw, gap = 24, 130, 322, 7
    for i, (kick, head, sub, col, pic) in enumerate(HEROES):
        x = hx + i * (hw + gap)
        rrect(d, [x, hy, x + hw, hy + 200], fill=(255, 255, 255),
              outline=(200, 192, 172), width=1, radius=6)
        rrect(d, [x, hy, x + hw, hy + 92], fill=col, radius=6)
        d.rectangle([x, hy + 70, x + hw, hy + 92], fill=col)
        pic(d, x + hw // 2, hy + 48, 46)
        d.text((x + 14, hy + 100), kick, font=font(SANS_B, 12), fill=RED)
        head_f = font(SANS_B, 21)
        y = text_block(d, x + 14, hy + 118,
                       wrap(d, head, head_f, hw - 28), head_f, INK, 24)
        sub_f = font(SANS, 13)
        text_block(d, x + 14, y + 2, wrap(d, sub, sub_f, hw - 28),
                   sub_f, (60, 60, 58), 16)

    # ---- section header helper
    def section(y, label):
        d.rectangle([24, y, W - 24, y + 26], fill=NAVY)
        d.text((34, y + 4), label, font=font(SANS_B, 15),
               fill=(255, 255, 255))
        return y + 26

    # ---- briefs
    y = section(342, "THE DAY IN BRIEF")
    bx, by, bw, bh = 24, y + 8, 322, 58
    for i, (head, body, col, pic) in enumerate(BRIEFS):
        col_i, row_i = i % 3, i // 3
        x = bx + col_i * (bw + gap)
        yy = by + row_i * (bh + 8)
        rrect(d, [x, yy, x + 52, yy + 52], fill=col, radius=6)
        pic(d, x + 26, yy + 26, 24)
        head_f = font(SANS_B, 14)
        d.text((x + 62, yy + 2), head, font=head_f, fill=INK)
        body_f = font(SANS, 12)
        text_block(d, x + 62, yy + 20,
                   wrap(d, body, body_f, bw - 62), body_f, (60, 60, 58), 15)

    # ---- numbered list
    y = section(566, "AROUND THE WORLD \u2014 24 MORE STORIES")
    ny = y + 8
    col_w = (W - 48) // 2
    num_f = font(SANS_B, 13)
    for i, item in enumerate(NUMBERED):
        col_i, row_i = i % 2, i // 2
        x = 24 + col_i * col_w
        yy = ny + row_i * 17
        n = str(i + 13)
        d.ellipse([x, yy - 1, x + 17, yy + 16], fill=RED)
        tw = d.textlength(n, font=font(SANS_B, 11))
        d.text((x + (17 - tw) / 2, yy + 1), n, font=font(SANS_B, 11),
               fill=(255, 255, 255))
        d.text((x + 23, yy), item, font=num_f, fill=INK)

    # ---- world map
    mx0, my0, mx1, my1 = 24, 806, 1000, 940
    rrect(d, [mx0, my0, mx1, my1], fill=MAP_BG, outline=(200, 192, 172),
          width=1, radius=6)
    d.text((mx0 + 10, my0 + 6), "WHERE IT HAPPENED",
           font=font(SANS_B, 12), fill=NAVY)
    d.text((mx1 - 10 - d.textlength("Dots match the story numbers above",
                                    font=font(SANS, 11)), my0 + 7),
           "Dots match the story numbers above", font=font(SANS, 11),
           fill=GREY)
    for poly in CONTINENTS:
        pts = [project(lon, lat, mx0 + 6, my0 + 22, mx1 - 6, my1 - 6)
               for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_LINE)
    dot_f = font(SANS_B, 10)
    for num, lon, lat, dx, dy in MAP_DOTS:
        ax, ay = project(lon, lat, mx0 + 6, my0 + 22, mx1 - 6, my1 - 6)
        cx, cy = ax + dx, ay + dy
        if dx or dy:
            d.line([ax, ay, cx, cy], fill=RED, width=1)
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED,
                  outline=(255, 255, 255), width=1)
        s = str(num)
        tw = d.textlength(s, font=dot_f)
        d.text((cx - tw / 2, cy - 6), s, font=dot_f, fill=(255, 255, 255))

    # ---- footer: stat strip + not-today + sources
    fy = 952
    d.rectangle([24, fy, W - 24, fy + 30], fill=NAVY)
    stat_f = font(SANS_B, 13)
    parts, total = [], 0
    for s in STATS:
        parts.append(s)
        total += d.textlength(s, font=stat_f)
    gaps = (W - 48 - total - 40) / (len(STATS) - 1)
    x = 24 + 20
    for s in STATS:
        d.text((x, fy + 7), s, font=stat_f, fill=GOLD_LT)
        x += d.textlength(s, font=stat_f) + gaps
    d.text((24, fy + 38),
           "NOT TODAY \u2014 Cairo\u2019s tanker fire killed 31 on Wed 25 Nov. "
           "It is not 27 Nov news.",
           font=font(SANS_B, 12), fill=RED)
    src_f = font(SANS, 10)
    d.text((24, fy + 56),
           "Sources: Xinhua \u00b7 Kyiv Post / Ukraine Air Force \u00b7 AP \u00b7 "
           "Reuters \u00b7 FAO\u2013WFP \u00b7 PowerOutage.us \u00b7 NRF \u00b7 WHO "
           "\u2014 every story verified for 27 November 2026.",
           font=src_f, fill=GREY)
    return img


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    compose().save(out, "PNG")
    print("wrote", out)
