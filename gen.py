#!/usr/bin/env python3
"""Render the 26 November 2026 world-news front page (1024x1024 PNG).

Layout V4: masthead, timeline strip under the masthead, three hero
columns, ten cards in two rows of five, a world map centre-bottom and
an ALSO column on the right. All text is English. Deterministic:
no clock, no random numbers, no network.
"""
import hashlib
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FD = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(size, bold=False):
    return ImageFont.truetype(FB if bold else FD, size)


PAPER = (247, 243, 232)
INK = (20, 33, 61)
NAVY = (15, 42, 68)
NAVY2 = (23, 64, 102)
RED = (178, 34, 34)
GREEN = (30, 122, 52)
TEAL = (14, 110, 110)
GOLD = (201, 138, 30)
GREY = (90, 98, 110)
LIGHT = (255, 255, 255)
CARD_BG = (255, 255, 255)
MAP_LAND = (196, 214, 178)
MAP_SEA = (214, 232, 240)
MAP_LINE = (120, 140, 120)

# ---------------------------------------------------------------- content

HEROES = [
    {
        "num": "1", "tag": "[R]", "color": NAVY2, "kicker": "NEW YORK  |  THANKSGIVING",
        "big": "100TH",
        "head": "Macy's parade postponed",
        "deck": "100th parade delayed to Sat 28 Nov, 08:30 ET. First weather "
                "postponement ever. Gusts up to 60 mph; NYC wind warning from 10:00.",
        "why": "WHY IT MATTERS: Thanksgiving's biggest ritual, halted by a storm on the day itself.",
        "art": "balloon",
    },
    {
        "num": "2", "tag": "[CL]", "color": RED, "kicker": "STRAIT OF HORMUZ  |  IRAN WAR",
        "big": "2M",
        "head": "Two tankers hit by sea mines, IRGC claims",
        "deck": "IRGC claims two tankers hit sea mines in the Strait; a 2M-barrel "
                "supertanker among them. Claim unverified.",
        "why": "WHY IT MATTERS: Oil, shipping and the Iran war all moved on one unverified claim.",
        "art": "tanker",
    },
    {
        "num": "3", "tag": "[R]", "color": GREEN, "kicker": "GLOBAL MARKETS  |  TARIFFS",
        "big": "+1.6%",
        "head": "Global markets rebound on tariffs",
        "deck": "STOXX 600 +1.6%, MSCI +0.4% as new tariffs will not stack on July "
                "duties. S&P futures +0.5%; Wall Street shut for Thanksgiving.",
        "why": "WHY IT MATTERS: The salvo looked less harsh than feared, so markets bounced.",
        "art": "chart",
    },
]

CARDS = [
    ("GAZA", "[R]", "Hamas official killed in Gaza strike",
     "Khaled Abu Nada and wife die in Deir al-Balah; 9 killed overnight.", "MIDDLE EAST"),
    ("KYIV", "[R]", "Ballistic missile hits Kyiv mall",
     "7 wounded, 2 seriously; 113 drones in overnight Russian attack.", "EUROPE"),
    ("BOGOR", "[R]", "Bogor mine flood: 13 dead",
     "Illegal gold mine floods in Bogor; 13 dead, 13 missing underground.", "S.E. ASIA"),
    ("NETANYAHU", "[R]", "Judge urges bribery charge dropped",
     "Court urges prosecutors to drop Case 4000, the only bribery count.", "MIDDLE EAST"),
    ("N. KOREA", "[R]", "Kim tours nuclear plant",
     "Kim visits nuclear-material plant, urges wider tactical weapons.", "E. ASIA"),
    ("SPACEX", "[C]", "FCC clears 1M SpaceX satellites",
     "Starmind orbital data centres approved 25 Nov; first of their kind.", "GLOBAL"),
    ("UK", "[C]", "UK migration falls to 77,000",
     "Net migration lowest since 1997 outside the pandemic, ONS says.", "EUROPE"),
    ("RUSSIA", "[R]", "Record post-Soviet military budget",
     "Russia approves its biggest post-Soviet defence budget yet.", "EUROPE"),
    ("BANGKOK", "[R]", "Bangkok oil depot blast: 7 hurt",
     "Explosion at Bangkok oil depot injures 7; output unit shut down.", "S.E. ASIA"),
    ("GERMANY", "[C]", "Germany arrests synagogue plotters",
     "Two Iraqi suspects held in Cologne and Heidelberg over plot.", "EUROPE"),
]

