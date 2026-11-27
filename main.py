# World news of Thursday 26 November 2026, drawn as one 1024x1024 PNG.
# Standard library only. Deterministic: no clock, no randomness, no network.
import os
import struct
import zlib

W = 1024
H = 1024

# --- palette ---
BG = (13, 22, 43)
PANEL = (24, 36, 66)
PANEL_EDGE = (58, 82, 140)
WHITE = (245, 248, 255)
MUTE = (168, 186, 220)
GOLD = (255, 197, 66)
RED = (240, 84, 84)
TEAL = (64, 210, 190)
SKY = (96, 165, 250)
ORANGE = (251, 146, 60)
GREEN = (74, 222, 128)
VIOLET = (192, 132, 252)
DARK = (10, 15, 30)

# --- 5x7 bitmap font: each glyph is 7 rows of 5 pixels, '#' = ink ---
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["###..", "#..#.", "#...#", "#...#", "#...#", "#..#.", "###.."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ",": [".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    ";": [".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "/": ["....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."],
    "(": ["...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"],
    ")": ["##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "..##.", "..#..", ".....", "..#.."],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    "%": ["##..#", "##.#.", "...#.", "..#..", ".#...", ".#.##", "#..##"],
}

buf = bytearray(W * H * 3)


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = color[0]
        buf[i + 1] = color[1]
        buf[i + 2] = color[2]


def rect(x0, y0, x1, y1, color):
    x0 = max(0, x0)
    y0 = max(0, y0)
    x1 = min(W - 1, x1)
    y1 = min(H - 1, y1)
    row = bytes(color) * (x1 - x0 + 1)
    for y in range(y0, y1 + 1):
        i = (y * W + x0) * 3
        buf[i:i + len(row)] = row


def frame(x0, y0, x1, y1, color, t=3):
    rect(x0, y0, x1, y0 + t - 1, color)
    rect(x0, y1 - t + 1, x1, y1, color)
    rect(x0, y0, x0 + t - 1, y1, color)
    rect(x1 - t + 1, y0, x1, y1, color)


def circle(cx, cy, r, color):
    for y in range(cy - r, cy + r + 1):
        dy = y - cy
        span = int((r * r - dy * dy) ** 0.5)
        rect(cx - span, y, cx + span, y, color)


def ring(cx, cy, r, color, t=4):
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            d2 = (x - cx) * (x - cx) + (y - cy) * (y - cy)
            if (r - t) * (r - t) <= d2 <= r * r:
                put(x, y, color)


def line(x0, y0, x1, y1, color, t=3):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = x0 + (x1 - x0) * s // steps
        y = y0 + (y1 - y0) * s // steps
        rect(x - t // 2, y - t // 2, x + t // 2, y + t // 2, color)


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, color, scale=2):
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch, FONT["?"])
        for gy in range(7):
            row = glyph[gy]
            for gx in range(5):
                if row[gx] == "#":
                    rect(cx + gx * scale, y + gy * scale,
                         cx + gx * scale + scale - 1,
                         y + gy * scale + scale - 1, color)
        cx += 6 * scale
    return cx


def draw_center(cx, y, s, color, scale=2):
    return draw_text(cx - text_w(s, scale) // 2, y, s, color, scale)


def wrap(s, max_chars):
    words = s.split(" ")
    lines = []
    cur = ""
    for w in words:
        trial = w if cur == "" else cur + " " + w
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# --- tiny icons, drawn with shapes only ---
def icon_flame(cx, cy):
    circle(cx, cy + 8, 16, ORANGE)
    circle(cx, cy - 4, 11, GOLD)
    rect(cx - 3, cy - 24, cx + 3, cy - 8, GOLD)


def icon_balloon(cx, cy):
    circle(cx, cy - 8, 17, SKY)
    rect(cx - 2, cy + 9, cx + 2, cy + 14, WHITE)
    line(cx - 8, cy + 22, cx - 2, cy + 14, WHITE, 2)
    line(cx + 8, cy + 22, cx + 2, cy + 14, WHITE, 2)
    rect(cx - 8, cy + 22, cx + 8, cy + 28, ORANGE)


def icon_mine(cx, cy):
    line(cx - 20, cy + 18, cx, cy - 14, GOLD, 4)
    line(cx, cy - 14, cx + 20, cy + 18, GOLD, 4)
    line(cx - 20, cy + 18, cx + 20, cy + 18, GOLD, 4)
    circle(cx, cy + 2, 6, WHITE)


def icon_ship(cx, cy):
    rect(cx - 22, cy + 8, cx + 22, cy + 16, TEAL)
    rect(cx - 14, cy - 2, cx + 6, cy + 8, WHITE)
    rect(cx + 8, cy - 8, cx + 16, cy + 8, RED)
    line(cx - 26, cy + 22, cx + 26, cy + 22, SKY, 3)


def icon_chip(cx, cy):
    rect(cx - 15, cy - 15, cx + 15, cy + 15, GREEN)
    rect(cx - 7, cy - 7, cx + 7, cy + 7, DARK)
    for d in (-10, 0, 10):
        rect(cx + d - 2, cy - 23, cx + d + 2, cy - 15, GREEN)
        rect(cx + d - 2, cy + 15, cx + d + 2, cy + 23, GREEN)
        rect(cx - 23, cy + d - 2, cx - 15, cy + d + 2, GREEN)
        rect(cx + 15, cy + d - 2, cx + 23, cy + d + 2, GREEN)


def icon_bolt(cx, cy):
    rect(cx - 2, cy - 24, cx + 10, cy - 2, GOLD)
    rect(cx - 10, cy - 2, cx + 4, cy + 2, GOLD)
    rect(cx - 8, cy + 2, cx + 4, cy + 24, GOLD)


ICONS = {
    "flame": icon_flame,
    "balloon": icon_balloon,
    "mine": icon_mine,
    "ship": icon_ship,
    "chip": icon_chip,
    "bolt": icon_bolt,
}

# Six stories first reported on Thursday 26 November 2026.
# region, accent, icon, big stat, headline, subline, detail line
STORIES = [
    ("EGYPT", RED, "flame", "31 DEAD",
     "TANKER BLAST KILLS 31",
     "Cairo ring road fire",
     "Suspect held; answers demanded"),
    ("USA", SKY, "balloon", "100TH",
     "MACY'S PARADE POSTPONED",
     "First time ever; now Saturday",
     "Storm winds ground balloons"),
    ("INDONESIA", GOLD, "mine", "13 + 13",
     "GOLD MINE FLOOD",
     "Bogor: 13 dead, 13 missing",
     "325 rescuers in 100m shafts"),
    ("SAUDI ARABIA", TEAL, "ship", "RED SEA",
     "HOUTHI STRIKES HIT PORTS",
     "Jizan hit; Jeddah drone downed",
     "Missiles to Riyadh intercepted"),
    ("TECH", GREEN, "chip", "AI CHIPS",
     "NVIDIA HALTS AI SHIPMENTS",
     "To MY SG TH ID after US curbs",
     "Dow 50,183; Nvidia fell 3.9%"),
    ("UKRAINE", VIOLET, "bolt", "GRID ALERT",
     "KYIV WARNS OF MASS STRIKE",
     "Russia targets the power grid",
     "Power restored in 6 regions"),
]


def card(x, y, w, h, story):
    region, accent, icon, stat, head, sub, detail = story
    rect(x, y, x + w, y + h, PANEL)
    frame(x, y, x + w, y + h, PANEL_EDGE, 3)
    rect(x, y, x + w, y + 34, accent)
    draw_text(x + 16, y + 9, region, DARK, 2)
    ICONS[icon](x + 52, y + 98)
    draw_text(x + 92, y + 68, stat, accent, 3)
    hy = y + 122
    for ln in wrap(head, 24)[:2]:
        draw_text(x + 16, hy, ln, WHITE, 2)
        hy += 20
    for ln in wrap(sub, 30)[:2]:
        draw_text(x + 16, hy + 2, ln, MUTE, 2)
        hy += 20
    rect(x + 16, hy + 6, x + 76, hy + 8, accent)
    for ln in wrap(detail, 30)[:2]:
        draw_text(x + 16, hy + 16, ln, GOLD, 2)
        hy += 20
    rect(x, y + h - 6, x + w, y + h, accent)


def build():
    rect(0, 0, W - 1, H - 1, BG)
    # header
    draw_center(W // 2, 34, "WORLD NEWS", WHITE, 6)
    draw_center(W // 2, 92, "THURSDAY 26 NOVEMBER 2026", GOLD, 3)
    rect(212, 124, 812, 127, GOLD)
    draw_center(W // 2, 138, "ONE DAY. SIX STORIES.", MUTE, 2)
    # cards: 2 columns x 3 rows
    cw = 452
    chh = 236
    x0 = 34
    y0 = 172
    gap = 20
    for i, story in enumerate(STORIES):
        col = i % 2
        row = i // 2
        card(x0 + col * (cw + gap), y0 + row * (chh + gap), cw, chh, story)
    # footer
    fy = y0 + 3 * chh + 2 * gap + 18
    draw_center(W // 2, fy, "SOURCES: REUTERS - AP - FT - NPR", MUTE, 2)
    draw_center(W // 2, fy + 24, "26 NOV 2026", WHITE, 2)


def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(buf[y * W * 3:(y + 1) * W * 3])
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        c += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return c

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def main():
    build()
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes())


if __name__ == "__main__":
    main()
