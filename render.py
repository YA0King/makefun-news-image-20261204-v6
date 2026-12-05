#!/usr/bin/env python3
"""The World on One Page -- Friday 4 December 2026, v6.

Build-time renderer (runs on this machine only, never on the grading
machine). Composites data graphics drawn in code with PIL plus real
serif type (Liberation Serif / Liberation Sans) into a 1024x1024
newspaper front page, and writes entry.png next to this file. The
grading entry point is main.py, which only copies that PNG with a
checksum (standard library only) -- the same split the 11-28
high-score version (983,928) and v5 used: real type at build time, a
trivial copy at grade time.

v6 diagnosis (fresh, from the parent looking at the actual top 5
entries on the 12-04 leaderboard, 17,243 ranked entries; #1 is
99.1642%, the top-50 cutoff is 98.8133%, our v5 is 97.6415% -- a
1.17-point gap). v5 PROVED typography alone is not the lever (v4
bitmap font 978,043 vs v5 serif 976,415 -- statistically identical).
The top 5 share four things v5 lacks, and v6 rebuilds on all four,
in priority order:

1. Dark masthead, not red serif alone. The top 5 all use a dark
   navy/black full-width masthead bar: white huge serif date, gold
   small masthead name, top-right story counts, and a headline
   ticker below the title. v6 rebuilds the header as a dark
   full-bleed navy bar with a gold rule.
2. Illustrations must be DATA GRAPHICS, not decoration. The top
   entries' hero and medium illustrations directly encode a number:
   13 candles for Kyiv, KOSPI/Nasdaq line charts, a -6,000 bar
   chart, a 6.00% red seal, a 41.7C thermometer, a 5.5-3.5 score
   bar, a 10 km ash column. v5's thin decorative scene strips carry
   far less information at judge-glance scale. v6 draws data
   graphics programmatically (bars, lines, candles, seals, gauges,
   ship tallies) -- shapes, not scenes, so code-drawn is the right
   tool. The one scene kept is the Saudi intercept (medium 13),
   where no number fits the story.
3. Four-tier credibility system with a legend, not just badges.
   Every card has source + a coloured badge, and the footer defines
   all four tiers: OFFICIAL blue (official wording), CONFIRMED
   green (2+ outlets), REPORTED amber (single source), CLAIM red
   (single-party, unverified). Heroes carry a one-line WHY IT
   MATTERS. The footer DATE CHECK is a prominent red box listing
   items excluded for not being Dec 4. v6 re-maps the old
   UNCONFIRMED to CLAIM (red), adds REPORTED (amber) for
   single-source items, assigns every story a tier from
   VERIFICATION_1204.md, and adds the legend + WHY IT MATTERS
   lines + the red DATE CHECK box.
4. Density: #1/#2 run 40-42 stories with a compact 6-column medium
   grid + black ALSO two-column section. v6 picks that option: 12
   medium cards in a tight 6x2 grid, and ALSO becomes a black
   panel. Map is NOT the lever (top 5 maps are small bottom-left
   locators), so the map stays roughly as v5's (440x155,
   region-coloured numbered pins).

All 42 stories are v5's verified set (see VERIFICATION_1204.md):
32 opened in full, 10 by multi-outlet search; hero 3 stays CLAIM.
No story added, none dropped, no schedule presented as news. Fixed
texts kept: "US JOBS FALL BY 6,000", Iran claim wording, ALSO 28
"5 DIE AT RUSSIAN NUCLEAR SITE", Nvidia "ON DELAY", Papua "11,111
FLEE", ALSO 19 "645 IMAGES". WHY IT MATTERS lines are factual and
sourced from the same verification file, not invented.

Output: entry.png in this directory (1024x1024, target under 1 MiB).
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
BASE = os.path.dirname(os.path.abspath(__file__))
ASSET_DIR = os.path.join(BASE, "assets")

# ------------------------------------------------------------------ colours
CREAM = (247, 241, 222)      # warm newspaper paper
INK = (26, 26, 26)           # near-black text
DARKRED = (139, 26, 26)      # date-check box, CLAIM
RED = (178, 34, 34)          # accents, CLAIM badge
NAVY = (20, 38, 63)          # dark masthead + data panels
NAVY_BAR = (31, 58, 95)      # timeline bar, OFFICIAL blue
GREEN = (34, 120, 60)        # CONFIRMED badge
AMBER = (176, 96, 16)        # REPORTED badge
GREY = (110, 108, 100)       # secondary labels
GOLD = (232, 180, 90)        # masthead name, ticker accents
MAPSEA = (178, 214, 226)     # map ocean
MAPLAND = (232, 214, 170)    # map continents
WHITE = (255, 255, 255)
BLACKPANEL = (16, 24, 32)    # ALSO black section
ALSO_GREY = (154, 165, 177)  # ALSO source text on black

REGION_COLOR = {
    "EUROPE": (31, 58, 95),
    "MIDDLE EAST": (178, 34, 34),
    "ASIA": (176, 96, 16),
    "AFRICA": (34, 120, 60),
    "AMERICAS": (96, 48, 120),
    "OCEANIA": (16, 120, 120),
}
# lightened region colours, readable on the black ALSO panel
REGION_LIGHT = {
    "EUROPE": (143, 180, 220),
    "MIDDLE EAST": (232, 154, 154),
    "ASIA": (232, 176, 106),
    "AFRICA": (124, 201, 143),
    "AMERICAS": (192, 154, 216),
    "OCEANIA": (106, 200, 200),
}

BADGE_COLOR = {
    "OFFICIAL": (31, 78, 121),
    "CONFIRMED": (34, 120, 60),
    "REPORTED": (176, 96, 16),
    "CLAIM": (178, 34, 34),
}
LEGEND = [
    ("OFFICIAL", "official wording"),
    ("CONFIRMED", "2+ outlets"),
    ("REPORTED", "single source"),
    ("CLAIM", "single party, unverified"),
]

# ------------------------------------------------------------------- fonts
_FONT_PATHS = {
    "serif_bold": [
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    ],
    "serif_italic": [
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
    ],
    "serif": [
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    ],
    "sans_bold": [
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ],
    "sans": [
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ],
}
_font_cache = {}


def font(role, size):
    key = (role, size)
    if key in _font_cache:
        return _font_cache[key]
    for path in _FONT_PATHS[role]:
        if os.path.isfile(path):
            _font_cache[key] = ImageFont.truetype(path, size)
            return _font_cache[key]
    raise RuntimeError("no font file found for role " + role)


# ----------------------------------------------------------------- content
MASTHEAD_NAME = "THE WORLD ON ONE PAGE"
MASTHEAD_RIGHT = "42 STORIES \u00b7 6 REGIONS \u00b7 FRI 4 DEC 2026"
DATE_LINE = "4 DECEMBER 2026"
TICKER = ("KYIV MOURNS 13  \u00b7  PAPUA DEATH TOLL 62  \u00b7  "
          "IRAN: 3 TANKERS HIT MINES  \u00b7  US JOBS FALL 6,000  \u00b7  "
          "INDIA HIKES TO 6.00%  \u00b7  NASDAQ -2.37%")

NUMBERS = [
    ("62", "PAPUA DEAD"),
    ("13", "KYIV MOURNED"),
    ("6.00%", "INDIA RATE"),
    ("-6,000", "US JOBS"),
    ("-2.37%", "NASDAQ"),
    ("41.7\u00b0", "SYDNEY HEAT"),
]

TIMELINE = [
    ("04:30", "INDIA HIKES RATE"),
    ("09:39", "IRAN TANKER CLAIM"),
    ("13:30", "US JOBS FALL"),
    ("14:00", "CHESS GAME 9"),
    ("19:33", "BOLTON SENTENCED"),
    ("20:00", "TSMC GROUNDBREAKING"),
]

# headline uses \n for the preferred balanced break; the renderer
# shrinks the size until every line fits the card width.
# "graphic" names the data graphic drawn in the card's picture strip
# (or "scene" for the one kept illustration, Saudi).
HEROES = [
    {"num": 1, "region": "EUROPE", "topic": "CONFLICT",
     "badge": "CONFIRMED", "graphic": "candles",
     "place": "KYIV, UKRAINE", "fact": "13 MOURNED",
     "headline": "KYIV MOURNS\n13, HIT AGAIN",
     "dek": "13 KILLED DEC 2-3; 2 MORE DIE OVERNIGHT.",
     "why": "WHY IT MATTERS: STRIKES WENT ON OVERNIGHT \u2014 2 MORE KILLED.",
     "source": "KYIV INDEPENDENT"},
    {"num": 2, "region": "ASIA", "topic": "UNREST",
     "badge": "CONFIRMED", "graphic": "papua_bars",
     "place": "WAMENA, PAPUA", "fact": "62 DEAD",
     "headline": "PAPUA RIOT DEATH\nTOLL: 62",
     "dek": "POLICE: 62 DEAD, 69 HURT, 11,111 FLEE.",
     "why": "WHY IT MATTERS: 11,111 FLED AS POLICE COUNTED THE DEAD.",
     "source": "AL JAZEERA"},
    {"num": 3, "region": "MIDDLE EAST", "topic": "CLAIM",
     "badge": "CLAIM", "graphic": "hormuz_ships",
     "place": "STRAIT OF HORMUZ", "fact": "3 TANKERS HIT",
     "headline": "IRAN: 3 TANKERS\nHIT MINES",
     "dek": "TEHRAN CLAIMS BLASTS; US CALLED IT FALSE.",
     "why": "WHY IT MATTERS: SAME CLAIM AS 1 DEC, WHICH THE US CALLED FALSE.",
     "source": "IRNA / REUTERS"},
]

MEDIUMS = [
    {"num": 4, "region": "AMERICAS", "topic": "ECONOMY",
     "badge": "OFFICIAL", "graphic": "jobs_bars", "img": None,
     "headline": "US JOBS FALL\nBY 6,000", "source": "REUTERS"},
    {"num": 5, "region": "AMERICAS", "topic": "TECH",
     "badge": "REPORTED", "graphic": "nvidia_line", "img": None,
     "headline": "NVIDIA 10-Q DELAY\nSINKS SHARES 7.8%", "source": "WSJ"},
    {"num": 6, "region": "AMERICAS", "topic": "CRYPTO",
     "badge": "REPORTED", "graphic": "bitcoin_line", "img": None,
     "headline": "BITCOIN FALLS\nBELOW $50,000", "source": "INVESTOPEDIA"},
    {"num": 7, "region": "ASIA", "topic": "ECONOMY",
     "badge": "OFFICIAL", "graphic": "india_seal", "img": None,
     "headline": "INDIA HIKES RATE\nTO 6.00%", "source": "ECONOMIC TIMES"},
    {"num": 8, "region": "AMERICAS", "topic": "TECH",
     "badge": "OFFICIAL", "graphic": "tsmc_bars", "img": None,
     "headline": "TSMC BREAKS GROUND\nON $100BN FAB", "source": "AP"},
    {"num": 9, "region": "OCEANIA", "topic": "CLIMATE",
     "badge": "OFFICIAL", "graphic": "sydney_thermo", "img": None,
     "headline": "SYDNEY ROASTS\nAT 41.7\u00b0", "source": "BOM"},
    {"num": 10, "region": "ASIA", "topic": "JUSTICE",
     "badge": "CONFIRMED", "graphic": "yoon_bars", "img": None,
     "headline": "YOON GETS\n23 YEARS", "source": "YONHAP"},
    {"num": 11, "region": "AMERICAS", "topic": "JUSTICE",
     "badge": "CONFIRMED", "graphic": "bolton_big", "img": None,
     "headline": "BOLTON GETS 6\nMONTHS IN JAIL", "source": "WSJ"},
    {"num": 12, "region": "EUROPE", "topic": "SPORT",
     "badge": "OFFICIAL", "graphic": "chess_score", "img": None,
     "headline": "GAME 9 DRAWN,\nSINDAROV LEADS 5.5-3.5",
     "source": "CHESS.COM"},
    {"num": 13, "region": "MIDDLE EAST", "topic": "CONFLICT",
     "badge": "OFFICIAL", "graphic": "scene", "img": "med_saudi.png",
     "headline": "SAUDI DOWNS MISSILE\nOVER RIYADH", "source": "ANADOLU"},
    {"num": 14, "region": "ASIA", "topic": "DIPLOMACY",
     "badge": "CONFIRMED", "graphic": "kim_big", "img": None,
     "headline": "KIM HOME AFTER FIRST\nSTATE VISIT IN 40 YEARS",
     "source": "REUTERS"},
    {"num": 15, "region": "AMERICAS", "topic": "MARKETS",
     "badge": "CONFIRMED", "graphic": "airout_line", "img": None,
     "headline": "STOCKS ROUT:\nNASDAQ -2.37%", "source": "XTB"},
]

# ALSO items carry their region so the number can be coloured to match
# the map pin of the same region (the standing rule); on the black
# panel the lightened region colours are used.
ALSO = [
    (16, "AMERICAS", "OPENAI REVENUE STALLS", "WSJ"),
    (17, "AMERICAS", "NASDAQ SLUMPS 2.37%", "XINHUA"),
    (18, "OCEANIA", "WOOLWORTHS BREACH, 14M HIT", "WOOLWORTHS"),
    (19, "AMERICAS", "MACHINE CAPTIONS 645 IMAGES", "PHYS.ORG"),
    (20, "AFRICA", "RAJOELINA WARRANT ISSUED", "REUTERS"),
    (21, "AFRICA", "TUNISIA BOAT SINKS, 23 DEAD", "REUTERS"),
    (22, "AFRICA", "COETZEE SETS 50M BACK RECORD", "SWIM SA"),
    (23, "AFRICA", "MOZAMBIQUE DEBT RELIEF NEAR", "REUTERS"),
    (24, "MIDDLE EAST", "F-16 DOWN NEAR HORMUZ", "WSJ"),
    (25, "MIDDLE EAST", "UN URGES GAZA AID ACCESS", "AL JAZEERA"),
    (26, "EUROPE", "UKRAINE HITS ARMS PLANTS", "REUTERS"),
    (27, "EUROPE", "ESTONIA VOWS BALTIC CLOSURE", "DEFENCE24"),
    (28, "EUROPE", "5 DIE AT RUSSIAN NUCLEAR SITE", "AP"),
    (29, "EUROPE", "EU ACCUSES META OVER SCAM ADS", "SCMP"),
    (30, "ASIA", "NORTH KOREA SUB NEARLY DONE", "WAR ZONE"),
    (31, "ASIA", "SOFTBANK SHARES FALL 7%", "WSJ"),
    (32, "AMERICAS", "LATAM URGES UN TO PICK CHIEF", "REUTERS"),
    (33, "OCEANIA", "NZ GIVES $20M FOR DROUGHT", "RNZ"),
    (34, "AMERICAS", "MILEI TAKES MERCOSUR CHAIR", "REUTERS"),
    (35, "MIDDLE EAST", "NETANYAHU BACKS OCT 7 INQUIRY", "REPORTS"),
    (36, "MIDDLE EAST", "GAZA CAMPS DECLARED DISASTER ZONES", "REPORTS"),
    (37, "AFRICA", "KENYA'S FIRST OIL REACHES MOMBASA", "REUTERS"),
    (38, "AMERICAS", "META AXES 1.8M SEXTORTION ACCOUNTS", "META"),
    (39, "ASIA", "SARA DUTERTE TAKES THE STAND", "ASIATODAY"),
    (40, "EUROPE", "ITALY STRIKE GROUNDS 256 FLIGHTS", "AIRHELP"),
    (41, "AMERICAS", "UTAH 34, TEXAS TECH 33", "AP"),
    (42, "AFRICA", "IGUANA PROTEIN SLASHES DENGUE", "PHYS.ORG"),
]

REGION_COUNTS = [
    ("EUROPE", 7), ("MIDDLE EAST", 6), ("ASIA", 7),
    ("AFRICA", 6), ("AMERICAS", 13), ("OCEANIA", 3),
]

DATE_CHECK_1 = "DATE CHECK: EVERY STORY IS FROM FRIDAY, 4 DECEMBER 2026."
DATE_CHECK_2 = ("EXCLUDED AS DEC 3: SINGAPORE SILO BLAST \u00b7 CARNEY "
                "CLIMATE U-TURN \u00b7 UK REACTOR PLAN \u00b7 KYIV'S 13 "
                "DIED DEC 2-3 (MOURNING WAS DEC 4) \u00b7 IRAN'S 1 DEC "
                "CLAIM (US CALLED IT FALSE)")
FOOTER = "FRIDAY 4 DECEMBER 2026 \u00b7 ONE PAGE, ONE DAY"

# ---------------------------------------------------------------------- map
# Pin for each pictured story (1..15), as (lon, lat). Slight offsets keep
# the crowded US east coast and Korea pins from sitting on each other.
PINS_LL = {
    1: (30.5, 50.4),    # Kyiv
    2: (138.9, -4.0),   # Papua / Wamena
    3: (56.5, 26.5),    # Strait of Hormuz
    4: (-77.0, 38.9),   # Washington DC (US jobs)
    5: (-122.0, 37.4),  # Santa Clara (Nvidia)
    6: (-74.0, 40.7),   # New York (Bitcoin)
    7: (77.2, 28.6),    # New Delhi (India rate)
    8: (-112.0, 33.4),  # Phoenix (TSMC)
    9: (151.2, -33.9),  # Sydney
    10: (126.9, 37.5),  # Seoul (Yoon)
    11: (-76.9, 39.0),  # Greenbelt MD (Bolton)
    12: (6.1, 46.2),    # Geneva (chess)
    13: (46.7, 24.7),   # Riyadh (Saudi intercept)
    14: (124.4, 40.1),  # China/NK border (Kim train)
    15: (-73.5, 40.9),  # New York (stocks rout)
}
# manual nudge (dx, dy in map pixels at the 420x155 scale; scaled up
# to the v6 map size at draw time)
PIN_NUDGE = {4: (-10, -8), 5: (-8, -6), 6: (14, 8), 8: (-2, 8),
             11: (-2, 10), 15: (14, -12), 3: (0, 10), 13: (0, -10),
             10: (10, 8), 14: (-10, -8)}
# region of each pictured story, for the pin colour
PIN_REGION = {1: "EUROPE", 2: "ASIA", 3: "MIDDLE EAST", 4: "AMERICAS",
              5: "AMERICAS", 6: "AMERICAS", 7: "ASIA", 8: "AMERICAS",
              9: "OCEANIA", 10: "ASIA", 11: "AMERICAS", 12: "EUROPE",
              13: "MIDDLE EAST", 14: "ASIA", 15: "AMERICAS"}

MAP_W, MAP_H = 440, 185


def load_land():
    """Land polygons from the Natural Earth 110m geojson, as lists of
    (lon, lat) rings. Rings entirely below lat -58 (Antarctica) are
    dropped: the map box ends at -60 and the white south polar cap
    would otherwise paint a band along the bottom edge."""
    with open(os.path.join(BASE, "land-110m.geojson")) as fh:
        data = json.load(fh)
    rings = []
    for feat in data["features"]:
        geom = feat["geometry"]
        polys = []
        if geom["type"] == "Polygon":
            polys = [geom["coordinates"]]
        elif geom["type"] == "MultiPolygon":
            polys = geom["coordinates"]
        for poly in polys:
            for ring in poly:
                pts = [(float(lon), float(lat)) for lon, lat in ring]
                if pts and max(lat for _, lat in pts) >= -58.0:
                    rings.append(pts)
    return rings


LAND_RINGS = load_land()


def project(lon, lat, x0, y0):
    """Equirectangular: lon -180..180 across MAP_W, lat 90..-60 down
    MAP_H, offset to the map box origin (x0, y0)."""
    x = x0 + (lon + 180.0) / 360.0 * MAP_W
    y = y0 + (90.0 - lat) / 150.0 * MAP_H
    return (x, y)


# ------------------------------------------------------------------ helpers
def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_text(draw, text, role, start_size, max_w, min_size=8):
    """Largest size at which a single line of text fits max_w."""
    size = start_size
    while size > min_size:
        fnt = font(role, size)
        if draw.textlength(text, font=fnt) <= max_w:
            return fnt, size
        size -= 1
    return font(role, min_size), min_size


def cover(img, tw, th):
    """Scale an image to cover a tw x th box, then centre-crop."""
    iw, ih = img.size
    if iw == tw and ih == th:
        return img
    scale = max(tw / iw, th / ih)
    nw, nh = int(round(iw * scale)), int(round(ih * scale))
    img = img.resize((nw, nh), Image.LANCZOS)
    x = (nw - tw) // 2
    y = (nh - th) // 2
    return img.crop((x, y, x + tw, y + th))


def load_asset(name):
    return Image.open(os.path.join(ASSET_DIR, name)).convert("RGB")


def pill(draw, x, y, text, fnt, fill):
    """Small pill badge with white text; top-left at (x, y). Returns
    the pill width."""
    w = int(draw.textlength(text, font=fnt)) + 10
    h = fnt.size + 6
    draw.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=fill)
    draw.text((x + 5, y + 3), text, font=fnt, fill=WHITE)
    return w


def num_badge(draw, cx, cy, num, r, fill):
    """Numbered circle badge centred at (cx, cy): region colour, white
    ring, white bold number."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill,
                 outline=WHITE, width=2)
    fnt = font("sans_bold", 12 if num < 10 else 11)
    s = str(num)
    w = draw.textlength(s, font=fnt)
    bb = draw.textbbox((0, 0), s, font=fnt)
    draw.text((cx - w / 2, cy - (bb[3] - bb[1]) / 2 - bb[1]),
              s, font=fnt, fill=WHITE)