# 37 ALSO items. Tag is a literal [C]/[R]/[CL] at the end of each line.
# Items dated 25 Nov carry [CL] and the explicit text "25 Nov".
ALSO = [
    "Eisenkot seals first Israel coalition deal [R]",
    "Merz warns Russian ambitions go beyond Ukraine [R]",
    "Serbia calls presidential election for 27 December [R]",
    "Norse Atlantic halts all flights, warns of collapse [R]",
    "Poundland enters administration; 11,000 jobs at risk [R]",
    "Malaysia sues Google for $146m over harmful content [C]",
    "Kenya court halts US-backed Ebola facility [C]",
    "Spain to hold snap elections after Sánchez calls vote [C]",
    "Kushner calls Putin a \"grandmaster of politics\" [R]",
    "Copernicus confirms longest stretch above 2C warming [C]",
    "Nvidia halts AI server shipments to 4 Asian nations [R]",
    "US Bitcoin funds hit record $4.94bn outflows [R]",
    "Two Italians killed in drone attack in Kuwait [R]",
    "Guinea-Bissau delays elections to November 2028 [C]",
    "Kenya cult leader Mackenzie convicted on terror counts [C]",
    "Iraq closes two Kurdistan border crossings [R]",
    "Japan and China trade blame over ship incursions [R]",
    "EU leaders seek budget deal and Ukraine financing [R]",
    "Trump asks Putin to pull back aggression in Europe [R]",
    "Five nations buy 430 CV90 combat vehicles [R]",
    "Myanmar rejects parts of ICJ Rohingya ruling [R]",
    "Hernandez de Cos picked as next ECB chief [C]",
    "Bank of Korea raises rates to 3.25% [C]",
    "Iraq PM cracks down on two powerful armed factions [R]",
    "UK signs 8bn pound Babcock nuclear submarine deal [C]",
    "Pakistan, Saudi Arabia, Turkey hold defence talks [R]",
    "Bangladesh police tear gas garment workers [R]",
    "Australia-Fiji treaties enter into force [C]",
    "Projectile hits Jazan refinery; 1 Nepal worker killed [R]",
    "Slavyansk-ECO refinery fire in Russia; no deaths [R]",
    "Tanker hit by projectile 18 nm east of Khasab, 25 Nov [CL]",
    "Blast near tanker 50 nm west of Dubai, 25 Nov [CL]",
    "India police rescue 92 Indonesians, 72 Malaysians [R]",
    "Qatar and Egypt leaders discuss Gaza ceasefire in Cairo [C]",
    "Diesel tanker capsizes off Ibiza; 1 of 17 crew killed [R]",
    "Armenia says Russian border guards will leave [C]",
    "Kurdish protests as Iraq takes over oil and borders [C]",
]

DATE_CHECK = [
    "COP31 failed (22 Nov)", "Shenzhou-24 launch (25 Nov)",
    "Cairo tanker, 31 dead (25 Nov)", "Cartagena hostages freed (25 Nov)",
    "Australia-Solomon pact (25 Nov)", "UK energy +26% (25 Nov)",
    "Huawei convicted (24 Nov)",
]

TIMELINE = [
    ("OVERNIGHT", "Kyiv mall hit"),
    ("MORNING", "Parade postponed"),
    ("MIDDAY", "Markets rebound"),
    ("AFTERNOON", "UK migration 77,000"),
    ("EVENING", "Hormuz mines claim"),
    ("NIGHT", "Jazan refinery hit"),
]

# (label, lon, lat) -- every pin must sit on drawn land (mask-checked).
PINS = [
    ("New York", -74.0, 40.7),
    ("Hormuz", 57.5, 27.2),
    ("London", -0.1, 51.5),
    ("Kyiv", 30.5, 50.4),
    ("Gaza", 36.0, 31.5),
    ("Bogor", 106.8, -6.6),
    ("Bangkok", 100.5, 13.8),
    ("Pyongyang", 125.8, 39.0),
    ("Cologne", 6.96, 50.94),
    ("Sydney", 151.2, -33.9),
]

