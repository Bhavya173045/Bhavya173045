"""pixel-profile: animated pixel-art SVGs for a GitHub profile README.

Generates banner.svg, status.svg, divider.svg and footer.svg. Every glyph and
sprite is drawn from rectangles and animated with SMIL, so the images need no
fonts, scripts or external services and render inside GitHub's image proxy.

Usage:
    python pixel_profile.py --config profile.json --out assets
    python pixel_profile.py --title "NEO" --handle neo --stack TS,GO --out assets
"""
import argparse
import json
import os
import random
import sys
from xml.sax.saxutils import escape
OUT = "assets"
DEFAULTS = {
    "title": "THE GHOST",
    "handle": "your-username",
    "tagline": "BUILDING THINGS FOR THE WEB",
    "card_title": "RPG STATUS",
    "player": "PLAYER ONE",
    "fields": [["NAME", "THE GHOST"], ["CLASS", "CODER"], ["BASE", "EARTH"]],
    "stack": ["TS", "JS", "PY"],
    "status": "ONLINE",
    "quest": "BUILDING INTELLIGENT SYSTEMS",
    "footer": "THANKS FOR VISITING *",
    "footer_hint": "PRESS START",
    "theme": "emerald_dusk",

    "character": "ghost",
}

# ---------------------------------------------------------------- palette
INK = "#1b1035"
CARD = "#1c1433"
CARD_LINE = "#3a2b63"
CREAM = "#fff3d6"
PINK = "#ff77a8"
SAKURA = "#ffb7c5"
SAKURA_DARK = "#ff8fab"
LAVENDER = "#c3a6ff"
CYAN = "#7ae7ff"
MINT = "#8cffc1"
PEACH = "#ffb38a"
YELLOW = "#ffe27a"
MUTED = "#8b7fb8"
WINDOW = "#ffd56b"
BUILDING = "#120822"
SKY = ["#120a26", "#170d2e", "#1d1037", "#241340", "#2d174a", "#381b53",
       "#45205c", "#542564", "#662a6b", "#7a3070"]
CLOUD = "#4a2e73"
PANEL = "#241a42"
MOON_LIGHT = "#fff1c1"
MOON_DARK = "#f2d98d"

# Each theme overrides the module-level colours above.
THEMES = {
    "dusk": {},
    "emerald_dusk": {
        # Exact four-colour palette supplied by the user, with soft supporting shades.
        "INK": "#1A3C40",          # overall/background
        "CARD": "#144D53",         # card surface
        "CARD_LINE": "#307672",    # outlines and accents
        "PANEL": "#1A3C40",        # inset panels

        "CREAM": "#E4EDDB",        # readable text
        "PINK": "#307672",
        "SAKURA": "#307672",
        "SAKURA_DARK": "#144D53",

        "LAVENDER": "#E4EDDB",
        "CYAN": "#E4EDDB",
        "MUTED": "#9BBAB0",
        "WINDOW": "#E4EDDB",

        "BUILDING": "#1A3C40",
        "CLOUD": "#307672",
        "MOON_LIGHT": "#E4EDDB",
        "MOON_DARK": "#9BBAB0",

        "MINT": "#307672",
        "PEACH": "#9BBAB0",
        "YELLOW": "#E4EDDB",
        "SKY": [
            "#1A3C40", "#1A3C40", "#193E42", "#184145", "#174347",
            "#16464A", "#15484C", "#144B50", "#144D53", "#144D53",
        ],
    },
    "ocean": {
        "INK": "#06202e", "CARD": "#0b2233", "CARD_LINE": "#1f4d66", "PANEL": "#0f2e44",
        "CREAM": "#e8fbff", "PINK": "#3fd0ff", "SAKURA": "#9ff3ff", "SAKURA_DARK": "#5fd8f0",
        "LAVENDER": "#8fb8ff", "CYAN": "#7affd8", "MUTED": "#6f97ad", "WINDOW": "#ffe9a3",
        "BUILDING": "#04121c", "CLOUD": "#1d4a66", "MOON_LIGHT": "#e8fbff", "MOON_DARK": "#b9dff0",
        "SKY": ["#03101c", "#051726", "#071e31", "#0a263c", "#0d2f48", "#103a55",
                "#134662", "#16536f", "#1a617c", "#1e7089"],
    },
     "forest": {
        "INK": "#0e1f12", "CARD": "#13241a", "CARD_LINE": "#2f5236", "PANEL": "#182e20",
        "CREAM": "#f2ffe6", "PINK": "#9be564", "SAKURA": "#ffd36e", "SAKURA_DARK": "#f0a93c",
        "LAVENDER": "#c8f08f", "CYAN": "#8ff0c8", "MUTED": "#7d9f84", "WINDOW": "#ffd36e",
        "BUILDING": "#08140b", "CLOUD": "#264a30", "MOON_LIGHT": "#f6ffd9", "MOON_DARK": "#d7e8a6",
        "SKY": ["#07120a", "#0a170d", "#0d1d11", "#102315", "#132a19", "#17321e",
                "#1b3a23", "#204329", "#254c2f", "#2b5636"],
    },
    "sunset": {
        "INK": "#2a0f17", "CARD": "#2a1220", "CARD_LINE": "#5c2b3e", "PANEL": "#36172a",
        "CREAM": "#fff1e0", "PINK": "#ff8a5c", "SAKURA": "#ffc27a", "SAKURA_DARK": "#ff9e5c",
        "LAVENDER": "#ffb3c7", "CYAN": "#ffe27a", "MUTED": "#b08a99", "WINDOW": "#ffe27a",
        "BUILDING": "#1a0710", "CLOUD": "#6b2c47", "MOON_LIGHT": "#fff4d6", "MOON_DARK": "#ffd59a",
        "SKY": ["#1c0a24", "#2a0e2c", "#3a1233", "#4c1739", "#601c3d", "#76223f",
                "#8d2a40", "#a5343f", "#bd423d", "#d4533a"],
    },
     "mono": {
        "INK": "#111111", "CARD": "#161616", "CARD_LINE": "#3a3a3a", "PANEL": "#1e1e1e",
        "CREAM": "#f2f2f2", "PINK": "#9a9a9a", "SAKURA": "#d0d0d0", "SAKURA_DARK": "#a8a8a8",
        "LAVENDER": "#c8c8c8", "CYAN": "#e6e6e6", "MUTED": "#8a8a8a", "WINDOW": "#e0e0e0",
        "BUILDING": "#0a0a0a", "CLOUD": "#2e2e2e", "MOON_LIGHT": "#f2f2f2", "MOON_DARK": "#c4c4c4",
        "MINT": "#dcdcdc", "PEACH": "#bdbdbd", "YELLOW": "#efefef",
        "SKY": ["#0b0b0b", "#0f0f0f", "#131313", "#171717", "#1b1b1b", "#202020",
                "#252525", "#2a2a2a", "#303030", "#363636"],
    },
}


