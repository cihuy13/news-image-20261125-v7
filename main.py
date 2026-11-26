#!/usr/bin/env python3
"""news-image-20261125 v7 — total rebuild from zero.

One-day world news broadsheet for Wednesday 25 November 2026.
Draws a 1024x1024 PNG with the standard library only (zlib + struct),
no Pillow, no sibling imports, no network, fully deterministic.
Writes entry.png to $MAKEFUN_OUTPUT_DIR (default /output).
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 241, 227)
PAPER2 = (242, 233, 214)
INK = (22, 22, 22)
NAVY = (22, 35, 63)
NAVY2 = (31, 52, 92)
RED = (180, 35, 24)
RED2 = (140, 20, 12)
GOLD = (176, 132, 30)
GREY = (90, 86, 76)
LGREY = (120, 116, 104)
WHITE = (255, 255, 255)
CREAM_LINE = (205, 192, 165)
SKY = (168, 205, 228)
SEA = (64, 116, 158)
SEA_D = (38, 80, 122)
DARK = (24, 28, 38)
FLAME = (232, 116, 26)
FLAME2 = (245, 178, 44)
SMOKE = (120, 120, 122)
GREEN = (46, 125, 50)
TEAL = (0, 131, 143)

REGION_COLORS = {
    "NAm": (29, 78, 137), "LatAm": (46, 125, 50), "Europe": (106, 27, 154),
    "ME": (198, 40, 40), "NAfr": (239, 108, 0), "SSA": (109, 76, 65),
    "SAsia": (180, 130, 10), "EAsia": (0, 131, 143), "Oceania": (173, 20, 87),
    "Global": (69, 90, 100),
}

# ------------------------------------------------------------------ canvas
img = bytearray(W * H * 3)


def fill_bg(color):
    r, g, b = color
    for i in range(0, len(img), 3):
        img[i] = r
        img[i + 1] = g
        img[i + 2] = b


def px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        img[i], img[i + 1], img[i + 2] = color


def fill_rect(x, y, w, h, color):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    r, g, b = color
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x1 - x0):
            o = base + xx * 3
            img[o] = r
            img[o + 1] = g
            img[o + 2] = b


def rect(x, y, w, h, color, t=1):
    fill_rect(x, y, w, t, color)
    fill_rect(x, y + h - t, w, t, color)
    fill_rect(x, y, t, h, color)
    fill_rect(x + w - t, y, t, h, color)


def hline(x, y, w, color, t=1):
    fill_rect(x, y, w, t, color)


def vline(x, y, h, color, t=1):
    fill_rect(x, y, t, h, color)


def line(x0, y0, x1, y1, color, t=1):
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    x, y = x0, y0
    while True:
        fill_rect(x - t // 2, y - t // 2, t, t, color)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x += sx
        if e2 < dx:
            err += dx
            y += sy


def circle(cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        dx = int((r * r - (yy - cy) * (yy - cy)) ** 0.5) if abs(yy - cy) <= r else 0
        fill_rect(cx - dx, yy, dx * 2 + 1, 1, color)


def ring(cx, cy, r, color, t=2):
    for yy in range(cy - r - 1, cy + r + 2):
        for xx in range(cx - r - 1, cx + r + 2):
            d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
            if r - t <= d <= r:
                px(xx, yy, color)


def poly(points, color):
    # scanline fill for a simple polygon
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            fill_rect(int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])), 1, color)


def triangle(x0, y0, x1, y1, x2, y2, color):
    poly([(x0, y0), (x1, y1), (x2, y2)], color)


# -------------------------------------------------------------------- font
# 5x7 bitmap font, '#' = on. Lowercase kept distinct where it matters.
FONT = {
    "A": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", ".###."),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "a": (".....", ".....", ".####", "....#", ".####", "#...#", ".####"),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#...", ".#...", "#####", ".#...", ".#...", ".#..."),
    "g": (".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    "j": ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", "##..."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "#####", ".#...", ".#...", ".#...", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", ".....", "#...#", "#...#", "#..##", ".##.#", "...#."),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#..##", "#..##"),
    "$": ("..#..", ".####", "#.#.#", ".###.", "..#.#", "####.", "..#.."),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "*": (".....", ".#.#.", ".###.", "#####", ".###.", ".#.#.", "....."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.#.#", "#....", ".###."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "[": (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    "]": (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    "<": ("....#", "...#.", "..#..", ".#...", "..#..", "...#.", "....#"),
    ">": ("#....", ".#...", "..#..", "...#.", "..#..", ".#...", "#...."),
    "|": ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "~": (".....", ".....", ".##.#", "##.##", ".....", ".....", "....."),
    "^": ("..#..", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "`": (".#...", "..#..", ".....", ".....", ".....", ".....", "....."),
    "\\": ("#....", "#....", ".#...", "..#..", "...#.", "....#", "....#"),
    "{": ("..##.", ".#...", ".#...", "###..", ".#...", ".#...", "..##."),
    "}": (".##..", "...#.", "...#.", "..###", "...#.", "...#.", ".##.."),
}
# Pound sign, drawn like a small L with a bar.
FONT["\u00a3"] = ("..###", ".#...", "#....", "#####", "#....", "#....", "#####")


def char_w(scale):
    return 6 * scale


def text_w(s, scale):
    return len(s) * char_w(scale)


def draw_char(x, y, ch, scale, color):
    g = FONT.get(ch)
    if g is None:
        g = FONT["?"]
    for r, row in enumerate(g):
        for c, bit in enumerate(row):
            if bit == "#":
                fill_rect(x + c * scale, y + r * scale, scale, scale, color)


def draw_text(x, y, s, scale, color):
    cx = x
    for ch in s:
        draw_char(cx, y, ch, scale, color)
        cx += char_w(scale)
    return cx


def draw_text_c(x, y, w, s, scale, color):
    draw_text(x + (w - text_w(s, scale)) // 2, y, s, scale, color)


def wrap_text(s, scale, max_w):
    words = s.split(" ")
    lines, cur = [], ""
    for wd in words:
        trial = wd if not cur else cur + " " + wd
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def text_block(x, y, s, scale, color, max_w, lh=None):
    if lh is None:
        lh = 7 * scale + 2
    yy = y
    for ln in wrap_text(s, scale, max_w):
        draw_text(x, yy, ln, scale, color)
        yy += lh
    return yy


# -------------------------------------------------------------------- png
def encode_png(w, h, buf):
    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    raw = bytearray()
    for yy in range(h):
        raw.append(0)
        raw.extend(buf[yy * w * 3:(yy + 1) * w * 3])
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
            + chunk(b"IEND", b""))


# ------------------------------------------------------------------- data
REGIONS = [("N. AMERICA", 10, "NAm"), ("LATIN AMER.", 4, "LatAm"),
           ("EUROPE", 13, "Europe"), ("MID EAST", 4, "ME"),
           ("N. AFRICA", 2, "NAfr"), ("SUB-SAHARAN", 1, "SSA"),
           ("S. ASIA", 1, "SAsia"), ("EAST ASIA", 7, "EAsia"),
           ("OCEANIA", 2, "Oceania"), ("GLOBAL", 6, "Global")]

FIELDS_1 = "21 FIELDS: War, Disaster, Justice, Security, Diplomacy, Tech,"
FIELDS_2 = ("Crime, Economy, Labour, Markets, Rights, Sport, Trade, Business, "
            "Climate, Energy, Environment, Humanitarian, Politics, Science, Space")

STATS = [
    ("2", "tankers hit by mines"),
    ("20%", "top US tariff rate"),
    ("-6.2%", "Kospi close"),
    ("+26%", "UK energy cap rise"),
    ("31", "killed in Cairo fire"),
    ("9", "dead in Java gold pit"),
    ("17,000", "Dhaka wage offer"),
]

HEROES = [
    dict(num=1, region="STRAIT OF HORMUZ - WAR", tag="OFFICIAL", reg="ME",
         title="Two tankers hit mines and burn in Hormuz",
         body=("Two tankers hit mines, exploded and burned. Iran's IRGC "
               "says they took an unauthorised route."),
         why=("WHY IT MATTERS: The world's busiest oil chokepoint is "
              "under attack."),
         art="hormuz"),
    dict(num=2, region="WASHINGTON - TRADE", tag="REPORTED", reg="NAm",
         title="US proposes tariffs of up to 20% on 14 economies",
         body=("China faces the top rate; the EU rejects the premise; "
               "Beijing calls overcapacity 'a false issue'."),
         why=("WHY IT MATTERS: Two of the top US trade partners face "
              "duties."),
         art="tariffs"),
    dict(num=3, region="JIUQUAN, CHINA - SPACE", tag="OFFICIAL", reg="EAsia",
         title="Pakistan's first astronaut docks at Tiangong",
         body=("Muhammad Zeeshan Ali, 40, first foreigner aboard Tiangong "
               "via Shenzhou-24; stays 5-10 days."),
         why=("WHY IT MATTERS: China's station takes its first foreign "
              "astronaut."),
         art="space"),
]

CARDS = [
    dict(num=4, kicker="SEOUL - MARKETS", tag="REPORTED", reg="EAsia",
         title="AI doubts sink Asian chip stocks",
         body=("Kospi closes -6.2% at 4,697.51; SK hynix -11.1%, "
               "Samsung -9.9%."),
         art="chip"),
    dict(num=5, kicker="RAS TANURA - WAR", tag="REPORTED", reg="ME",
         title="Houthis hit Ras Tanura refinery",
         body=("Saudi Arabia's biggest refinery hit; 4 drones destroyed, "
               "no casualties."),
         art="refinery"),
    dict(num=6, kicker="SAMARA - WAR", tag="REPORTED", reg="Europe",
         title="Ukraine drones hit two refineries",
         body=("Syzran and Kuibyshev, both Rosneft, ablaze; 1 killed, "
               "145 drones downed."),
         art="refire"),
    dict(num=7, kicker="BROOKLYN - JUSTICE", tag="OFFICIAL", reg="NAm",
         title="Huawei convicted on 10 of 12 counts",
         body=("Bank fraud, wire fraud, sanctions violations and "
               "trade-secret conspiracy."),
         art="court"),
    dict(num=8, kicker="CANBERRA - DIPLOMACY", tag="OFFICIAL", reg="Oceania",
         title="Solomon Islands signs security pact",
         body=("Australia named 'primary security partner'; "
               "A$740m over 10 years."),
         art="pact"),
    dict(num=9, kicker="GIZA - DISASTER", tag="OFFICIAL", reg="NAfr",
         title="Fuel tanker fire kills at least 31",
         body=("Tanker overturned and exploded on a ring road, "
               "Health Ministry says."),
         art="cairo"),
    dict(num=10, kicker="BOGOR - DISASTER", tag="REPORTED", reg="EAsia",
         title="9 dead, 17 trapped in flooded mine",
         body=("Rescuers pull bodies from a 100-metre unlicensed pit "
               "in West Java."),
         art="mine"),
    dict(num=11, kicker="LONDON - ENERGY", tag="OFFICIAL", reg="Europe",
         title="UK energy price cap to rise 26%",
         body=("Ofgem lifts a typical household bill from 1,723 to "
               "2,166 pounds a year."),
         art="energy"),
    dict(num=12, kicker="BLUE NILE - WAR", tag="REPORTED", reg="SSA",
         title="RSF drone strikes kill 19 civilians",
         body=("Strikes hit two cities in Blue Nile state, medics "
               "and witnesses say."),
         art="drone"),
    dict(num=13, kicker="GAZA CITY - WAR", tag="REPORTED", reg="ME",
         title="Israeli strike kills Hamas chief",
         body=("Abuelouf, his wife and 2 daughters die in Shati camp. "
               "(Al Jazeera)"),
         art="gaza"),
    dict(num=14, kicker="CARTAGENA - CRIME", tag="REPORTED", reg="LatAm",
         title="All hostages rescued after siege",
         body=("Police free Exito supermarket hostages after 17 hours; "
               "1 captor killed."),
         art="rescue"),
    dict(num=15, kicker="MADRID - POLITICS", tag="REPORTED", reg="Europe",
         title="Spain heads to snap election",
         body=("The government calls an early general election; voters "
               "head to the polls."),
         art="spain"),
]

ALSO = [
    (16, "COP31 climate talks fail to agree"),
    (17, "Knesset advances October 7 inquiry"),
    (18, "Ukraine to receive Gripen jets from January"),
    (19, "CIA and ODNI suffer cybersecurity breach"),
    (20, "Dell record Q3: revenue $54.9bn"),
    (21, "Bitcoin below $58,000"),
    (22, "Mississippi Cessna crash kills 6"),
    (23, "S&P -0.25% to 7,182.78; Nasdaq -0.62%"),
    (24, "Dow +0.33% to 50,182.95, above 50,000"),
    (25, "Nikkei -2.78%; SoftBank -14.8%"),
    (26, "Brent $89.73 (+1.1%); gold -3.2%"),
    (27, "Samsung -9.9%; SK hynix -11.1%; Taiex -4.8%"),
    (28, "Leaked stats: 490,334 Russian dead"),
    (29, "Russian strikes on Odesa kill 2, incl. a child"),
    (30, "UN: 47,000 women killed by partners"),
    (31, "Tariff rates: China 20%, Vietnam 35%"),
    (32, "India up to 25%, EU 15%; hearings Jan 25"),
    (33, "Pyongyang gives Swiss envoy 48 hours to leave"),
    (34, "Brussels: EU proposes 500bn euro fund"),
    (35, "Paris: Surprise Eurostar strike cancels trains"),
    (36, "Kuala Lumpur: Malaysia sues Google over YouTube"),
    (37, "Sydney: Australia inflation jumps to 4.9%"),
    (38, "Karachi: Building collapse kills at least 14"),
    (39, "Brazil: US proposes 10% Embraer tariff"),
    (40, "FCC clears SpaceX for 1m orbital data centres"),
    (41, "London: Poundland collapses, 11,000 jobs at risk"),
    (42, "Space: ESA's Hera finds crater left by DART"),
    (43, "Sporting 2-2 Man United in Champions League"),
    (44, "Savasleyka: Ukraine says it hit 5 Russian jets"),
    (45, "Mexico protests US refusal to extradite host"),
    (46, "OPCW: States urge Russia to stop riot-agent use"),
    (47, "Benghazi: 2 Libyan officers die of drone wounds"),
    (48, "London: UK warns firms of Russian sabotage threat"),
    (49, "Kyiv: Zelensky seeks 115bn euro in aid for 2027"),
    (50, "Parana: Storms kill 6 in Brazil, hit 40 towns"),
]

# --------------------------------------------------------------------- art
def art_sky(x, y, w, h, top, bot):
    fill_rect(x, y, w, h // 2, top)
    fill_rect(x, y + h // 2, w, h - h // 2, bot)


def art_ship(x, y, w, h, hull):
    fill_rect(x, y + h - 18, w, 14, hull)
    poly([(x, y + h - 18), (x + 14, y + h - 4), (x + w, y + h - 4),
          (x + w, y + h - 18)], hull)


def art_containers(x, y, w, h):
    cols = [(198, 40, 40), (29, 78, 137), (46, 125, 50), (245, 178, 44),
            (0, 131, 143), (106, 27, 154)]
    cw = w // 6
    for i in range(6):
        fill_rect(x + i * cw + 1, y, cw - 2, h // 2, cols[i])
        fill_rect(x + i * cw + 1, y + h // 2, cw - 2, h // 2, cols[(i + 2) % 6])


def art_flame(cx, cy, s):
    triangle(cx - 12 * s // 2, cy + 8, cx, cy - 18 * s, cx + 12 * s // 2, cy + 8, FLAME)
    triangle(cx - 6 * s // 2, cy + 8, cx, cy - 10 * s, cx + 6 * s // 2, cy + 8, FLAME2)
    circle(cx, cy + 2, 4 * s, (255, 214, 64))


def art_smoke(cx, cy, s, color=SMOKE):
    circle(cx, cy, 7 * s, color)
    circle(cx + 9 * s, cy - 6 * s, 6 * s, color)
    circle(cx - 9 * s, cy - 7 * s, 5 * s, color)


def art_hormuz(x, y, w, h):
    art_sky(x, y, w, h, (232, 190, 150), (250, 220, 180))
    fill_rect(x, y + h * 3 // 5, w, h * 2 // 5, SEA)
    fill_rect(x, y + h * 3 // 5, w, 3, SEA_D)
    art_ship(x + 12, y + h // 2 - 6, w // 2 - 20, 46, (30, 34, 42))
    art_containers(x + 16, y + h // 2 - 34, w // 2 - 28, 28)
    art_ship(x + w // 2 + 8, y + h // 2 + 8, w // 2 - 20, 46, (44, 44, 50))
    art_containers(x + w // 2 + 12, y + h // 2 - 20, w // 2 - 28, 28)
    # explosion between the tankers
    art_flame(x + w // 2, y + h // 2 - 6, 3)
    art_smoke(x + w // 2 - 30, y + h // 2 - 46, 1)
    art_smoke(x + w // 2 + 34, y + h // 2 - 52, 1)
    # naval mine, lower left
    circle(x + 34, y + h - 26, 9, (20, 20, 22))
    for dx, dy in [(-9, 0), (9, 0), (0, -9), (0, 9), (-6, -6), (6, -6), (-6, 6), (6, 6)]:
        line(x + 34, y + h - 26, x + 34 + dx, y + h - 26 + dy, (20, 20, 22), 2)
    draw_text(x + w - 92, y + h - 18, "2 TANKERS HIT", 1, WHITE)


def art_tariffs(x, y, w, h):
    art_sky(x, y, w, h, SKY, (214, 232, 240))
    fill_rect(x, y + h * 2 // 3, w, h // 3, SEA)
    art_ship(x + 10, y + h // 2, w - 20, 50, (30, 34, 42))
    art_containers(x + 16, y + h // 2 - 44, w - 32, 40)
    fill_rect(x + 18, y + h // 2 - 58, 26, 14, (29, 78, 137))
    draw_text(x + 21, y + h // 2 - 56, "EU", 1, WHITE)
    fill_rect(x + 48, y + h // 2 - 58, 34, 14, (198, 40, 40))
    draw_text(x + 51, y + h // 2 - 56, "CHINA", 1, WHITE)
    circle(x + w - 44, y + 34, 26, RED)
    ring(x + w - 44, y + 34, 26, WHITE, 2)
    draw_text(x + w - 62, y + 24, "UP TO", 1, WHITE)
    draw_text(x + w - 60, y + 34, "20%", 1, WHITE)


def art_space(x, y, w, h):
    fill_rect(x, y, w, h, (10, 16, 34))
    for sx, sy in [(20, 14), (70, 30), (140, 10), (210, 26), (260, 12),
                   (40, 60), (120, 48), (190, 62), (290, 44), (100, 80)]:
        circle(x + sx % w, y + sy % (h // 2), 1, WHITE)
    # Earth horizon arc, kept inside the art rect
    poly([(x, y + h - 28), (x + w // 4, y + h - 40), (x + w // 2, y + h - 44),
          (x + w * 3 // 4, y + h - 40), (x + w, y + h - 28), (x + w, y + h),
          (x, y + h)], (64, 140, 190))
    poly([(x + w // 4, y + h - 34), (x + w // 4 + 40, y + h - 38),
          (x + w // 4 + 30, y + h - 22), (x + w // 4 - 6, y + h - 22)],
         (70, 140, 80))
    poly([(x + w * 3 // 4 - 10, y + h - 36), (x + w * 3 // 4 + 34, y + h - 32),
          (x + w * 3 // 4 + 24, y + h - 20), (x + w * 3 // 4 - 16, y + h - 22)],
         (70, 140, 80))
    # station
    fill_rect(x + w // 2 - 14, y + 52, 28, 12, WHITE)
    fill_rect(x + w // 2 - 78, y + 46, 60, 22, (40, 90, 180))
    fill_rect(x + w // 2 + 18, y + 46, 60, 22, (40, 90, 180))
    line(x + w // 2 - 78, y + 57, x + w // 2 + 78, y + 57, (20, 50, 120), 2)
    fill_rect(x + w // 2 - 46, y + 70, 12, 20, WHITE)
    fill_rect(x + w // 2 + 34, y + 70, 12, 20, WHITE)
    # capsule docking
    fill_rect(x + w // 2 - 60, y + 96, 26, 12, (220, 220, 220))
    triangle(x + w // 2 - 60, y + 96, x + w // 2 - 60, y + 108,
             x + w // 2 - 72, y + 102, (200, 200, 200))
    # flags
    fill_rect(x + 12, y + h - 26, 30, 16, (20, 90, 50))
    circle(x + 26, y + h - 18, 5, WHITE)
    fill_rect(x + 46, y + h - 26, 30, 16, (198, 40, 40))
    circle(x + 54, y + h - 21, 2, (245, 210, 60))
    draw_text(x + 84, y + h - 22, "SHENZHOU-24  -  TIANGONG", 1, WHITE)


def art_chip(x, y, w, h):
    fill_rect(x, y, w, h, DARK)
    line(x + 8, y + 10, x + w // 3, y + 16, RED, 2)
    line(x + w // 3, y + 16, x + w * 2 // 3, y + 26, RED, 2)
    line(x + w * 2 // 3, y + 26, x + w - 10, y + h - 6, RED, 2)
    fill_rect(x + w - 52, y + 6, 40, 22, (40, 44, 58))
    rect(x + w - 52, y + 6, 40, 22, (120, 130, 150), 1)
    draw_text(x + w - 46, y + 12, "AI", 1, (255, 120, 100))
    draw_text(x + 8, y + h - 12, "KOSPI -6.2%", 1, (255, 120, 100))


def art_refinery(x, y, w, h):
    art_sky(x, y, w, h, (240, 170, 110), (250, 210, 160))
    fill_rect(x, y + h * 2 // 3, w, h // 3, (90, 80, 70))
    for i, tx in enumerate([14, 44, 74, 110, 150]):
        fill_rect(x + tx, y + h // 3, 16, h * 2 // 3, (60, 58, 62))
        fill_rect(x + tx + 5, y + h // 3 - 8, 6, 10, (60, 58, 62))
    circle(x + w - 40, y + 16, 12, (255, 240, 180))
    art_flame(x + 30, y + h // 3 + 4, 1)
    draw_text(x + w - 86, y + h - 12, "RAS TANURA", 1, WHITE)


def art_refire(x, y, w, h):
    art_sky(x, y, w, h, (70, 70, 78), (150, 120, 100))
    fill_rect(x, y + h * 2 // 3, w, h // 3, (50, 48, 50))
    for tx in [20, 60, 100, 140]:
        fill_rect(x + tx, y + h // 2, 18, h // 2, (40, 40, 44))
    art_flame(x + 40, y + h // 2, 1)
    art_flame(x + 120, y + h // 2 + 4, 1)
    art_smoke(x + 80, y + 8, 1, (60, 60, 64))
    art_smoke(x + 150, y + 4, 1, (60, 60, 64))


def art_court(x, y, w, h):
    art_sky(x, y, w, h, (214, 226, 238), (240, 236, 224))
    triangle(x + 10, y + 4, x + w - 10, y + 4, x + w // 2, y + h // 3, (200, 190, 170))
    for i in range(4):
        fill_rect(x + 22 + i * 48, y + h // 3, 12, h // 2, (180, 170, 150))
    fill_rect(x + 10, y + h * 5 // 6, w - 20, 4, (160, 150, 130))
    draw_text(x + w - 62, y + h - 12, "10 OF 12", 1, INK)


def art_pact(x, y, w, h):
    art_sky(x, y, w, h, (200, 222, 235), (235, 240, 244))
    fill_rect(x + 14, y + 6, 44, 24, (29, 78, 137))
    draw_text(x + 20, y + 13, "AUS", 1, WHITE)
    fill_rect(x + 66, y + 6, 44, 24, (0, 131, 143))
    draw_text(x + 72, y + 13, "SOL", 1, WHITE)
    fill_rect(x + w // 2 - 30, y + h // 2 - 4, 60, 22, WHITE)
    rect(x + w // 2 - 30, y + h // 2 - 4, 60, 22, INK, 1)
    line(x + w // 2 - 24, y + h // 2 + 2, x + w // 2 + 24, y + h // 2 + 2, INK, 1)
    line(x + w // 2 - 24, y + h // 2 + 8, x + w // 2 + 10, y + h // 2 + 8, INK, 1)
    draw_text(x + w - 78, y + h - 12, "PACT SIGNED", 1, INK)


def art_cairo(x, y, w, h):
    art_sky(x, y, w, h, (240, 200, 140), (250, 225, 170))
    triangle(x + 10, y + h - 6, x + 90, y + h - 6, x + 50, y + 6, (216, 178, 110))
    triangle(x + 80, y + h - 6, x + 150, y + h - 6, x + 115, y + 12, (200, 164, 100))
    fill_rect(x + w - 70, y + h - 16, 56, 10, (40, 40, 44))
    circle(x + w - 58, y + h - 18, 5, INK)
    circle(x + w - 22, y + h - 18, 5, INK)
    art_flame(x + w - 44, y + h - 20, 1)


def art_mine(x, y, w, h):
    art_sky(x, y, w, h, (200, 190, 160), (220, 210, 180))
    poly([(x + 20, y + 8), (x + w - 20, y + 8), (x + w - 40, y + h - 4),
          (x + 40, y + h - 4)], (120, 92, 60))
    fill_rect(x + 40, y + h - 16, w - 80, 12, (64, 116, 158))
    circle(x + w // 2, y + 12, 8, (245, 200, 40))
    fill_rect(x + w // 2 - 8, y + 18, 16, 3, (245, 200, 40))
    draw_text(x + 8, y + h - 12, "100m PIT", 1, WHITE)


def art_energy(x, y, w, h):
    art_sky(x, y, w, h, (214, 226, 238), (240, 236, 224))
    poly([(x + 14, y + 18), (x + 60, y + 4), (x + 106, y + 18),
          (x + 106, y + h - 4), (x + 14, y + h - 4)], (176, 132, 30))
    fill_rect(x + 52, y + h - 14, 16, 10, (90, 60, 20))
    poly([(x + w - 40, y + 4), (x + w - 52, y + 18), (x + w - 38, y + 18),
          (x + w - 50, y + h - 6), (x + w - 30, y + 12), (x + w - 44, y + 12)],
         (245, 200, 40))
    draw_text(x + w - 70, y + h - 12, "2,166", 1, INK)


def art_drone(x, y, w, h):
    art_sky(x, y, w, h, (120, 140, 160), (200, 205, 210))
    fill_rect(x + w // 2 - 16, y + 10, 32, 8, (30, 30, 34))
    line(x + w // 2 - 26, y + 8, x + w // 2 - 6, y + 8, (30, 30, 34), 2)
    line(x + w // 2 + 6, y + 8, x + w // 2 + 26, y + 8, (30, 30, 34), 2)
    circle(x + w // 2 - 16, y + 14, 3, (30, 30, 34))
    circle(x + w // 2 + 16, y + 14, 3, (30, 30, 34))
    ring(x + w - 34, y + h - 14, 9, RED, 2)
    line(x + w - 40, y + h - 20, x + w - 28, y + h - 8, RED, 2)
    line(x + w - 28, y + h - 20, x + w - 40, y + h - 8, RED, 2)


def art_gaza(x, y, w, h):
    art_sky(x, y, w, h, (210, 200, 185), (235, 228, 210))
    fill_rect(x + 14, y + 10, 34, h - 14, (150, 140, 125))
    fill_rect(x + 56, y + 18, 30, h - 22, (170, 160, 145))
    triangle(x + 56, y + 18, x + 86, y + 18, x + 71, y + 6, (170, 160, 145))
    fill_rect(x + 100, y + 14, 40, h - 18, (140, 130, 115))
    art_smoke(x + 120, y + 6, 1)
    art_smoke(x + 40, y + 4, 1)


def art_rescue(x, y, w, h):
    art_sky(x, y, w, h, (200, 225, 210), (235, 240, 232))
    fill_rect(x + 12, y + 10, w - 24, h - 16, (46, 125, 50))
    fill_rect(x + 20, y + 16, w - 40, 10, WHITE)
    draw_text(x + 24, y + 18, "EXITO", 1, (46, 125, 50))
    circle(x + w - 34, y + h - 16, 11, GREEN)
    ring(x + w - 34, y + h - 16, 11, WHITE, 2)
    line(x + w - 40, y + h - 16, x + w - 36, y + h - 11, WHITE, 2)
    line(x + w - 36, y + h - 11, x + w - 27, y + h - 21, WHITE, 2)


def art_spain(x, y, w, h):
    art_sky(x, y, w, h, (240, 220, 180), (250, 238, 210))
    fill_rect(x + w // 2 - 34, y + 12, 68, h - 18, (176, 40, 40))
    fill_rect(x + w // 2 - 34, y + 12, 68, 8, (245, 200, 40))
    fill_rect(x + w // 2 - 34, y + h - 14, 68, 8, (245, 200, 40))
    fill_rect(x + w // 2 - 12, y + 4, 24, 8, WHITE)
    rect(x + w // 2 - 12, y + 4, 24, 8, INK, 1)
    draw_text(x + 10, y + h - 12, "VOTE", 1, INK)


ART = {"hormuz": art_hormuz, "tariffs": art_tariffs, "space": art_space,
       "chip": art_chip, "refinery": art_refinery, "refire": art_refire,
       "court": art_court, "pact": art_pact, "cairo": art_cairo,
       "mine": art_mine, "energy": art_energy, "drone": art_drone,
       "gaza": art_gaza, "rescue": art_rescue, "spain": art_spain}


# ------------------------------------------------------------------ layout
def tag_badge(x, y, tag):
    bg = NAVY if tag == "OFFICIAL" else (GREY if tag == "REPORTED" else RED)
    w = text_w(tag, 1) + 10
    fill_rect(x - w, y - 2, w, 11, bg)
    draw_text(x - w + 5, y, tag, 1, WHITE)
    return w


def num_badge(x, y, n, color=NAVY):
    s = str(n)
    circle(x + 10, y + 10, 11, color)
    ring(x + 10, y + 10, 11, WHITE, 1)
    draw_text(x + 10 - (3 if len(s) == 1 else 6), y + 7, s, 1, WHITE)


def hero_card(x, y, w, h, hero):
    fill_rect(x, y, w, h, (255, 253, 246))
    rect(x, y, w, h, CREAM_LINE, 1)
    ax, ay, aw, ah = x + 1, y + 1, w - 2, 148
    ART[hero["art"]](ax, ay, aw, ah)
    num_badge(ax + 6, ay + 6, hero["num"])
    tag_badge(x + w - 8, ay + ah + 12, hero["tag"])
    cy = ay + ah + 6
    draw_text(x + 10, cy, hero["region"], 1, REGION_COLORS[hero["reg"]])
    cy += 12
    cy = text_block(x + 10, cy, hero["title"], 2, INK, w - 20, 17)
    cy += 3
    cy = text_block(x + 10, cy, hero["body"], 1, (52, 50, 46), w - 20, 9)
    cy += 4
    hline(x + 10, cy, w - 20, CREAM_LINE, 1)
    cy += 5
    text_block(x + 10, cy, hero["why"], 1, INK, w - 20, 9)


def story_card(x, y, w, h, card):
    fill_rect(x, y, w, h, (255, 253, 246))
    rect(x, y, w, h, CREAM_LINE, 1)
    ax, ay, aw, ah = x + 1, y + 1, w - 2, 40
    ART[card["art"]](ax, ay, aw, ah)
    num_badge(ax + 4, ay + 4, card["num"], REGION_COLORS[card["reg"]])
    cy = ay + ah + 5
    draw_text(x + 8, cy, card["kicker"], 1, REGION_COLORS[card["reg"]])
    tag_badge(x + w - 6, cy + 2, card["tag"])
    cy += 11
    cy = text_block(x + 8, cy, card["title"], 2, INK, w - 16, 16)
    cy += 2
    text_block(x + 8, cy, card["body"], 1, (52, 50, 46), w - 16, 9)


def draw_map(x, y, w, h):
    fill_rect(x, y, w, h, (255, 253, 246))
    rect(x, y, w, h, CREAM_LINE, 1)
    draw_text(x + 8, y + 6, "WHERE IT HAPPENED", 1, NAVY)
    draw_text(x + 8, y + 16, "Pins = story numbers 1-15.", 1, GREY)
    mx, my, mw, mh = x + 8, y + 28, w - 16, h - 44
    fill_rect(mx, my, mw, mh, (222, 232, 234))
    # stylised continents
    poly([(mx + 8, my + 12), (mx + 50, my + 6), (mx + 90, my + 10),
          (mx + 100, my + 26), (mx + 80, my + 38), (mx + 60, my + 50),
          (mx + 40, my + 45), (mx + 20, my + 38), (mx + 6, my + 24)],
         (216, 201, 169))
    poly([(mx + 85, my + 68), (mx + 105, my + 62), (mx + 120, my + 78),
          (mx + 110, my + 105), (mx + 92, my + 100), (mx + 82, my + 82)],
         (216, 201, 169))
    poly([(mx + 140, my + 12), (mx + 165, my + 6), (mx + 180, my + 14),
          (mx + 170, my + 26), (mx + 148, my + 28), (mx + 138, my + 20)],
         (216, 201, 169))
    poly([(mx + 145, my + 38), (mx + 175, my + 36), (mx + 185, my + 52),
          (mx + 175, my + 80), (mx + 155, my + 78), (mx + 142, my + 58)],
         (216, 201, 169))
    poly([(mx + 185, my + 6), (mx + 260, my + 2), (mx + 300, my + 12),
          (mx + 310, my + 30), (mx + 280, my + 48), (mx + 240, my + 52),
          (mx + 210, my + 40), (mx + 190, my + 24)], (216, 201, 169))
    poly([(mx + 265, my + 98), (mx + 295, my + 94), (mx + 302, my + 108),
          (mx + 280, my + 116), (mx + 266, my + 108)], (216, 201, 169))
    pins = [(1, 222, 60, "ME"), (2, 84, 34, "NAm"), (3, 248, 36, "EAsia"),
            (4, 272, 40, "EAsia"), (5, 200, 44, "ME"), (6, 208, 26, "Europe"),
            (7, 100, 48, "NAm"), (8, 292, 100, "Oceania"),
            (9, 182, 54, "NAfr"), (10, 252, 78, "EAsia"),
            (11, 160, 26, "Europe"), (12, 188, 76, "SSA"),
            (13, 198, 64, "ME"), (14, 88, 64, "LatAm"),
            (15, 146, 44, "Europe")]
    for n, px_, py_, reg in pins:
        cx, cy = mx + px_ - 0, my + py_
        circle(cx, cy, 8, REGION_COLORS[reg])
        ring(cx, cy, 8, WHITE, 1)
        s = str(n)
        draw_text(cx - (3 if len(s) == 1 else 6), cy - 3, s, 1, WHITE)


def draw_also(x, y, w, h):
    fill_rect(x, y, w, h, (255, 253, 246))
    rect(x, y, w, h, CREAM_LINE, 1)
    draw_text(x + 8, y + 6, "ALSO ON WEDNESDAY 25 NOVEMBER - 35 MORE STORIES",
              1, NAVY)
    hline(x + 8, y + 18, w - 16, CREAM_LINE, 1)
    cols = [ALSO[:18], ALSO[18:]]
    for ci, col in enumerate(cols):
        cx = x + 8 + ci * (w // 2)
        cy = y + 19
        for n, txt in col:
            draw_text(cx, cy, str(n), 1, RED)
            draw_text(cx + 20, cy, txt, 1, INK)
            cy += 8
        # separator between columns
        if ci == 0:
            vline(x + w // 2, y + 22, h - 28, CREAM_LINE, 1)


def build():
    fill_bg(PAPER)
    # top bar
    fill_rect(0, 0, W, 20, NAVY)
    draw_text(14, 7, "THE WORLD IN ONE DAY", 1, WHITE)
    draw_text_c(300, 7, 724, "50 STORIES - 10 REGIONS - 21 FIELDS", 1, WHITE)
    # masthead
    draw_text_c(0, 26, W, "Wednesday 25 November 2026", 5, INK)
    hline(14, 68, 996, INK, 2)
    draw_text_c(0, 74, W,
                "Hormuz tankers mined - US tariffs on 14 economies - "
                "Pakistan's first astronaut", 2, RED)
    # region strip
    rx = 14
    seg = 996 // 10
    for name, cnt, key in REGIONS:
        fill_rect(rx, 96, seg - 2, 16, REGION_COLORS[key])
        draw_text_c(rx, 100, seg - 2, "%s %d" % (name, cnt), 1, WHITE)
        rx += seg
    # fields
    draw_text(14, 118, FIELDS_1, 1, GREY)
    draw_text(14, 128, FIELDS_2, 1, GREY)
    # stat strip
    sx = 14
    sw = 996 // 7
    for big, label in STATS:
        fill_rect(sx, 142, sw - 2, 40, (255, 253, 246))
        rect(sx, 142, sw - 2, 40, CREAM_LINE, 1)
        draw_text_c(sx, 146, sw - 2, big, 3, RED if big.startswith(("+", "-")) or big == "20%" else INK)
        draw_text(sx + 6, 170, label, 1, GREY)
        sx += sw
    # heroes: 3 wide cards, big pictorial art
    hx = [14, 350, 686]
    for i, hero in enumerate(HEROES):
        hero_card(hx[i], 188, 324, 256, hero)
    # secondary: 4 wide columns x 3 rows
    for r in range(3):
        for c in range(4):
            card = CARDS[r * 4 + c]
            story_card(14 + c * 250, 448 + r * 116, 244, 110, card)
    # map + also list
    draw_map(14, 796, 330, 164)
    draw_also(352, 796, 658, 164)
    # date check
    fill_rect(14, 964, 996, 38, (255, 253, 246))
    rect(14, 964, 996, 38, RED, 2)
    fill_rect(14, 964, 108, 38, RED)
    draw_text(22, 972, "DATE", 2, WHITE)
    draw_text(22, 988, "CHECK", 2, WHITE)
    text_block(130, 970,
               "Every story above happened or was first reported on Wednesday "
               "25 November 2026 (UTC). Left out as earlier news: Nvidia "
               "reinstates Jensen Huang (Tue 24) - Saudi-led strike on "
               "Hodeidah (Tue 24) - Hungary's Magyar in Kyiv (Tue 24) - "
               "Sinner's knee surgery (Tue 24).",
               1, INK, 868, 9)
    draw_text(14, 1006,
              "OFFICIAL = an authority's own figure or act - REPORTED = press "
              "report - CLAIM = one side's account.",
              1, GREY)
    draw_text(14, 1015,
              "Sources: Al Jazeera, Reuters, AP, AFP, DW, France 24, CNBC, "
              "Yonhap, ABC, Ofgem, ESA. Every drawing original.",
              1, GREY)
    return encode_png(W, H, img)


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if not os.path.isdir(outdir):
        outdir = "."
    data = build()
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