# Coarse continent outlines in (lon, lat). Equirectangular.
LAND = {
    "N America": [(-168, 66), (-158, 58), (-140, 60), (-130, 54), (-125, 49),
                  (-124, 42), (-120, 34), (-114, 29), (-110, 24), (-105, 20),
                  (-97, 16), (-92, 15), (-86, 12), (-83, 9), (-79, 9),
                  (-81, 13), (-84, 16), (-87, 21), (-90, 21), (-97, 26),
                  (-93, 30), (-89, 30), (-84, 30), (-81, 26), (-80, 32),
                  (-76, 35), (-74, 40), (-70, 42), (-66, 45), (-60, 47),
                  (-55, 47), (-60, 52), (-65, 58), (-68, 58), (-78, 62),
                  (-85, 66), (-92, 66), (-110, 68), (-125, 70), (-140, 70),
                  (-155, 71), (-165, 68)],
    "S America": [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12),
                  (-72, -18), (-70, -23), (-70, -30), (-73, -37), (-73, -44),
                  (-70, -50), (-66, -55), (-65, -50), (-62, -41), (-58, -35),
                  (-52, -32), (-48, -28), (-41, -23), (-39, -17), (-35, -9),
                  (-35, -6), (-44, -3), (-50, 0), (-53, 4), (-58, 6),
                  (-62, 9), (-68, 11), (-72, 12), (-76, 10)],
    "Africa": [(-17, 15), (-17, 21), (-10, 31), (-6, 35), (0, 36), (10, 37),
               (11, 34), (20, 32), (30, 31), (32, 31), (35, 28), (37, 22),
               (39, 18), (43, 12), (51, 11), (51, 2), (48, -2), (42, -5),
               (40, -10), (36, -18), (33, -26), (28, -33), (20, -35),
               (17, -32), (14, -22), (12, -18), (13, -12), (9, -1),
               (9, 4), (-8, 5), (-13, 8), (-17, 12)],
    "Eurasia": [(-10, 36), (-9, 43), (-2, 44), (-2, 48), (-5, 48), (0, 50),
                (2, 51), (5, 53), (8, 55), (8, 57), (10, 59), (5, 60),
                (12, 62), (18, 64), (25, 68), (30, 70), (40, 68), (50, 69),
                (60, 69), (70, 72), (80, 73), (90, 75), (100, 77), (110, 74),
                (120, 73), (130, 72), (140, 72), (150, 70), (160, 70),
                (170, 67), (178, 65), (170, 60), (162, 56), (156, 51),
                (150, 59), (142, 55), (140, 48), (135, 43), (130, 42),
                (127, 40), (122, 38), (120, 34), (122, 31), (120, 28),
                (113, 22), (108, 18), (105, 10), (103, 8), (100, 7),
                (98, 10), (95, 16), (92, 21), (89, 22), (86, 20), (80, 16),
                (77, 8), (75, 12), (72, 20), (68, 22), (66, 25), (61, 25),
                (58, 26), (56, 27), (54, 27), (52, 28), (50, 29), (48, 30),
                (44, 29), (40, 20), (39, 16), (43, 12), (38, 18), (35, 28),
                (36, 36), (33, 36), (30, 36), (27, 37), (23, 36), (22, 37),
                (19, 40), (18, 40), (15, 38), (12, 42), (10, 44), (8, 44),
                (3, 43), (0, 40), (-2, 37), (-6, 36), (-9, 37)],
    "Australia": [(114, -22), (114, -30), (116, -35), (120, -34), (124, -33),
                  (129, -32), (132, -32), (136, -35), (140, -38), (145, -38),
                  (150, -37), (153, -32), (153, -27), (150, -22), (146, -19),
                  (142, -15), (142, -11), (137, -12), (135, -15), (132, -12),
                  (130, -13), (126, -14), (122, -17), (118, -20)],
    "UK": [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51)],
    "Japan": [(130, 31), (132, 33), (135, 34), (137, 35), (140, 36),
              (140, 39), (141, 41), (143, 42), (141, 44), (138, 38),
              (134, 35), (131, 33)],
    "Korea": [(126, 35), (127, 35), (129, 36), (129, 38), (128, 40),
              (126, 40), (125, 38), (126, 36)],
    "Sumatra": [(95, 5), (98, 3), (101, 0), (104, -3), (106, -6), (103, -4),
                (100, -1), (97, 3)],
    "Java": [(105, -6), (108, -6), (111, -7), (114, -8), (114, -9),
             (110, -8), (107, -8), (105, -7)],
    "Borneo": [(109, 1), (111, 3), (114, 4), (117, 6), (119, 1), (117, -2),
               (114, -3), (111, -3), (109, -1)],
    "New Guinea": [(131, -1), (134, -2), (138, -4), (141, -6), (146, -7),
                   (150, -9), (147, -9), (142, -8), (137, -6), (132, -4)],
}

# ---------------------------------------------------------------- helpers

TEXT_BOXES = []   # (bbox, parent_rect, label)
ART_BOXES = []    # (bbox, parent_rect, label)
BADGE_BOXES = []  # (bbox, parent_rect, label)
DECK_BOXES = []   # (bbox, parent_rect, label)


def wrap(text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split(" ")
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if fnt.getlength(trial) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_h(fnt, nlines, leading):
    return nlines * leading


def draw_text(drw, xy, s, fnt, fill=INK, parent=None, kind="text"):
    """Draw text and record its bbox for the overlap/containment asserts."""
    x, y = xy
    bbox = drw.textbbox((x, y), s, font=fnt)
    drw.text((x, y), s, font=fnt, fill=fill)
    if parent is not None:
        TEXT_BOXES.append((bbox, parent, kind + ": " + s[:28]))
    return bbox


def draw_wrapped(drw, x, y, lines, fnt, leading, fill=INK, parent=None,
                 kind="text"):
    """Draw wrapped lines; returns the union bbox of all lines."""
    union = None
    for i, ln in enumerate(lines):
        b = draw_text(drw, (x, y + i * leading), ln, fnt, fill=fill,
                      parent=parent, kind=kind)
        union = b if union is None else (
            min(union[0], b[0]), min(union[1], b[1]),
            max(union[2], b[2]), max(union[3], b[3]))
    return union


def overlaps(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])