def apply_theme(name):
    """Swap the module-level palette for theme `name`."""
    global ACTIVE_THEME
    globals().update(THEMES[name])
    ACTIVE_THEME = name
    globals()["CHIP_COLORS"] = [CYAN, YELLOW, MINT, LAVENDER, PEACH, SAKURA]

# ---------------------------------------------------------------- 5x7 pixel font
FONT = {
    "A": [" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"],
    "B": ["#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "],
    "C": [" ### ", "#   #", "#    ", "#    ", "#    ", "#   #", " ### "],
    "D": ["#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "],
    "E": ["#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"],
    "F": ["#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "],
    "G": [" ### ", "#   #", "#    ", "# ###", "#   #", "#   #", " ####"],
    "H": ["#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"],
    "I": ["#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "#####"],
    "J": ["  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "],
    "K": ["#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"],
    "L": ["#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"],
    "M": ["#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"],
    "N": ["#   #", "##  #", "# # #", "#  ##", "#   #", "#   #", "#   #"],
    "O": [" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "],
    "P": ["#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "],
    "Q": [" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"],
    "R": ["#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"],
    "S": [" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "],
    "T": ["#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "],
    "U": ["#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "],
    "V": ["#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "],
    "W": ["#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"],
    "X": ["#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"],
    "Y": ["#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "],
    "Z": ["#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"],
    "0": [" ### ", "#   #", "#  ##", "# # #", "##  #", "#   #", " ### "],
    "1": ["  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "],
    "2": [" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"],
    "3": ["#####", "   # ", "  #  ", "   # ", "    #", "#   #", " ### "],
    "4": ["   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "],
    "5": ["#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "],
    "6": ["  ## ", " #   ", "#    ", "#### ", "#   #", "#   #", " ### "],
    "7": ["#####", "    #", "   # ", "  #  ", " #   ", " #   ", " #   "],
    "8": [" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "],
    "9": [" ### ", "#   #", "#   #", " ####", "    #", "   # ", " ##  "],
    " ": ["     "] * 7,
    ">": ["#    ", " #   ", "  #  ", "   # ", "  #  ", " #   ", "#    "],
    "_": ["     "] * 6 + ["#####"],
    ".": ["     "] * 5 + [" ##  ", " ##  "],
    ":": ["     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", "     "],
    "/": ["    #", "    #", "   # ", "  #  ", " #   ", "#    ", "#    "],
    "-": ["     ", "     ", "     ", "#####", "     ", "     ", "     "],
    "!": ["  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "],
    "?": [" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "],
    "*": ["     ", " # # ", "#####", "#####", " ### ", "  #  ", "     "],  # heart
    "&": [" ##  ", "#  # ", "# #  ", " #   ", "# # #", "#  # ", " ## #"],
    "(": ["   # ", "  #  ", " #   ", " #   ", " #   ", "  #  ", "   # "],
    ")": [" #   ", "  #  ", "   # ", "   # ", "   # ", "  #  ", " #   "],
    "[": [" ### ", " #   ", " #   ", " #   ", " #   ", " #   ", " ### "],
    "]": [" ### ", "   # ", "   # ", "   # ", "   # ", "   # ", " ### "],
    "<": ["    #", "   # ", "  #  ", " #   ", "  #  ", "   # ", "    #"],
    "+": ["     ", "  #  ", "  #  ", "#####", "  #  ", "  #  ", "     "],
    "=": ["     ", "     ", "#####", "     ", "#####", "     ", "     "],
    ",": ["     "] * 5 + ["  #  ", " #   "],
    "'": ["  #  ", "  #  ", "     ", "     ", "     ", "     ", "     "],
    "#": [" # # ", " # # ", "#####", " # # ", "#####", " # # ", " # # "],
    "@": [" ### ", "#   #", "# ###", "# # #", "# ###", "#    ", " ####"],
    "$": ["  #  ", " ####", "# #  ", " ### ", "  # #", "#### ", "  #  "],
    "%": ["##  #", "##  #", "   # ", "  #  ", " #   ", "#  ##", "#  ##"],
    "|": ["  #  "] * 7,
    "~": ["     ", "     ", " #   ", "# # #", "   # ", "     ", "     "],
    "·": ["     ", "     ", "     ", "  #  ", "     ", "     ", "     "],
}
for ch, rows in FONT.items():
    assert len(rows) == 7 and all(len(r) == 5 for r in rows), ch


def text_width(s, px, gap=1):
    return (len(s) * (5 + gap) - gap) * px


def text_path(s, x, y, px, gap=1):
    """Create SVG path data for pixel text."""
    d = []
    cx = x

    for ch in s.upper():
        for r, row in enumerate(FONT.get(ch, FONT["?"])):
            c = 0

            while c < 5:
                if row[c] == "#":
                    start = c

                    while c < 5 and row[c] == "#":
                        c += 1

                    w = (c - start) * px
                    d.append(
                        f"M{cx + start * px} {y + r * px}"
                        f"h{w}v{px}h{-w}z"
                    )
                else:
                    c += 1

        cx += (5 + gap) * px

    return "".join(d)
# ---------------------------------------------------------------- characters
# O outline, W body, S shade, B blush/cheeks, E eye, H eye highlight
CHARACTERS = {
    "ghost": {
        "rows": [
            ".....OOOOOO.....",
            "...OOWWWWWWOO...",
            "..OWWWWWWWWWWO..",
            ".OWWWWWWWWWWWWO.",
            ".OWWWWWWWWWWWWO.",
            ".OWWWHEWWWHEWWO.",
            ".OWWWEEWWWEEWWO.",
            ".OWBBWWWWWWWBBO.",
            ".OWWWWWWWWWWWWO.",
            ".OWWWWWWWWWWWSO.",
            ".OWWWWWWWWWWWSO.",
            ".OWWWWWWWWWWSSO.",
            ".OWWWWWWWWWWWSO.",
            ".OWWOOOWWOOOWSO.",
            "..OO...OO...OO..",
            "................",
        ],
        "colors": {"O": "#2a1747", "W": "#f4f1ff", "S": "#c9c1f0", "B": "#ff8fab"},
    },
    "cat": {
        "rows": [
            "................",
            "..O..........O..",
            ".OWO........OWO.",
            ".OWWO......OWWO.",
            ".OWWWOOOOOOWWWO.",
            ".OWWWWWWWWWWWWO.",
            ".OWWHEWWWWHEWWO.",
            ".OWWEEWWWWEEWWO.",
            ".OWBBWWOOWWBBWO.",
            ".OWWWWWWWWWWWWO.",
            "..OWWWWWWWWWWO..",
            "..OWWWWWWWWWSO..",
            "..OWSWWWWWWSSO..",
            "..OWWOOWWOOWSO..",
            "...OO..OO..OO...",
            "................",
        ],
        "colors": {"O": "#2b1a12", "W": "#ffcf8a", "S": "#e9a35c", "B": "#ff8fab"},
    },
    "slime": {
        "rows": [
            "................",
            "................",
            "................",
            "......OOOO......",
            "....OOWWWWOO....",
            "...OWWWWWWWWO...",
            "..OWWHWWWWHWWO..",
            "..OWWEWWWWEWWO..",
            ".OWWWEWWWWEWWWO.",
            ".OWBBWWWWWWBBWO.",
            ".OWWWWWOOWWWWWO.",
            "OWWWWWWWWWWWWSSO",
            "OWWWWWWWWWWWSSSO",
            "OSWWWWWWWWWWSSSO",
            ".OOOOOOOOOOOOOO.",
            "................",
        ],
        "colors": {"O": "#123d2b", "W": "#8cffc1", "S": "#4fd39a", "B": "#ff8fab"},
    },
    "robot": {
        "rows": [
            ".......OO.......",
            ".......OO.......",
            "....OOOOOOOO....",
            "...OWWWWWWWWO...",
            "..OWWWWWWWWWWO..",
            "..OWHEWWWWHEWO..",
            "..OWEEWWWWEEWO..",
            "..OWWWWWWWWWWO..",
            "..OWWOOOOOOWWO..",
            "..OWWWWWWWWWSO..",
            "...OOOOOOOOOO...",
            "....OWWWWWWO....",
            "...OWWSWWSWWO...",
            "...OWWWWWWWSO...",
            "....OO....OO....",
            "................",
        ],
        "colors": {"O": "#1b2236", "W": "#c9d3e8", "S": "#8f9bb8", "B": "#7ae7ff"},
    },
}
for _name, _c in CHARACTERS.items():
    assert len(_c["rows"]) == 16 and all(len(r) == 16 for r in _c["rows"]), _name

CHARACTER = "ghost"


def sprite_paths(rows, x, y, px):
    """Create pixel sprite paths grouped by colour key."""
    out = {}

    for r, row in enumerate(rows):
        c = 0

        while c < len(row):
            key = row[c]

            if key == ".":
                c += 1
                continue

            start = c

            while c < len(row) and row[c] == key:
                c += 1

            w = (c - start) * px
            out.setdefault(key, []).append(
                f"M{x + start * px} {y + r * px}h{w}v{px}h{-w}z"
            )

    return {k: "".join(v) for k, v in out.items()}

def mascot(x, y, px, bob=6, blink_dur="4s"):
    """The chosen character, bobbing in pixel steps and blinking."""
    rows = CHARACTERS[CHARACTER]["rows"]
    colors = dict(CHARACTERS[CHARACTER]["colors"])
    if ACTIVE_THEME == "emerald_dusk":
        # Keep the sprite shape, but harmonize its outline/body/shade/blush with the palette.
        colors.update({"O": INK, "W": CREAM, "S": MUTED, "B": CARD_LINE})
    body = [row.replace("E", "W").replace("H", "W") for row in rows]
    eyes_open = ["".join(ch if ch in "EH" else "." for ch in row) for row in rows]
    # Closed eyes: a single line on the lowest eye row, across every eye column.
    eye_rows = [r for r, row in enumerate(rows) if "E" in row]
    eye_cols = {c for row in rows for c, ch in enumerate(row) if ch in "EH"}
    eyes_closed = ["." * 16 for _ in rows]
    eyes_closed[eye_rows[-1]] = "".join("E" if c in eye_cols else "." for c in range(16))
    parts = sprite_paths(body, 0, 0, px)
    op = sprite_paths(eyes_open, 0, 0, px)
    cl = sprite_paths(eyes_closed, 0, 0, px)
    s = [f'<g transform="translate({x} {y})"><g>',
         f'<animateTransform attributeName="transform" type="translate" values="0 0;0 {-bob};0 {-2 * bob};0 {-bob}" '
         f'dur="1.6s" calcMode="discrete" repeatCount="indefinite"/>']
    for key in "OWSB":
        if key in parts:
            s.append(f'<path d="{parts[key]}" fill="{colors[key]}"/>')
    s.append(f'<g><animate attributeName="opacity" values="1;0;1" keyTimes="0;0.92;0.97" dur="{blink_dur}" '
             f'calcMode="discrete" repeatCount="indefinite"/>'
             f'<path d="{op["E"]}" fill="{INK}"/>'
             + (f'<path d="{op["H"]}" fill="#ffffff"/>' if "H" in op else "") + "</g>")
    s.append(f'<g opacity="0"><animate attributeName="opacity" values="0;1;0" keyTimes="0;0.92;0.97" dur="{blink_dur}" '
             f'calcMode="discrete" repeatCount="indefinite"/><path d="{cl["E"]}" fill="{INK}"/></g>')
    s.append("</g></g>")
    return "".join(s)

CLOUD = [
    "......######..........",
    "...############.......",
    "..################....",
    ".######################",
    "########################",
]
PETAL = [".P", "PD"]
SPARKLE = ["..#..", "..#..", "##.##", "..#..", "..#.."]
MOON = 9  # radius in cells

def moon(cx, cy, px):
    rows = []
    for dy in range(-MOON, MOON + 1):
        row = ""
        for dx in range(-MOON, MOON + 1):
            row += "M" if dx * dx + dy * dy <= MOON * MOON else "."
        rows.append(row)
    # a few craters
    for (r, c) in [(5, 6), (5, 7), (6, 6), (10, 12), (11, 12), (11, 13), (13, 5)]:
        rows[r] = rows[r][:c] + "C" + rows[r][c + 1:]
    p = sprite_paths(rows, cx - MOON * px, cy - MOON * px, px)
    return (f'<circle cx="{cx}" cy="{cy}" r="{MOON * px * 2}" fill="{YELLOW}" opacity="0.10"/>'
            f'<path d="{p["M"]}" fill="{MOON_LIGHT}"/><path d="{p["C"]}" fill="{MOON_DARK}"/>')
def stars(rng, n, w, h, top=0, avoid=()):
    """Twinkling pixel stars, kept out of the `avoid` boxes (x0, y0, x1, y1)."""
    s = []
    for _ in range(n):
        while True:
            x = rng.randrange(0, w // 4) * 4
            y = top + rng.randrange(0, h // 4) * 4
            if not any(x0 - 8 <= x <= x1 + 8 and y0 - 8 <= y <= y1 + 8 for x0, y0, x1, y1 in avoid):
                break
        size = rng.choice([4, 4, 4, 8])
        dur = round(rng.uniform(1.4, 4.0), 1)
        begin = round(rng.uniform(0, 3), 1)
        color = rng.choice([CREAM, CREAM, "#ffffff", LAVENDER, CYAN])
        s.append(f'<rect x="{x}" y="{y}" width="{size}" height="{size}" fill="{color}">'
                 f'<animate attributeName="opacity" values="1;0.25;1" dur="{dur}s" begin="-{begin}s" '
                 f'calcMode="discrete" repeatCount="indefinite"/></rect>')
    return "".join(s)


def sparkle(x, y, px, color, dur, begin):
    p = sprite_paths(SPARKLE, x, y, px)["#"]
    return (f'<path d="{p}" fill="{color}"><animate attributeName="opacity" values="1;0;0;1" '
            f'keyTimes="0;0.4;0.8;1" dur="{dur}s" begin="-{begin}s" calcMode="discrete" repeatCount="indefinite"/></path>')
def petals(rng, n, w, h, px=4, drift=(-220, 420)):
    s = []
    for _ in range(n):
        x = rng.randrange(80, w + 200)
        y = rng.randrange(-60, 0)
        dur = round(rng.uniform(7, 12), 1)
        begin = round(rng.uniform(0, dur), 1)
        p = sprite_paths(PETAL, x, y, px)
        s.append(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;{drift[0] // 2} {drift[1] // 2};{drift[0]} {drift[1]}" '
                 f'dur="{dur}s" begin="-{begin}s" repeatCount="indefinite"/>'
                 f'<path d="{p["P"]}" fill="{SAKURA}"/><path d="{p["D"]}" fill="{SAKURA_DARK}"/></g>')
    return "".join(s)

def cloud(x, y, px, dur, begin, travel):
    p = sprite_paths(CLOUD, 0, 0, px)["#"]
    return (f'<g transform="translate({x} {y})"><g opacity="0.55">'
            f'<animateTransform attributeName="transform" type="translate" from="0 0" to="{travel} 0" dur="{dur}s" '
            f'begin="-{begin}s" repeatCount="indefinite"/><path d="{p}" fill="{CLOUD}"/></g></g>')
def sky(w, h, rx):
    band = h / len(SKY)
    rects = "".join(f'<rect y="{round(i * band)}" width="{w}" height="{round(band) + 1}" fill="{c}"/>'
                    for i, c in enumerate(SKY))
    return f'<clipPath id="frame"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>', rects


def skyline(rng, w, base, px=4):
    s = []
    x = -10
    while x < w:
        bw = rng.randrange(10, 24) * px
        bh = rng.randrange(8, 20) * px
        top = base - bh
        s.append(f'<rect x="{x}" y="{top}" width="{bw}" height="{bh + 40}" fill="{BUILDING}"/>')
        for wy in range(top + 2 * px, base - px, 3 * px):
            for wx in range(x + 2 * px, x + bw - 2 * px, 3 * px):
                if rng.random() < 0.28:
                    if rng.random() < 0.25:
                        dur = round(rng.uniform(3, 8), 1)
                        s.append(f'<rect x="{wx}" y="{wy}" width="{px}" height="{px + 2}" fill="{WINDOW}">'
                                 f'<animate attributeName="opacity" values="1;0.15;1" dur="{dur}s" calcMode="discrete" '
                                 f'begin="-{rng.uniform(0, dur):.1f}s" repeatCount="indefinite"/></rect>')
                    else:
                        s.append(f'<rect x="{wx}" y="{wy}" width="{px}" height="{px + 2}" fill="{WINDOW}" opacity="0.85"/>')
        x += bw + rng.randrange(0, 3) * px
    return "".join(s)


def svg(w, h, body, label):
    label = escape(label, {'"': "&quot;"})
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'shape-rendering="crispEdges" role="img" aria-label="{label}">{body}</svg>\n')
def fit_px(text, max_width, largest, smallest=1):
    """Largest pixel scale at which `text` fits in `max_width`."""
    for px in range(largest, smallest - 1, -1):
        if text_width(text, px) <= max_width:
            return px
    return smallest

def clean(text):
    """Uppercase, and replace characters the pixel font cannot draw with '?'."""
    return "".join(ch if ch in FONT else "?" for ch in str(text).upper())


def write(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print(f"{name}: {len(content) / 1024:.1f} KB")
# ---------------------------------------------------------------- banner
def banner(cfg):
    rng = random.Random(7)
    W, H = 1200, 340
    clip, bands = sky(W, H, 24)
    title = clean(cfg["title"])
    gpx = 8                             # ghost sprite: 16 cells * 8px = 128
    left, moon_edge = 60, 990           # keep text clear of the moon
    room = moon_edge - left - 16 * gpx - 44
    tpx = fit_px(title, room, 10, 4)
    sub1 = clean("> " + cfg["handle"])
    sub2 = clean(cfg["tagline"])
    spx = min(fit_px(sub1, room - 24, 3), fit_px(sub2, room, 3))
    group_w = 16 * gpx + 44 + max(text_width(title, tpx), text_width(sub1, spx) + 24, text_width(sub2, spx))
    gx = max(left, min((W - group_w) // 2, moon_edge - group_w))
    tx = gx + 16 * gpx + 44
    ty = 92
    cur_x = tx + text_width(sub1, spx) + 3 * spx
    body = [
        f"<defs>{clip}</defs>",
        '<g clip-path="url(#frame)">',
        bands,
        stars(rng, 46, W, 230, avoid=[(gx, ty - 40, tx + text_width(sub2, spx) + 40, ty + 170),
                                      (tx, ty, tx + text_width(title, tpx) + 10, ty + 80)]),
        sparkle(150, 60, 4, CREAM, 2.6, 0.3), sparkle(1010, 200, 4, CYAN, 3.2, 1.1), sparkle(560, 26, 4, LAVENDER, 2.2, 0.8),
        moon(1080, 74, 5),
        cloud(-120, 130, 8, 70, 10, 1500), cloud(-120, 40, 6, 95, 60, 1500), cloud(-120, 210, 7, 80, 35, 1500),
        petals(rng, 16, W, H),
        skyline(rng, W, H - 4),
        f'<rect y="{H - 6}" width="{W}" height="6" fill="{PINK}" opacity="0.35"/>',
        mascot(gx, ty - 26, gpx, bob=6),
        f'<path d="{text_path(title, tx + max(2, tpx * 6 // 10), ty + max(2, tpx * 6 // 10), tpx)}" fill="{PINK}"/>',
        f'<path d="{text_path(title, tx, ty, tpx)}" fill="{CREAM}"/>',
        f'<path d="{text_path(sub1, tx, ty + 104, spx)}" fill="{CYAN}"/>',
        f'<rect x="{cur_x}" y="{ty + 104}" width="{5 * spx}" height="{7 * spx}" fill="{CYAN}">'
        f'<animate attributeName="opacity" values="1;0" dur="1s" calcMode="discrete" repeatCount="indefinite"/></rect>',
        f'<path d="{text_path(sub2, tx, ty + 140, spx)}" fill="{LAVENDER}"/>',
        "</g>",
        f'<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="23" fill="none" stroke="{CARD_LINE}" stroke-width="3"/>',
    ]
    write("banner.svg", svg(W, H, "".join(body), cfg["title"]))
    # ---------------------------------------------------------------- status card
def chip(x, y, label, color, px=2):
    tw = text_width(label, px)
    w = tw + 28
    return (f'<rect x="{x}" y="{y}" width="{w}" height="32" rx="9" fill="{color}"/>'
            f'<path d="{text_path(label, x + 14, y + 9, px)}" fill="{INK}"/>'), w


CHIP_COLORS = [CYAN, YELLOW, MINT, LAVENDER, PEACH, SAKURA]


def status_card(cfg):
    """Draw an animated RPG-style player status panel."""
    W, H = 1200, 500
    cx, cy, cw, ch = 24, 16, W - 48, H - 44
    body = [
        '<defs><filter id="sh" x="-5%" y="-5%" width="110%" height="120%">'
        '<feDropShadow dx="0" dy="8" stdDeviation="10" flood-color="#000000" flood-opacity="0.45"/>'
        '</filter></defs>',
        f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="22" fill="{CARD}" stroke="{CARD_LINE}" stroke-width="3" filter="url(#sh)"/>',
        f'<rect x="{cx + 18}" y="{cy + 18}" width="{cw - 36}" height="42" rx="8" fill="{INK}" stroke="{CARD_LINE}" stroke-width="2"/>',
        f'<rect x="{cx + 32}" y="{cy + 32}" width="10" height="10" fill="{MINT}"/>',
        f'<path d="{text_path(clean(cfg["card_title"]), cx + 56, cy + 29, 2)}" fill="{CREAM}"/>',
        f'<path d="{text_path("PLAYER STATUS // ACTIVE", W - 360, cy + 29, 2)}" fill="{MUTED}"/>',
        f'<rect x="{cx + 18}" y="{cy + 72}" width="300" height="340" rx="12" fill="{PANEL}" stroke="{CARD_LINE}" stroke-width="2"/>',
    ]

    # Left portrait panel: animated pixel stars and the selected mascot.
    rng = random.Random(31)
    body.append(stars(rng, 18, 260, 240, top=cy + 82))
    body.append(sparkle(cx + 52, cy + 100, 3, CYAN, 2.5, 0.4))
    body.append(sparkle(cx + 268, cy + 160, 3, MINT, 3.1, 1.2))
    body.append(mascot(cx + 88, cy + 128, 9, bob=5, blink_dur="3.4s"))
    name = clean(cfg["player"])[:18]
    name_px = fit_px(name, 260, 3, 2)
    name_x = cx + 168 - text_width(name, name_px) // 2
    body.append(f'<rect x="{cx + 34}" y="{cy + 300}" width="268" height="48" rx="8" fill="{INK}" stroke="{CARD_LINE}" stroke-width="2"/>')
    body.append(f'<path d="{text_path(name, name_x, cy + 316, name_px)}" fill="{CREAM}"/>')
    body.append(f'<path d="{text_path("CLASS // SOFTWARE & AI", cx + 42, cy + 365, 2)}" fill="{CYAN}"/>')
    body.append(f'<path d="{text_path("LEVEL 08  *  RANK A", cx + 42, cy + 390, 2)}" fill="{MUTED}"/>')

    # Right-side RPG panel.
    rx, ry, rw = cx + 342, cy + 72, 780
    body.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="340" rx="12" fill="{INK}" stroke="{CARD_LINE}" stroke-width="2"/>')
    body.append(f'<path d="{text_path("PLAYER ATTRIBUTES", rx + 24, ry + 20, 2)}" fill="{LAVENDER}"/>')

    # HP / MP bars.
    def stat_bar(label, value, x, y, color, percent):
        body.append(f'<path d="{text_path(label, x, y, 2)}" fill="{MUTED}"/>')
        bar_x, bar_y, bar_w, bar_h = x + 74, y - 2, 360, 18
        body.append(f'<rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" fill="{PANEL}" stroke="{CARD_LINE}" stroke-width="1"/>')
        fill_w = int(bar_w * percent)
        body.append(f'<rect x="{bar_x + 2}" y="{bar_y + 2}" width="{max(0, fill_w - 4)}" height="{bar_h - 4}" fill="{color}"/>')
        body.append(f'<path d="{text_path(value, bar_x + bar_w + 16, y, 2)}" fill="{CREAM}"/>')

    stat_bar("HP", "88/100", rx + 24, ry + 54, MINT, 0.88)
    stat_bar("MP", "64/100", rx + 24, ry + 88, CYAN, 0.64)

    body.append(f'<path d="{text_path("SKILLS / TECH STACK", rx + 24, ry + 126, 2)}" fill="{LAVENDER}"/>')
    x, y = rx + 24, ry + 148
    for i, skill in enumerate(cfg.get("stack", [])[:6]):
        label = clean(skill)[:10]
        c, width = chip(x, y, label, CHIP_COLORS[i % len(CHIP_COLORS)], px=2)
        if x + width > rx + rw - 20:
            x = rx + 24
            y += 40
            c, width = chip(x, y, label, CHIP_COLORS[i % len(CHIP_COLORS)], px=2)
        body.append(c)
        x += width + 10
    body.append(f'<path d="{text_path("ACTIVE QUEST", rx + 24, ry + 226, 2)}" fill="{LAVENDER}"/>')
    quest = clean(cfg.get("quest", "BUILDING INTELLIGENT SYSTEMS"))
    qpx = fit_px(quest, rw - 48, 3, 2)
    body.append(f'<path d="{text_path(quest, rx + 24, ry + 250, qpx)}" fill="{CREAM}"/>')
    body.append(f'<rect x="{rx + 24}" y="{ry + 282}" width="{rw - 48}" height="12" rx="3" fill="{PANEL}" stroke="{CARD_LINE}" stroke-width="1"/>')
    body.append(f'<rect x="{rx + 26}" y="{ry + 284}" width="{int((rw - 52) * 0.72)}" height="8" fill="{MINT}"/>')
    body.append(f'<path d="{text_path("QUEST PROGRESS 72%", rx + 24, ry + 308, 2)}" fill="{MUTED}"/>')

    status = clean(cfg.get("status", "ONLINE"))
    body.append(f'<rect x="{cx + 18}" y="{cy + 426}" width="{cw - 36}" height="24" rx="6" fill="{PANEL}"/>')
    body.append(f'<rect x="{cx + 30}" y="{cy + 434}" width="8" height="8" fill="{MINT}"/>')
    body.append(f'<path d="{text_path("SYSTEM", cx + 48, cy + 432, 2)}" fill="{MUTED}"/>')
    body.append(f'<path d="{text_path(status, cx + 142, cy + 432, 2)}" fill="{MINT}"/>')
    body.append(f'<path d="{text_path("SAVE DATA // SYNCED", W - 300, cy + 432, 2)}" fill="{MUTED}"/>')

    summary = ", ".join(f"{k}: {v}" for k, v in cfg.get("fields", [])[:3])
    write("status.svg", svg(W, H, "".join(body), f"RPG player status. {summary}. Stack: {', '.join(cfg.get('stack', []))}"))

# ---------------------------------------------------------------- divider

def divider():
    W, H = 1200, 44

    dots = "".join(
        f"M{x} 20h8v4h-8z"
        for x in range(0, W, 16)
    )

    comet = (
        "M0 8h8v4h-8z"
        "M12 8h8v4h-8z"
        "M24 6h8v8h-8z"
        "M36 4h12v12h-12z"
    )

    wave = (
        f"M -60,14 "
        f"C 40,-26 100,-26 160,14 "
        f"S 280,54 340,14 "
        f"S 460,-26 520,14 "
        f"S 640,54 700,14 "
        f"S 820,-26 880,14 "
        f"S 1000,54 1060,14 "
        f"S 1180,-26 {W + 60},14"
    )

    body = (
        f'<path d="{dots}" fill="{CARD_LINE}"/>'
        f'<g>'
        f'<animateMotion '
        f'dur="8s" '
        f'repeatCount="indefinite" '
        f'path="{wave}"/>'
        f'<path d="{comet}" fill="{PINK}"/>'
        f'<rect x="40" y="8" width="4" height="4" fill="{CREAM}"/>'
        f'</g>'
    )

    write("divider.svg", svg(W, H, body, ""))

# ---------------------------------------------------------------- footer
def footer(cfg):
    rng = random.Random(11)
    W, H = 1200, 220
    clip, bands = sky(W, H, 24)
    msg = clean(cfg["footer"])
    px = fit_px(msg, W - 120, 5, 2)
    mx = (W - text_width(msg, px)) // 2
    start = clean(cfg["footer_hint"])
    sx = (W - text_width(start, fit_px(start, W - 120, 3))) // 2
    body = [
        f"<defs>{clip}</defs>",
        '<g clip-path="url(#frame)">',
        bands,
        stars(rng, 30, W, 140, avoid=[(mx, 56, mx + text_width(msg, px) + 4, 144)]),
        petals(rng, 10, W, H, drift=(-160, 300)),
        skyline(rng, W, H - 4),
        f'<path d="{text_path(msg, mx + 4, 60 + 4, px)}" fill="{PINK}"/>',
        f'<path d="{text_path(msg, mx, 60, px)}" fill="{CREAM}"/>',
        f'<path d="{text_path(start, sx, 118, fit_px(start, W - 120, 3))}" fill="{CYAN}">'
        f'<animate attributeName="opacity" values="1;0" dur="1.1s" calcMode="discrete" repeatCount="indefinite"/></path>',
        # a little ghost drifting across the rooftops
        f'<g><animateTransform attributeName="transform" type="translate" from="-80 0" to="{W + 80} 0" dur="16s" repeatCount="indefinite"/>'
        + mascot(0, 140, 3, bob=3, blink_dur="2.8s") + "</g>",
        "</g>",
        f'<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="23" fill="none" stroke="{CARD_LINE}" stroke-width="3"/>',
    ]
    write("footer.svg", svg(W, H, "".join(body), cfg["footer"].replace("*", "").strip()))
def load_config(argv=None):
    p = argparse.ArgumentParser(description="Animated pixel-art SVGs for a GitHub profile README.")
    p.add_argument("--config", help="JSON file with any of: " + ", ".join(DEFAULTS))
    p.add_argument("--out", default="assets", help="output directory (default: assets)")
    p.add_argument("--title", help="big banner text")
    p.add_argument("--handle", help="your GitHub username, shown as '> handle'")
    p.add_argument("--tagline", help="second banner line")
    p.add_argument("--stack", help="comma-separated stack chips, e.g. TS,GO,RUST")
    p.add_argument("--theme", choices=sorted(THEMES), help="colour theme (default: dusk)")
    p.add_argument("--character", choices=sorted(CHARACTERS), help="mascot (default: ghost)")
    args = p.parse_args(argv)
    cfg = dict(DEFAULTS)
    if args.config:
        with open(args.config, encoding="utf-8") as f:
            user = json.load(f)
        unknown = set(user) - set(DEFAULTS)
        if unknown:
            p.error(f"unknown config keys: {', '.join(sorted(unknown))}")
        cfg.update(user)
    for key in ("title", "handle", "tagline", "theme", "character"):
        if getattr(args, key):
            cfg[key] = getattr(args, key)
    if args.stack:
        cfg["stack"] = [s.strip() for s in args.stack.split(",") if s.strip()]
    if cfg["theme"] not in THEMES:
        p.error(f"unknown theme {cfg['theme']!r}; choose from {', '.join(sorted(THEMES))}")
    if cfg["character"] not in CHARACTERS:
        p.error(f"unknown character {cfg['character']!r}; choose from {', '.join(sorted(CHARACTERS))}")
    return cfg, args.out

def main(argv=None):
    global OUT, CHARACTER
    cfg, OUT = load_config(argv)
    apply_theme(cfg["theme"])
    CHARACTER = cfg["character"]
    os.makedirs(OUT, exist_ok=True)
    banner(cfg)
    status_card(cfg)
    divider()
    footer(cfg)


if __name__ == "__main__":
    sys.exit(main())