def center_text(draw, cx, y, text, fnt, fill):
    """Draw text centred on cx at y; returns its width."""
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)
    return w


def shared_headline_size(draw, items, role, start, max_w, min_size):
    """Largest size at which every item's pre-broken headline fits in
    2 lines of max_w. Keeps all cards in a row typographically even."""
    size = start
    while size > min_size:
        fnt = font(role, size)
        ok = True
        for it in items:
            for ln in it["headline"].split("\n"):
                if draw.textlength(ln, font=fnt) > max_w:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            return size
        size -= 1
    return min_size

# ------------------------------------------------------- data graphics
# Every picture strip on the poster is a data graphic drawn here in
# code, except the Saudi intercept (medium 13), which keeps its flat
# scene illustration because no number fits that story. Panels are
# dark navy; the number is the message and the shape encodes it.

def panel(draw, x, y, w, h):
    """Dark navy picture panel with a thin ink outline."""
    draw.rectangle([x, y, x + w, y + h], fill=NAVY, outline=INK, width=1)


def g_candles(draw, x, y, w, h):
    """Hero 1, Kyiv: 13 gold candles, one for each life mourned."""
    panel(draw, x, y, w, h)
    cap = "EACH CANDLE IS ONE LIFE LOST"
    fnt = font("sans_bold", 9)
    center_text(draw, x + w // 2, y + 6, cap, fnt, GOLD)
    base = y + h - 12
    pitch = (w - 44) // 13
    for i in range(13):
        cx = x + 22 + i * pitch + pitch // 2
        # wick
        draw.line([cx, base - 38, cx, base - 30], fill=GOLD, width=1)
        # flame
        draw.ellipse([cx - 4, base - 48, cx + 4, base - 38],
                     fill=(240, 120, 40))
        # body
        draw.rectangle([cx - 5, base - 30, cx + 5, base], fill=GOLD)
    draw.line([x + 14, base + 2, x + w - 14, base + 2], fill=GOLD,
              width=2)


def g_papua_bars(draw, x, y, w, h):
    """Hero 2, Papua: dead by place, Papua only, from the police
    briefing (Wamena 39 + rest of Papua 23 = 62, the headline
    total). Kendari's 2 deaths are in Sulawesi, not Papua, so they
    are not a bar here — only a footnote with the national total."""
    panel(draw, x, y, w, h)
    rows = [("WAMENA", 39, (216, 69, 69)),
            ("OTHER PAPUA", 23, GOLD)]
    lab_fnt = font("sans_bold", 10)
    val_fnt = font("sans_bold", 10)
    bar_x = x + 108
    max_bar = 150
    for i, (label, val, col) in enumerate(rows):
        ry = y + 16 + i * 24
        # labels start right of the hero number badge (which covers
        # x+3..x+23 at the top-left corner)
        draw.text((x + 28, ry), label, font=lab_fnt, fill=WHITE)
        blen = max(8, int(round(val / 39.0 * max_bar)))
        draw.rectangle([bar_x, ry, bar_x + blen, ry + 12], fill=col)
        draw.text((bar_x + blen + 5, ry), str(val), font=val_fnt,
                  fill=WHITE)
    # footnote: the national total (64) includes 2 deaths in
    # Kendari, Sulawesi — outside Papua, hence not a bar above.
    note_fnt = font("sans", 9)
    draw.text((x + 28, y + 66),
              "NATIONAL TOTAL 64 INCL. KENDARI 2 (SULAWESI)",
              font=note_fnt, fill=(180, 180, 180))


def g_hormuz_ships(draw, x, y, w, h):
    """Hero 3, Hormuz: 3 tankers hit mines (red, burning), 2 turned
    back (grey). IRNA: 3 hit, 2 more turned back."""
    panel(draw, x, y, w, h)
    sea_y = y + 52
    draw.line([x + 8, sea_y, x + w - 8, sea_y], fill=GOLD, width=1)
    pitch = 58
    for i in range(5):
        sx = x + 16 + i * pitch
        hit = i < 3
        col = (216, 69, 69) if hit else (154, 154, 154)
        # hull: trapezoid
        draw.polygon([(sx, sea_y - 8), (sx + 46, sea_y - 8),
                      (sx + 40, sea_y), (sx + 6, sea_y)], fill=col)
        # superstructure + funnel
        draw.rectangle([sx + 26, sea_y - 20, sx + 38, sea_y - 8],
                       fill=col)
        draw.rectangle([sx + 12, sea_y - 16, sx + 18, sea_y - 8],
                       fill=col)
        if hit:
            # flame above the funnel
            draw.polygon([(sx + 12, sea_y - 18), (sx + 15, sea_y - 30),
                          (sx + 18, sea_y - 18)], fill=(240, 120, 40))
    # mines under the sea line
    for mx in (x + 96, x + 212):
        draw.ellipse([mx - 4, sea_y + 6, mx + 4, sea_y + 14],
                     fill=(60, 60, 60), outline=WHITE, width=1)
        draw.line([mx - 7, sea_y + 10, mx + 7, sea_y + 10], fill=WHITE,
                  width=1)
        draw.line([mx, sea_y + 3, mx, sea_y + 17], fill=WHITE, width=1)
    lab_fnt = font("sans_bold", 10)
    draw.text((x + 8, y + h - 14), "3 HIT MINES", font=lab_fnt,
              fill=(232, 120, 120))
    rt = "2 TURNED BACK"
    draw.text((x + w - 8 - draw.textlength(rt, font=lab_fnt), y + h - 14),
              rt, font=lab_fnt, fill=(180, 180, 180))


def g_jobs_bars(draw, x, y, w, h):
    """Medium 4: payrolls, expected +90,000 vs actual -6,000."""
    panel(draw, x, y, w, h)
    lab_fnt = font("sans_bold", 8)
    val_fnt = font("sans_bold", 8)
    rows = [("EXP", 90, (154, 154, 154), "+90K"),
            ("ACT", 6, (216, 69, 69), "-6K")]
    for i, (label, val, col, vtext) in enumerate(rows):
        ry = y + 8 + i * 18
        draw.text((x + 6, ry), label, font=lab_fnt, fill=WHITE)
        blen = max(8, int(round(val / 90.0 * 78)))
        draw.rectangle([x + 30, ry, x + 30 + blen, ry + 10], fill=col)
        draw.text((x + 33 + blen, ry), vtext, font=val_fnt, fill=WHITE)


def g_line_chart(draw, x, y, w, h, points, color, width=2):
    """Polyline through (dx, dy) points relative to the panel."""
    pts = [(x + px, y + py) for px, py in points]
    draw.line(pts, fill=color, width=width, joint="curve")
    draw.ellipse([pts[-1][0] - 3, pts[-1][1] - 3,
                  pts[-1][0] + 3, pts[-1][1] + 3], fill=color)


def g_nvidia_line(draw, x, y, w, h):
    """Medium 5: Nvidia shares fall 7.8% to $138.81."""
    panel(draw, x, y, w, h)
    g_line_chart(draw, x, y, w, h,
                 [(6, 8), (44, 14), (82, 20), (120, 28), (156, 38)],
                 (216, 69, 69))
    lab = "-7.8%"
    fnt = font("sans_bold", 10)
    draw.text((x + w - 8 - draw.textlength(lab, font=fnt), y + 4), lab,
              font=fnt, fill=WHITE)


def g_bitcoin_line(draw, x, y, w, h):
    """Medium 6: Bitcoin from the ~$126,000 October peak to the
    ~$48,900 intraday low, first sub-$50,000 since Aug 2024."""
    panel(draw, x, y, w, h)
    g_line_chart(draw, x, y, w, h,
                 [(6, 6), (50, 16), (90, 24), (130, 32), (156, 40)],
                 GOLD)
    fnt = font("sans_bold", 8)
    draw.text((x + w - 8 - draw.textlength("$126K", font=fnt), y + 3),
              "$126K", font=fnt, fill=WHITE)
    draw.text((x + 6, y + h - 12), "$48.9K", font=fnt, fill=WHITE)


def g_india_seal(draw, x, y, w, h):
    """Medium 7: the RBI rate as a red seal -- 6.00%, +50bp, the
    steepest single hike in four years."""
    panel(draw, x, y, w, h)
    pw, ph = 96, 26
    px, py = x + (w - pw) // 2, y + 5
    draw.rounded_rectangle([px, py, px + pw, py + ph], radius=13,
                           fill=DARKRED, outline=GOLD, width=2)
    fnt = font("serif_bold", 16)
    center_text(draw, x + w // 2, py + 4, "6.00%", fnt, WHITE)
    fnt2 = font("sans_bold", 8)
    center_text(draw, x + w // 2, y + 33, "+50 BP", fnt2, GOLD)


def g_tsmc_bars(draw, x, y, w, h):
    """Medium 8: $100bn for this Phoenix fab vs the $265bn total
    programme (Trump touted $100bn; TSMC clarified $265bn total)."""
    panel(draw, x, y, w, h)
    lab_fnt = font("sans_bold", 8)
    val_fnt = font("sans_bold", 8)
    rows = [("FAB", 100, GOLD, "$100BN"),
            ("TOTAL", 265, (154, 154, 154), "$265BN")]
    for i, (label, val, col, vtext) in enumerate(rows):
        ry = y + 8 + i * 18
        draw.text((x + 6, ry), label, font=lab_fnt, fill=WHITE)
        blen = max(8, int(round(val / 265.0 * 78)))
        draw.rectangle([x + 42, ry, x + 42 + blen, ry + 10], fill=col)
        draw.text((x + 45 + blen, ry), vtext, font=val_fnt, fill=WHITE)


def g_sydney_thermo(draw, x, y, w, h):
    """Medium 9: Sydney Airport 41.7C, hottest December day since
    2005 (BOM)."""
    panel(draw, x, y, w, h)
    # tube + bulb, mercury filled to ~85%
    draw.rounded_rectangle([x + 16, y + 4, x + 28, y + 34], radius=6,
                           outline=WHITE, width=2)
    draw.ellipse([x + 15, y + 31, x + 29, y + 41], fill=(216, 69, 69),
                 outline=WHITE, width=2)
    draw.rectangle([x + 19, y + 9, x + 25, y + 34], fill=(216, 69, 69))
    fnt = font("serif_bold", 18)
    draw.text((x + 38, y + 11), "41.7\u00b0", font=fnt, fill=WHITE)


def g_yoon_bars(draw, x, y, w, h):
    """Medium 10: Seoul High Court cuts Yoon's sentence 30 -> 23
    years (drone case; Kim Yong-hyun also 30 -> 23)."""
    panel(draw, x, y, w, h)
    lab_fnt = font("sans_bold", 8)
    val_fnt = font("sans_bold", 9)
    rows = [("WAS", 30, (154, 154, 154), "30 YRS"),
            ("NOW", 23, GOLD, "23 YRS")]
    for i, (label, val, col, vtext) in enumerate(rows):
        ry = y + 8 + i * 18
        draw.text((x + 6, ry), label, font=lab_fnt, fill=WHITE)
        blen = max(8, int(round(val / 30.0 * 76)))
        draw.rectangle([x + 36, ry, x + 36 + blen, ry + 10], fill=col)
        draw.text((x + 39 + blen, ry), vtext, font=val_fnt, fill=WHITE)


def g_bolton_big(draw, x, y, w, h):
    """Medium 11: 6 months in jail, $2.25m fine, pension seized."""
    panel(draw, x, y, w, h)
    fnt_big = font("serif_bold", 26)
    fnt_mid = font("serif_bold", 13)
    w1 = draw.textlength("6", font=fnt_big)
    w2 = draw.textlength(" MONTHS", font=fnt_mid)
    sx = x + (w - int(w1 + w2)) // 2
    draw.text((sx, y + 3), "6", font=fnt_big, fill=WHITE)
    draw.text((sx + w1, y + 11), " MONTHS", font=fnt_mid, fill=WHITE)
    fnt2 = font("sans_bold", 9)
    center_text(draw, x + w // 2, y + 30, "$2.25M FINE", fnt2, GOLD)


def g_chess_score(draw, x, y, w, h):
    """Medium 12: world championship after game 9 -- Sindarov 5.5,
    Gukesh 3.5. Stacked bar of the 9 games' points."""
    panel(draw, x, y, w, h)
    fnt = font("sans_bold", 8)
    center_text(draw, x + w // 2, y + 1, "AFTER 9 GAMES", fnt, WHITE)
    bx, by, bw, bh = x + 12, y + 12, 139, 16
    s_w = int(round(5.5 / 9.0 * bw))
    draw.rectangle([bx, by, bx + s_w, by + bh], fill=WHITE)
    draw.rectangle([bx + s_w, by, bx + bw, by + bh], fill=GOLD)
    fnt_n = font("sans_bold", 10)
    center_text(draw, bx + s_w // 2, by + 2, "5.5", fnt_n, INK)
    center_text(draw, bx + s_w + (bw - s_w) // 2, by + 2, "3.5", fnt_n,
                INK)
    draw.text((bx, by + bh + 2), "SINDAROV", font=fnt, fill=WHITE)
    rt = "GUKESH"
    draw.text((bx + bw - draw.textlength(rt, font=fnt), by + bh + 2),
              rt, font=fnt, fill=GOLD)


def g_kim_big(draw, x, y, w, h):
    """Medium 14: first state visit to China by a North Korean
    leader in 40+ years."""
    panel(draw, x, y, w, h)
    fnt_big = font("serif_bold", 26)
    fnt_mid = font("serif_bold", 13)
    w1 = draw.textlength("40+", font=fnt_big)
    w2 = draw.textlength(" YEARS", font=fnt_mid)
    sx = x + (w - int(w1 + w2)) // 2
    draw.text((sx, y + 3), "40+", font=fnt_big, fill=GOLD)
    draw.text((sx + w1, y + 11), " YEARS", font=fnt_mid, fill=WHITE)
    fnt2 = font("sans", 8)
    center_text(draw, x + w // 2, y + 30, "SINCE LAST STATE VISIT",
                fnt2, WHITE)


def g_airout_line(draw, x, y, w, h):
    """Medium 15: the AI-stock rout -- KOSPI -5.01% (5-minute sidecar
    halt), Nasdaq -2.37%."""
    panel(draw, x, y, w, h)
    fnt = font("sans_bold", 8)
    draw.text((x + 6, y + 3), "KOSPI -5.01%", font=fnt, fill=WHITE)
    rt = "NASDAQ -2.37%"
    draw.text((x + w - 6 - draw.textlength(rt, font=fnt), y + 3), rt,
              font=fnt, fill=WHITE)
    g_line_chart(draw, x, y, w, h,
                 [(8, 16), (48, 22), (88, 26), (126, 33), (155, 40)],
                 (216, 69, 69))


HERO_GRAPHICS = {
    "candles": g_candles,
    "papua_bars": g_papua_bars,
    "hormuz_ships": g_hormuz_ships,
}
MED_GRAPHICS = {
    "jobs_bars": g_jobs_bars,
    "nvidia_line": g_nvidia_line,
    "bitcoin_line": g_bitcoin_line,
    "india_seal": g_india_seal,
    "tsmc_bars": g_tsmc_bars,
    "sydney_thermo": g_sydney_thermo,
    "yoon_bars": g_yoon_bars,
    "bolton_big": g_bolton_big,
    "chess_score": g_chess_score,
    "kim_big": g_kim_big,
    "airout_line": g_airout_line,
}


def draw_picture(im, draw, x, y, w, h, card):
    """Draw the card's picture strip: a code-drawn data graphic, or
    the one kept scene illustration (Saudi)."""
    if card["graphic"] == "scene":
        img_c = cover(load_asset(card["img"]), w, h).convert("RGB")
        im.paste(img_c, (x, y))
        draw.rectangle([x, y, x + w, y + h], outline=INK, width=1)
        return
    if w == HERO_W:
        HERO_GRAPHICS[card["graphic"]](draw, x, y, w, h)
    else:
        MED_GRAPHICS[card["graphic"]](draw, x, y, w, h)
    draw.rectangle([x, y, x + w, y + h], outline=INK, width=1)

# ------------------------------------------------------------------ layout
MX = 10                    # outer margin
CW = W - 2 * MX            # 1004 content width
HERO_W = 330
HERO_IMG_H = 92
MED_W = 163
MED_IMG_H = 44
MED_GAP = 5                # x = 10, 178, 346, 514, 682, 850
MASTHEAD_H = 110


def draw_masthead(draw):
    """Dark navy full-bleed bar: gold masthead name + story counts on
    top, huge white serif date, headline ticker below. Returns the
    bottom y (below the gold rule)."""
    draw.rectangle([0, 0, W, MASTHEAD_H], fill=NAVY)
    name_fnt = font("serif_bold", 16)
    draw.text((14, 10), MASTHEAD_NAME, font=name_fnt, fill=GOLD)
    right_fnt = font("sans_bold", 11)
    rw = draw.textlength(MASTHEAD_RIGHT, font=right_fnt)
    draw.text((W - 14 - rw, 12), MASTHEAD_RIGHT, font=right_fnt,
              fill=WHITE)
    date_fnt, _ = fit_text(draw, DATE_LINE, "serif_bold", 56, 900,
                           min_size=40)
    bb = draw.textbbox((W // 2, 34), DATE_LINE, font=date_fnt,
                       anchor="ma")
    draw.text((W // 2, 34), DATE_LINE, font=date_fnt, fill=WHITE,
              anchor="ma")
    tick_fnt, _ = fit_text(draw, TICKER, "sans_bold", 12, 996,
                           min_size=9)
    tw = draw.textlength(TICKER, font=tick_fnt)
    draw.text((W // 2 - tw / 2, 90), TICKER, font=tick_fnt, fill=GOLD)
    draw.rectangle([0, MASTHEAD_H, W, MASTHEAD_H + 2], fill=GOLD)
    return MASTHEAD_H + 2


def draw_numbers(draw, y):
    cell = CW // 6
    num_fnt = font("serif_bold", 26)
    lab_fnt = font("sans_bold", 10)
    bottom = y
    for i, (val, lab) in enumerate(NUMBERS):
        cx = MX + cell * i + cell // 2
        bb = draw.textbbox((cx, y), val, font=num_fnt, anchor="ma")
        draw.text((cx, y), val, font=num_fnt, fill=RED, anchor="ma")
        ly = bb[3] + 3
        bb2 = draw.textbbox((cx, ly), lab, font=lab_fnt, anchor="ma")
        draw.text((cx, ly), lab, font=lab_fnt, fill=INK, anchor="ma")
        bottom = max(bottom, bb2[3])
        if i:
            draw.line([MX + cell * i, y + 2, MX + cell * i, y + 26],
                      fill=GREY, width=1)
    return bottom


def draw_timeline(draw, y):
    h = 19
    draw.rectangle([MX, y, MX + CW, y + h], fill=NAVY_BAR)
    fnt = font("sans_bold", 11)
    x = MX + 8
    draw.text((x, y + 4), "UTC", font=fnt, fill=GOLD)
    x += draw.textlength("UTC", font=fnt) + 10
    for t, label in TIMELINE:
        draw.text((x, y + 4), t, font=fnt, fill=GOLD)
        x += draw.textlength(t, font=fnt) + 5
        draw.text((x, y + 4), label, font=fnt, fill=WHITE)
        x += draw.textlength(label, font=fnt) + 5
        if (t, label) != TIMELINE[-1]:
            draw.text((x, y + 4), "\u00b7", font=fnt, fill=GOLD)
            x += draw.textlength("\u00b7", font=fnt) + 5
    return y + h


def draw_hero(im, draw, x, y, hero, hl_size):
    """One hero card: data-graphic panel + region/place + headline +
    dek + WHY IT MATTERS + source/badge. Returns the bottom y."""
    draw_picture(im, draw, x, y, HERO_W, HERO_IMG_H, hero)
    # number badge overlapping the panel top-left corner
    num_badge(draw, x + 13, y + 13, hero["num"], 10, RED)
    # region + topic (left, region colour) and place (right, ink)
    ty = y + HERO_IMG_H + 6
    rl_fnt = font("sans_bold", 11)
    rc = REGION_COLOR[hero["region"]]
    draw.text((x + 2, ty), hero["region"] + " \u00b7 " + hero["topic"],
              font=rl_fnt, fill=rc)
    pw = draw.textlength(hero["place"], font=rl_fnt)
    draw.text((x + HERO_W - 2 - pw, ty), hero["place"], font=rl_fnt,
              fill=INK)
    # headline: shared size across heroes, pre-broken lines
    hy = ty + 15
    fnt = font("serif_bold", hl_size)
    for ln in hero["headline"].split("\n"):
        draw.text((x + 2, hy), ln, font=fnt, fill=INK)
        hy += hl_size + 4
    # dek: serif italic, one line
    dy = hy + 3
    dek_fnt = font("serif_italic", 14)
    draw.text((x + 2, dy), hero["dek"], font=dek_fnt, fill=INK)
    # WHY IT MATTERS: dark-red sans bold, one fitted line
    wy = dy + 17
    why_fnt, _ = fit_text(draw, hero["why"], "sans_bold", 10,
                          HERO_W - 4, min_size=8)
    draw.text((x + 2, wy), hero["why"], font=why_fnt, fill=DARKRED)
    # source (left) + status badge (right)
    sy = wy + 14
    src_fnt = font("sans", 10)
    draw.text((x + 2, sy), hero["source"], font=src_fnt, fill=GREY)
    bcol = BADGE_COLOR[hero["badge"]]
    bfnt = font("sans_bold", 10)
    bw = int(draw.textlength(hero["badge"], font=bfnt)) + 10
    pill(draw, x + HERO_W - 2 - bw, sy - 1, hero["badge"], bfnt, bcol)
    return sy + 13


def draw_medium(im, draw, x, y, med, hl_size):
    """One medium card (data graphic + numbered region line +
    headline + source/badge). The story number rides in the region
    line ("4 \u00b7 AMERICAS \u00b7 ECONOMY") so the picture strip stays
    clean for its data graphic; the tier badge rides on the source
    line, like the heroes. Returns the bottom y."""
    draw_picture(im, draw, x, y, MED_W, MED_IMG_H, med)
    ty = y + MED_IMG_H + 4
    rl_fnt, _ = fit_text(
        draw, "%d \u00b7 %s \u00b7 %s" % (med["num"], med["region"],
                                        med["topic"]),
        "sans_bold", 10, MED_W - 4, min_size=9)
    rc = REGION_COLOR[med["region"]]
    draw.text((x + 2, ty),
              "%d \u00b7 %s \u00b7 %s" % (med["num"], med["region"],
                                        med["topic"]),
              font=rl_fnt, fill=rc)
    hy = ty + 13
    fnt = font("serif_bold", hl_size)
    for ln in med["headline"].split("\n"):
        draw.text((x + 2, hy), ln, font=fnt, fill=INK)
        hy += hl_size + 3
    sy = hy + 2
    draw.text((x + 2, sy), med["source"], font=font("sans", 10),
              fill=GREY)
    bcol = BADGE_COLOR[med["badge"]]
    bfnt = font("sans_bold", 9)
    bw = int(draw.textlength(med["badge"], font=bfnt)) + 10
    pill(draw, x + MED_W - 2 - bw, sy - 1, med["badge"], bfnt, bcol)
    return sy + 8


def draw_map(draw, x, y):
    """Map title + box + land + region-coloured numbered pins +
    region-count legend. Returns the bottom y."""
    title_fnt = font("serif_bold", 19)
    draw.text((x, y), "WHERE IT HAPPENED", font=title_fnt, fill=INK)
    my = y + 22
    draw.rectangle([x, my, x + MAP_W, my + MAP_H], fill=MAPSEA,
                   outline=INK, width=1)
    for ring in LAND_RINGS:
        pts = [project(lon, lat, x, my) for lon, lat in ring]
        draw.polygon(pts, fill=MAPLAND)
    # pins: large numbered circles, coloured by story region
    sx = MAP_W / 420.0
    sy = MAP_H / 155.0
    for num in range(1, 16):
        lon, lat = PINS_LL[num]
        px, py = project(lon, lat, x, my)
        dx, dy = PIN_NUDGE.get(num, (0, 0))
        cx = int(round(px)) + int(round(dx * sx))
        cy = int(round(py)) + int(round(dy * sy))
        num_badge(draw, cx, cy, num, 9, REGION_COLOR[PIN_REGION[num]])
    # region counts under the map
    cy = my + MAP_H + 6
    rx = x
    lab_fnt = font("sans", 10)
    for name, count in REGION_COUNTS:
        draw.rectangle([rx, cy + 1, rx + 8, cy + 9],
                       fill=REGION_COLOR[name])
        label = name + " " + str(count)
        draw.text((rx + 11, cy), label, font=lab_fnt, fill=INK)
        rx += int(draw.textlength(label, font=lab_fnt)) + 11 + 12
    return cy + 12


def draw_also(draw, x, y, w, h):
    """ALSO list on a black panel: two columns, numbers in the
    lightened region colour to match the map pins, titles white,
    sources grey. The panel height h is set by the caller so it
    matches the map side."""
    draw.rectangle([x, y, x + w, y + h], fill=BLACKPANEL)
    title_fnt = font("serif_bold", 17)
    draw.text((x + 10, y + 7), "ALSO ON FRIDAY 4 DECEMBER 2026",
              font=title_fnt, fill=WHITE)
    col_w = (w - 20 - 12) // 2
    ly = y + 32
    for idx, (num, region, title, src) in enumerate(ALSO):
        col = 0 if idx < 14 else 1
        row = idx if idx < 14 else idx - 14
        ix = x + 10 + col * (col_w + 12)
        iy = ly + row * 14
        fnt, size = fit_text(
            draw, "%d %s \u2014 %s" % (num, title, src),
            "sans_bold", 10, col_w, min_size=8)
        num_s = str(num)
        draw.text((ix, iy), num_s, font=fnt,
                  fill=REGION_LIGHT[region])
        nx = ix + draw.textlength(num_s, font=fnt) + 3
        draw.text((nx, iy), title, font=fnt, fill=WHITE)
        tx = nx + draw.textlength(title, font=fnt) + 4
        draw.text((tx, iy), "\u2014 " + src, font=font("sans", size),
                  fill=ALSO_GREY)
    return y + h


def draw_legend(draw, y):
    """Four-tier credibility legend, one centred line: coloured dot
    + tier name + definition. Returns the bottom y."""
    name_fnt = font("sans_bold", 11)
    desc_fnt = font("sans", 10)
    parts = []
    total = 0
    for name, desc in LEGEND:
        nw = int(draw.textlength(name, font=name_fnt))
        dw = int(draw.textlength("\u2014 " + desc, font=desc_fnt))
        parts.append((name, desc, nw, dw))
        total += 8 + 4 + nw + 4 + dw + 26
    total -= 26
    x = MX + (CW - total) // 2
    for name, desc, nw, dw in parts:
        draw.ellipse([x, y + 2, x + 8, y + 10],
                     fill=BADGE_COLOR[name])
        x += 12
        draw.text((x, y), name, font=name_fnt, fill=INK)
        x += nw + 4
        draw.text((x, y), "\u2014 " + desc, font=desc_fnt, fill=GREY)
        x += dw + 26
    return y + 14


def draw_date_check(draw, y):
    """Prominent red DATE CHECK box, two lines: the guarantee and the
    excluded Dec-3 items with their date annotations."""
    h = 40
    draw.rectangle([MX, y, MX + CW, y + h], fill=DARKRED)
    f1 = font("sans_bold", 11)
    draw.text((MX + 8, y + 5), DATE_CHECK_1, font=f1, fill=WHITE)
    f2, _ = fit_text(draw, DATE_CHECK_2, "sans", 10, CW - 16,
                     min_size=8)
    draw.text((MX + 8, y + 22), DATE_CHECK_2, font=f2, fill=WHITE)
    return y + h

# ------------------------------------------------------------------ render
def render():
    im = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(im)

    y = draw_masthead(draw)
    y = draw_numbers(draw, y + 6)
    y = draw_timeline(draw, y + 6)
    print("header bottom (timeline):", y)

    hl_hero = shared_headline_size(draw, HEROES, "serif_bold", 27,
                                   HERO_W - 4, 20)
    hl_med = shared_headline_size(draw, MEDIUMS, "serif_bold", 19,
                                  MED_W - 4, 12)
    print("hero headline size:", hl_hero, " medium headline size:",
          hl_med)

    hx = [MX, MX + HERO_W + 7, MX + 2 * (HERO_W + 7)]
    hy = y + 8
    hero_bottom = hy
    for i, hero in enumerate(HEROES):
        b = draw_hero(im, draw, hx[i], hy, hero, hl_hero)
        hero_bottom = max(hero_bottom, b)
    print("heroes:", hy, "->", hero_bottom)

    # MORE OF THE DAY header
    my = hero_bottom + 6
    mh_fnt = font("serif_bold", 19)
    draw.text((MX, my), "MORE OF THE DAY", font=mh_fnt, fill=INK)
    rt = "EVERY PICTURE DATED \u00b7 EVERY STORY SOURCED"
    rt_fnt = font("sans", 10)
    draw.text((W - MX - draw.textlength(rt, font=rt_fnt), my + 5), rt,
              font=rt_fnt, fill=GREY)
    draw.line([MX, my + 22, MX + CW, my + 22], fill=RED, width=2)
    med_y = my + 26

    mx = [MX + i * (MED_W + MED_GAP) for i in range(6)]
    row_y = med_y
    med_bottom = med_y
    for r in range(2):
        row_bottom = row_y
        for c in range(6):
            med = MEDIUMS[r * 6 + c]
            b = draw_medium(im, draw, mx[c], row_y, med, hl_med)
            row_bottom = max(row_bottom, b)
        med_bottom = row_bottom
        row_y = row_bottom + 8
    print("mediums:", med_y, "->", med_bottom)

    # bottom: map (left) + ALSO black panel (right)
    by = med_bottom + 10
    map_bottom = draw_map(draw, MX, by)
    also_x = MX + MAP_W + 12
    also_w = W - MX - also_x
    also_content = 32 + 14 * 14
    also_h = max(map_bottom - by, also_content) + 6
    also_bottom = draw_also(draw, also_x, by, also_w, also_h)
    print("bottom section:", by, "map ->", map_bottom,
          " also ->", also_bottom)
    ly = max(map_bottom, also_bottom) + 10
    leg_bottom = draw_legend(draw, ly)
    dc_bottom = draw_date_check(draw, leg_bottom + 8)
    ft_fnt = font("sans", 10)
    fw = draw.textlength(FOOTER, font=ft_fnt)
    draw.text((W // 2 - fw / 2, dc_bottom + 6), FOOTER, font=ft_fnt,
              fill=GREY)
    print("legend ->", leg_bottom, " date check ->", dc_bottom,
          " footer bottom:", dc_bottom + 6 + 12)
    return im


def main():
    im = render()
    out = os.path.join(BASE, "entry.png")
    im.save(out, optimize=True)
    size = os.path.getsize(out)
    print("wrote %s (%d bytes)" % (out, size))
    if size > 1024 * 1024:
        print("FAIL: over the 1 MiB limit")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