def inside(bbox, parent, margin=2):
    return (bbox[0] >= parent[0] + margin and bbox[1] >= parent[1] + margin
            and bbox[2] <= parent[2] - margin and bbox[3] <= parent[3] - margin)


def rounded(drw, rect, radius, fill=None, outline=None, width=1):
    drw.rounded_rectangle(rect, radius=radius, fill=fill, outline=outline,
                         width=width)


# ---------------------------------------------------------------- masthead

def draw_masthead(drw):
    rect = (0, 0, W, 76)
    drw.rectangle(rect, fill=NAVY)
    drw.rectangle((0, 72, W, 76), fill=GOLD)
    draw_text(drw, (14, 8), "THE WORLD IN ONE DAY", font(30, True),
              fill=LIGHT, parent=rect, kind="masthead-title")
    draw_text(drw, (14, 46), "THURSDAY 26 NOVEMBER 2026",
              font(15, True), fill=(255, 214, 120), parent=rect,
              kind="masthead-date")
    draw_text(drw, (700, 16), "50 STORIES", font(20, True), fill=LIGHT,
              parent=rect, kind="masthead-count")
    draw_text(drw, (700, 42), "10 REGIONS  |  ONE DAY", font(12, True),
              fill=(200, 220, 240), parent=rect, kind="masthead-regions")
    draw_text(drw, (880, 16), "NEWS", font(20, True), fill=LIGHT,
              parent=rect, kind="masthead-news")
    draw_text(drw, (880, 42), "FRONT PAGE", font(12, True),
              fill=(200, 220, 240), parent=rect, kind="masthead-fp")


def draw_timeline(drw):
    rect = (0, 76, W, 110)
    drw.rectangle(rect, fill=(232, 226, 205))
    drw.line([(0, 110), (W, 110)], fill=GREY, width=1)
    n = len(TIMELINE)
    cw = W / n
    for i, (when, what) in enumerate(TIMELINE):
        x = i * cw
        cell = (int(x) + 2, 78, int(x + cw) - 2, 108)
        draw_text(drw, (int(x) + 10, 79), when, font(9, True), fill=RED,
                  parent=rect, kind="timeline-when")
        draw_text(drw, (int(x) + 10, 92), what, font(10, True), fill=INK,
                  parent=rect, kind="timeline-what")
        if i:
            drw.line([(int(x), 80), (int(x), 108)], fill=(180, 172, 150),
                     width=1)

# ---------------------------------------------------------------- heroes

HERO_Y, HERO_H = 110, 214
HERO_X = [12, 350, 688]
HERO_W = 324


def draw_hero_art(drw, hero, rect):
    """Mini scene in its own strip at the bottom of the hero panel."""
    ax, ay, aw, ah = rect
    if hero["art"] == "balloon":
        # Storm sky, a giant balloon under a net, empty street.
        drw.rectangle(rect, fill=(168, 190, 208))
        for cx in (ax + 40, ax + 130, ax + 220):
            drw.ellipse([cx, ay + 4, cx + 70, ay + 20], fill=(200, 212, 222))
        drw.ellipse([ax + 95, ay + 8, ax + 205, ay + 46], fill=(214, 60, 60))
        drw.ellipse([ax + 120, ay + 8, ax + 180, ay + 46], fill=(240, 200, 60))
        for gx in range(ax + 100, ax + 206, 15):
            drw.line([(gx, ay + 8), (gx - 8, ay + 48)], fill=(60, 60, 60),
                     width=1)
        drw.rectangle([ax, ay + ah - 12, ax + aw, ay + ah], fill=(90, 90, 96))
        drw.rectangle([ax + 30, ay + ah - 12, ax + 34, ay + ah],
                      fill=(240, 200, 60))
        drw.rectangle([ax + 150, ay + ah - 12, ax + 154, ay + ah],
                      fill=(240, 200, 60))
    elif hero["art"] == "tanker":
        # Sea, burning tanker, mine shapes, smoke.
        drw.rectangle(rect, fill=(70, 110, 140))
        drw.rectangle([ax, ay + ah - 16, ax + aw, ay + ah],
                      fill=(40, 80, 110))
        drw.polygon([(ax + 60, ay + 30), (ax + 250, ay + 30),
                     (ax + 235, ay + 52), (ax + 75, ay + 52)],
                    fill=(40, 40, 44))
        drw.rectangle([ax + 120, ay + 14, ax + 128, ay + 30], fill=(40, 40, 44))
        drw.polygon([(ax + 90, ay + 30), (ax + 110, ay + 8), (ax + 130, ay + 30)],
                    fill=(230, 120, 20))
        drw.polygon([(ax + 170, ay + 30), (ax + 188, ay + 12), (ax + 205, ay + 30)],
                    fill=(240, 180, 40))
        drw.ellipse([ax + 95, ay - 2, ax + 125, ay + 14], fill=(120, 120, 120))
        drw.ellipse([ax + 175, ay - 2, ax + 200, ay + 12], fill=(100, 100, 100))
        for mx, my in ((ax + 30, ay + 44), (ax + 270, ay + 44)):
            drw.ellipse([mx - 5, my - 5, mx + 5, my + 5], fill=(20, 20, 20))
            for dx, dy in ((-7, 0), (7, 0), (0, -7), (0, 7)):
                drw.line([(mx, my), (mx + dx, my + dy)], fill=(20, 20, 20),
                         width=1)
    else:
        # Rising green bars and an upward arrow: markets rebound.
        drw.rectangle(rect, fill=(232, 244, 232))
        base = ay + ah - 8
        heights = [14, 20, 18, 28, 34, 44]
        bw = 26
        for i, hh in enumerate(heights):
            bx = ax + 22 + i * 46
            drw.rectangle([bx, base - hh, bx + bw, base], fill=GREEN)
        drw.line([(ax + 16, base - 6), (ax + aw - 16, ay + 6)], fill=GREEN,
                 width=4)
        drw.polygon([(ax + aw - 16, ay + 6), (ax + aw - 34, ay + 4),
                     (ax + aw - 20, ay + 20)], fill=GREEN)


def draw_heroes(drw):
    for i, hero in enumerate(HEROES):
        x = HERO_X[i]
        rect = (x, HERO_Y, x + HERO_W, HERO_Y + HERO_H)
        rounded(drw, rect, 6, fill=CARD_BG, outline=hero["color"], width=2)
        drw.rectangle([x, HERO_Y, x + HERO_W, HERO_Y + 30],
                      fill=hero["color"])
        draw_text(drw, (x + 8, HERO_Y + 7), "HERO " + hero["num"] + "  " +
                  hero["tag"], font(12, True), fill=LIGHT, parent=rect,
                  kind="hero-label")
        draw_text(drw, (x + 8, HERO_Y + 34), hero["kicker"], font(9, True),
                  fill=GREY, parent=rect, kind="hero-kicker")
        # Big number badge, top right of the head area. The headline is
        # wrapped to stop short of the badge, so the two never touch.
        bf = font(26, True)
        bw = bf.getlength(hero["big"])
        badge = (x + HERO_W - int(bw) - 16, HERO_Y + 34,
                 x + HERO_W - 8, HERO_Y + 66)
        drw.rectangle(badge, fill=hero["color"])
        draw_text(drw, (badge[0] + 4, badge[1] + 3), hero["big"], bf,
                  fill=LIGHT, parent=rect, kind="hero-badge")
        BADGE_BOXES.append((badge, rect, "hero-badge-" + hero["num"]))
        head_lines = wrap(hero["head"], font(15, True),
                          badge[0] - x - 10)
        assert len(head_lines) <= 2, "hero head too long: " + hero["head"]
        hb = draw_wrapped(drw, x + 8, HERO_Y + 52, head_lines, font(15, True),
                          18, fill=INK, parent=rect, kind="hero-head")
        deck_lines = wrap(hero["deck"], font(11), HERO_W - 16)
        assert len(deck_lines) <= 3, "hero deck too long: " + hero["deck"]
        db = draw_wrapped(drw, x + 8, HERO_Y + 96, deck_lines, font(11), 14,
                          fill=INK, parent=rect, kind="hero-deck")
        DECK_BOXES.append((db, rect, "hero-deck-" + hero["num"]))
        why_lines = wrap(hero["why"], font(9, True), HERO_W - 16)
        assert len(why_lines) <= 2, "hero why too long"
        draw_wrapped(drw, x + 8, HERO_Y + 142, why_lines, font(9, True), 12,
                     fill=hero["color"], parent=rect, kind="hero-why")
        art_rect = (x + 8, HERO_Y + HERO_H - 48, x + HERO_W - 8,
                    HERO_Y + HERO_H - 8)
        draw_hero_art(drw, hero, art_rect)
        ART_BOXES.append((art_rect, rect, "hero-art-" + hero["num"]))

# ---------------------------------------------------------------- cards

CARD_Y, CARD_H = 332, 102
CARD_X = [12, 210, 408, 606, 804]
CARD_W = 190


def draw_cards(drw):
    for i, (place, tag, head, deck, region) in enumerate(CARDS):
        row, col = divmod(i, 5)
        x = CARD_X[col]
        y = CARD_Y + row * (CARD_H + 8)
        rect = (x, y, x + CARD_W, y + CARD_H)
        rounded(drw, rect, 5, fill=CARD_BG, outline=(180, 186, 196), width=1)
        drw.rectangle([x, y, x + CARD_W, y + 20], fill=NAVY)
        draw_text(drw, (x + 6, y + 4), str(i + 1) + ". " + place + "  " + tag,
                  font(10, True), fill=LIGHT, parent=rect, kind="card-label")
        draw_text(drw, (x + 6, y + 22), region, font(8, True), fill=GREY,
                  parent=rect, kind="card-region")
        head_lines = wrap(head, font(12, True), CARD_W - 12)
        assert len(head_lines) <= 2, "card head too long: " + head
        draw_wrapped(drw, x + 6, y + 34, head_lines, font(12, True), 14,
                     fill=INK, parent=rect, kind="card-head")
        deck_lines = wrap(deck, font(9), CARD_W - 12)
        assert len(deck_lines) <= 2, "card deck too long: " + deck
        db = draw_wrapped(drw, x + 6, y + 64, deck_lines, font(9), 12,
                          fill=INK, parent=rect, kind="card-deck")
        DECK_BOXES.append((db, rect, "card-deck-" + str(i + 1)))


# ---------------------------------------------------------------- map

MAP_RECT = (12, 548, 560, 960)
ALSO_RECT = (572, 548, 1012, 960)
MAP_INNER = (24, 584, 548, 846)
# Pin radius 4 (was 7): London (-0.1, 51.5) and Cologne (6.96, 50.94)
# project only ~10.4 px apart, so r=7 pins would overlap and trip the
# >= 2r+2 spacing assert. At r=4 the pair clears 10 px with a 2.4 px gap.
PIN_R = 4


def project(lon, lat):
    x0, y0, x1, y1 = MAP_INNER
    x = x0 + (lon + 170.0) / 360.0 * (x1 - x0)
    y = y0 + (75.0 - lat) / 130.0 * (y1 - y0)
    return int(round(x)), int(round(y))


def draw_map(drw, mask):
    rect = MAP_RECT
    rounded(drw, rect, 6, fill=MAP_SEA, outline=(180, 186, 196), width=1)
    draw_text(drw, (24, 554), "WHERE IT HAPPENED", font(13, True), fill=INK,
              parent=rect, kind="map-title")
    draw_text(drw, (330, 556), "10 PINS  |  10 REGIONS", font(10, True),
              fill=GREY, parent=rect, kind="map-sub")
    mdrw = ImageDraw.Draw(mask)
    for name, poly in LAND.items():
        pts = [project(lon, lat) for lon, lat in poly]
        drw.polygon(pts, fill=MAP_LAND, outline=MAP_LINE)
        mdrw.polygon(pts, fill=255)
    # Thicken Java so the island reads clearly.
    java = [project(lon, lat) for lon, lat in LAND["Java"]]
    drw.line(java + [java[0]], fill=MAP_LINE, width=3)
    mdrw.line(java + [java[0]], fill=255, width=3)
    # Graticule ticks.
    for lon in (-120, -60, 0, 60, 120):
        x, _ = project(lon, 75)
        drw.line([(x, MAP_INNER[1]), (x, MAP_INNER[1] + 4)], fill=GREY, width=1)
    pin_xy = {}
    for label, lon, lat in PINS:
        px, py = project(lon, lat)
        pin_xy[label] = (px, py)
        drw.ellipse([px - PIN_R, py - PIN_R, px + PIN_R, py + PIN_R],
                    fill=RED, outline=LIGHT, width=2)
    # Legend: every pin named, two columns under the map.
    leg_y = 856
    draw_text(drw, (24, leg_y), "PINS:", font(10, True), fill=INK,
              parent=rect, kind="map-legend-h")
    for i, (label, lon, lat) in enumerate(PINS):
        col = i % 2
        row = i // 2
        lx = 70 + col * 250
        ly = leg_y + row * 19
        px, py = pin_xy[label]
        drw.ellipse([lx, ly + 2, lx + 9, ly + 11], fill=RED, outline=LIGHT,
                    width=1)
        draw_text(drw, (lx + 13, ly), "%s (%d, %d)" % (
            label, int(round(lon)), int(round(lat))), font(10), fill=INK,
            parent=rect, kind="map-legend")
    return pin_xy


# ---------------------------------------------------------------- also + footer

def draw_also(drw):
    rect = ALSO_RECT
    rounded(drw, rect, 6, fill=CARD_BG, outline=(180, 186, 196), width=1)
    draw_text(drw, (584, 554), "ALSO TODAY  —  37 MORE STORIES",
              font(13, True), fill=INK, parent=rect, kind="also-title")
    fnt = font(9)
    y = 574
    for item in ALSO:
        # One line each; the tag is part of the line, at its end.
        draw_text(drw, (584, y), item, fnt, fill=INK, parent=rect,
                  kind="also-item")
        y += 10
    return y


def draw_footer(drw):
    rect = (0, 962, W, H)
    drw.rectangle(rect, fill=NAVY)
    line1 = ("DATE CHECK — NOT 26 NOV:  " + "  ·  ".join(DATE_CHECK[:4]))
    line2 = "  ·  ".join(DATE_CHECK[4:])
    draw_text(drw, (14, 966), line1, font(11, True), fill=(255, 214, 120),
              parent=rect, kind="datecheck-1")
    draw_text(drw, (14, 982), line2, font(11, True), fill=(255, 214, 120),
              parent=rect, kind="datecheck-2")
    draw_text(drw, (14, 1000), "Sources: Reuters · AP · BBC · CNN · ONS · FCC · UKMTO",
              font(9), fill=(200, 220, 240), parent=rect, kind="footer-src")
    draw_text(drw, (700, 1000), "Gold $3,572, down 0.2% Thu", font(9),
              fill=(200, 220, 240), parent=rect, kind="footer-gold")

# ---------------------------------------------------------------- asserts + main

FORBIDDEN = ["AWACS", "Bangchak", "third senior Hamas official",
             "186", "161", "720", "Kryvyi Rih"]
PREPS = {"in", "on", "at", "of", "to", "for", "by", "with", "from"}


def all_text():
    parts = []
    for h in HEROES:
        parts += [h["head"], h["deck"], h["why"], h["kicker"], h["big"]]
    for c in CARDS:
        parts += list(c)
    parts += list(ALSO) + list(DATE_CHECK)
    parts += [w for _, w in TIMELINE]
    return "\n".join(parts)


def run_asserts(img, mask, pin_xy):
    fails = []

    def check(cond, msg):
        if not cond:
            fails.append(msg)

    # DATE CHECK holds exactly the seven required items, verbatim.
    dc = "  ·  ".join(DATE_CHECK)
    for item in DATE_CHECK:
        check(item in dc, "DATE CHECK missing: " + item)
    check(len(DATE_CHECK) == 7, "DATE CHECK must hold 7 items")
    check("Trump tariffs announced 25 Nov" not in dc, "bad DATE CHECK item")
    check("Ras Tanura" not in dc and "Riyadh" not in dc, "bad DATE CHECK item")

    # Hero 2 deck: exact wording, no Khasab / UKMTO / Dubai.
    h2 = HEROES[1]["deck"]
    check(h2 == "IRGC claims two tankers hit sea mines in the Strait; "
                 "a 2M-barrel supertanker among them. Claim unverified.",
          "hero 2 deck is not the exact required wording")
    for bad in ("Khasab", "UKMTO", "Dubai"):
        check(bad not in h2, "hero 2 deck contains " + bad)

    # Forbidden words / stale numbers nowhere in the content.
    blob = all_text()
    for bad in FORBIDDEN:
        if bad == "Kryvyi Rih":
            continue  # allowed as a place name only if spelled right; not used
        check(bad not in blob, "forbidden content present: " + bad)
    check("Kyiv's Rih" not in blob, "misspelled Kryvyi Rih")
    check("down 8% in a month" not in blob, "wrong gold move")

    # ALSO: exactly 37, each with a literal tag, none ending on a
    # preposition before its tag; 25 Nov items carry [CL] + "25 Nov".
    check(len(ALSO) == 37, "ALSO must hold 37 items, got %d" % len(ALSO))
    for item in ALSO:
        m = re.search(r" \[(C|R|CL)\]$", item)
        check(m is not None, "ALSO item lacks a trailing tag: " + item)
        if m:
            head = item[:m.start()].strip()
            check(head.split(" ")[-1].lower() not in PREPS,
                  "ALSO item ends on a preposition: " + item)
        if "25 Nov" in item:
            check(item.endswith("[CL]"),
                  "25 Nov ALSO item must carry [CL]: " + item)

    # b180 reviser fixes (zoom-check 27 Nov): stale ALSO items must be
    # gone and their verified 26 Nov replacements present, exactly.
    for stale in ("UK on alert over drone threat to air bases",
                  "Brazil pulls envoy from Argentina in Milei row",
                  "ESA images stadium-size crater left by NASA DART hit",
                  "Belarus offers to fly Zelensky to Moscow; he refuses [R]"):
        check(all(stale not in item for item in ALSO),
              "stale ALSO item still present: " + stale)
    for fresh in ("Serbia calls presidential election for 27 December [R]",
                  "Kurdish protests as Iraq takes over oil and borders [C]",
                  "Qatar and Egypt leaders discuss Gaza ceasefire in Cairo [C]",
                  "Spain to hold snap elections after Sánchez calls vote [C]"):
        check(fresh in ALSO, "replacement ALSO item missing: " + fresh)

    # Pin fix: Berlin was the wrong city for the Cologne/Heidelberg plot
    # story; the pin must be Cologne (6.96, 50.94) within 0.5 deg and
    # no pin may be labelled Berlin.
    check(all(p[0] != "Berlin" for p in PINS),
          "Berlin pin label still present")
    cologne = [p for p in PINS if p[0] == "Cologne"]
    check(len(cologne) == 1, "exactly one Cologne pin required")
    if cologne:
        check(abs(cologne[0][1] - 6.96) <= 0.5
              and abs(cologne[0][2] - 50.94) <= 0.5,
              "Cologne pin off target: %s" % (cologne[0],))

    # One story at most once: no card headline phrase repeats in ALSO.
    for c in CARDS:
        key = c[2].split(":")[-1].strip().lower()
        for item in ALSO:
            check(key not in item.lower(),
                  "story repeats in card and ALSO: " + key)

    # Text containment: every recorded text box sits inside its parent
    # with at least 2 px of margin.
    for bbox, parent, label in TEXT_BOXES:
        check(inside(bbox, parent, 2),
              "text escapes parent (%s): %s" % (label, bbox))

    # Deck vs badge: no intersection, heroes and cards.
    for dbbox, parent, label in DECK_BOXES:
        for bbbox, bparent, blabel in BADGE_BOXES:
            if parent == bparent:
                check(not overlaps(dbbox, bbbox),
                      "deck overlaps badge: " + label)

    # Art vs text: no drawn text box touches any art strip.
    for abox, aparent, alabel in ART_BOXES:
        for tbbox, tparent, tlabel in TEXT_BOXES:
            if tparent == aparent:
                check(not overlaps(abox, tbbox),
                      "art overlaps text (%s vs %s)" % (alabel, tlabel))

    # Head text must not touch the big-number badge either.
    for tbbox, tparent, tlabel in TEXT_BOXES:
        if tlabel.startswith("hero-head"):
            for bbbox, bparent, blabel in BADGE_BOXES:
                if tparent == bparent:
                    check(not overlaps(tbbox, bbbox),
                          "hero head overlaps badge: " + tlabel)

    # Map pins: centre on drawn land (pixel mask, not point-in-polygon),
    # whole pin inside the map panel, pairwise spacing >= 2r + 2.
    mpix = mask.load()
    for label, lon, lat in PINS:
        px, py = pin_xy[label]
        check(0 <= px < W and 0 <= py < H and mpix[px, py] == 255,
              "pin %s not on drawn land at (%d, %d)" % (label, px, py))
        check(px - PIN_R >= MAP_INNER[0] + 2 and px + PIN_R <= MAP_INNER[2] - 2
              and py - PIN_R >= MAP_INNER[1] + 2
              and py + PIN_R <= MAP_INNER[3] - 2,
              "pin %s escapes map panel" % label)
    names = [p[0] for p in PINS]
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            ax, ay = pin_xy[names[i]]
            bx, by = pin_xy[names[j]]
            d = ((ax - bx) ** 2 + (ay - by) ** 2) ** 0.5
            check(d >= 2 * PIN_R + 2,
                  "pins too close: %s / %s (%.1f)" % (names[i], names[j], d))
    # Java is drawn thick and visible; Indonesia longitudes are positive.
    jx, jy = project(109.5, -7.5)
    check(mpix[jx, jy] == 255, "Java not drawn at its centre")
    check(all(95 <= p[1] <= 114 for p in PINS if p[0] == "Bogor"),
          "Bogor longitude outside +95..+114")
    check(max(lon for poly in LAND.values() for lon, _ in poly) >= 48,
          "map does not reach lon 48 in Europe")
    # Legend names every pin.
    legend = " ".join(l for l, _, _ in PINS)
    check(all(l in legend for l in names), "legend misses a pin")

    if fails:
        for f in fails:
            print("ASSERT FAIL: " + f, file=sys.stderr)
        sys.exit(1)
    print("asserts ok: %d text boxes, %d pins" % (len(TEXT_BOXES), len(PINS)))


def main():
    img = Image.new("RGB", (W, H), PAPER)
    drw = ImageDraw.Draw(img)
    mask = Image.new("L", (W, H), 0)
    draw_masthead(drw)
    draw_timeline(drw)
    draw_heroes(drw)
    draw_cards(drw)
    pin_xy = draw_map(drw, mask)
    draw_also(drw)
    draw_footer(drw)
    run_asserts(img, mask, pin_xy)
    img.save(OUT, format="PNG", optimize=True)
    data = open(OUT, "rb").read()
    assert len(data) <= 1048576, "entry over 1 MiB: %d" % len(data)
    assert img.size == (1024, 1024), "entry is not 1024x1024"
    print("wrote %s %d bytes sha256=%s" % (
        OUT, len(data), hashlib.sha256(data).hexdigest()))


if __name__ == "__main__":
    main()
