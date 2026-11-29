#!/usr/bin/env python3
"""news-image-20261128: one-day world news poster for Saturday 28 November 2026.

Deterministic Python 3 stdlib-only renderer. Draws a bold newspaper
front page: a red masthead, a black date band naming the day, and eight
story cards (one per consequential story of 28 Nov 2026) with a
geometric pictogram each. Writes entry.png (1024x1024, RGB) to the
output directory. Two runs produce byte-identical output.
"""
import os
import struct
import zlib
from binascii import crc32

W, H = 1024, 1024

# ---------------------------------------------------------------- font
# 6 wide x 8 tall glyphs. Each glyph is 8 strings of 6 chars, '#' = ink.
FONT = {
    'A': (".####.", "#....#", "#....#", "#....#", "######", "#....#", "#....#", "#....#"),
    'B': ("#####.", "#....#", "#....#", "#####.", "#....#", "#....#", "#....#", "#####."),
    'C': (".####.", "#....#", "#.....", "#.....", "#.....", "#.....", "#....#", ".####."),
    'D': ("#####.", "#....#", "#....#", "#....#", "#....#", "#....#", "#....#", "#####."),
    'E': ("######", "#.....", "#.....", "#####.", "#.....", "#.....", "#.....", "######"),
    'F': ("######", "#.....", "#.....", "#####.", "#.....", "#.....", "#.....", "#....."),
    'G': (".####.", "#....#", "#.....", "#..###", "#....#", "#....#", "#....#", ".###.#"),
    'H': ("#....#", "#....#", "#....#", "######", "#....#", "#....#", "#....#", "#....#"),
    'I': (".####.", "...#..", "...#..", "...#..", "...#..", "...#..", "...#..", ".####."),
    'J': ("..####", "....#.", "....#.", "....#.", "....#.", "....#.", "#...#.", ".###.."),
    'K': ("#....#", "#...#.", "#..#..", "###...", "#..#..", "#...#.", "#....#", "#....#"),
    'L': ("#.....", "#.....", "#.....", "#.....", "#.....", "#.....", "#.....", "######"),
    'M': ("#....#", "##..##", "#.#..#", "#.#..#", "#..#.#", "#....#", "#....#", "#....#"),
    'N': ("#....#", "##...#", "#.#..#", "#..#.#", "#...##", "#....#", "#....#", "#....#"),
    'O': (".####.", "#....#", "#....#", "#....#", "#....#", "#....#", "#....#", ".####."),
    'P': ("#####.", "#....#", "#....#", "#####.", "#.....", "#.....", "#.....", "#....."),
    'Q': (".####.", "#....#", "#....#", "#....#", "#.#..#", "#..#.#", "#...#.", "..##.#"),
    'R': ("#####.", "#....#", "#....#", "#####.", "#..#..", "#...#.", "#....#", "#....#"),
    'S': (".####.", "#....#", "#.....", ".####.", ".....#", ".....#", "#....#", ".####."),
    'T': ("######", "...#..", "...#..", "...#..", "...#..", "...#..", "...#..", "...#.."),
    'U': ("#....#", "#....#", "#....#", "#....#", "#....#", "#....#", "#....#", ".####."),
    'V': ("#....#", "#....#", "#....#", "#....#", "#....#", ".#..#.", ".#..#.", "..##.."),
    'W': ("#....#", "#....#", "#....#", "#....#", "#.#..#", "#.#..#", "##..##", "#....#"),
    'X': ("#....#", "#....#", ".#..#.", "..##..", "..##..", ".#..#.", "#....#", "#....#"),
    'Y': ("#....#", "#....#", ".#..#.", "..##..", "...#..", "...#..", "...#..", "...#.."),
    'Z': ("######", ".....#", "....#.", "...#..", "..#...", ".#....", "#.....", "######"),
    '0': (".####.", "#...##", "#..#.#", "#.#..#", "##...#", "#....#", "#....#", ".####."),
    '1': ("...#..", "..##..", ".#.#..", "...#..", "...#..", "...#..", "...#..", ".####."),
    '2': (".####.", "#....#", ".....#", "....#.", "...#..", "..#...", ".#....", "######"),
    '3': ("#####.", "....#.", "....#.", ".####.", "....#.", "....#.", "#....#", ".####."),
    '4': ("...#..", "..##..", ".#.#..", "#..#..", "######", "...#..", "...#..", "...#.."),
    '5': ("######", "#.....", "#.....", "#####.", "....#.", "....#.", "#....#", ".####."),
    '6': (".####.", "#....#", "#.....", "#####.", "#....#", "#....#", "#....#", ".####."),
    '7': ("######", ".....#", "....#.", "...#..", "...#..", "..#...", "..#...", "..#..."),
    '8': (".####.", "#....#", "#....#", ".####.", "#....#", "#....#", "#....#", ".####."),
    '9': (".####.", "#....#", "#....#", "#....#", ".#####", ".....#", "#....#", ".####."),
    ' ': ("......", "......", "......", "......", "......", "......", "......", "......"),
    '.': ("......", "......", "......", "......", "......", "......", "..##..", "..##.."),
    ',': ("......", "......", "......", "......", "......", "..##..", "..#...", ".#...."),
    ':': ("......", "..##..", "..##..", "......", "..##..", "..##..", "......", "......"),
    ';': ("......", "..##..", "..##..", "......", "..##..", "..#...", ".#....", "......"),
    '-': ("......", "......", "......", "######", "......", "......", "......", "......"),
    '!': ("...#..", "...#..", "...#..", "...#..", "...#..", "...#..", "......", "...#.."),
    '?': (".####.", "#....#", ".....#", "....#.", "...#..", "......", "...#..", "...#.."),
    "'": ("...#..", "...#..", "..#...", "......", "......", "......", "......", "......"),
    '(': ("....#.", "...#..", "..#...", "..#...", "..#...", "..#...", "...#..", "....#."),
    ')': (".#....", "..#...", "...#..", "...#..", "...#..", "...#..", "..#...", ".#...."),
    '/': (".....#", "....#.", "....#.", "...#..", "..#...", ".#....", "#.....", "#....."),
    '%': ("##...#", "##..#.", "....#.", "...#..", "..#...", ".#..##", "#...##", "......"),
    '$': ("...#..", ".####.", "#.#.#.", ".###..", "..#.#.", "#...#.", ".####.", "...#.."),
    '&': (".###..", "#...#.", "#...#.", ".#.#..", "..#...", ".#.#.#", "#..#.#", ".##..#"),
    '+': ("......", "...#..", "...#..", ".#####", "...#..", "...#..", "......", "......"),
    '=': ("......", "......", "######", "......", "######", "......", "......", "......"),
    '*': ("......", ".#..#.", "..##..", "######", "..##..", ".#..#.", "......", "......"),
}

def text_width(s, scale):
    return len(s) * 7 * scale - scale

def wrap_words(text, max_w, scale):
    """Greedy word wrap; returns list of lines, each <= max_w px."""
    words = text.split(' ')
    lines, cur = [], ''
    for word in words:
        trial = word if not cur else cur + ' ' + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def _set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self._set(xx, yy, c)

    def line(self, x0, y0, x1, y1, c, thick=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            for t in range(thick):
                self._set(x0 + t, y0, c)
                self._set(x0, y0 + t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self._set(xx, yy, c)

    def ring(self, cx, cy, r, c, thick=2):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
                if r - thick < d <= r:
                    self._set(xx, yy, c)

    def poly(self, pts, c):
        """Scanline fill of a simple polygon (list of (x, y))."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(int(xs[k]), int(xs[k + 1]) + 1):
                    self._set(x, y, c)

    def glyph(self, ch, x, y, scale, c):
        rows = FONT.get(ch.upper(), FONT['?'])
        for r, row in enumerate(rows):
            for col, bit in enumerate(row):
                if bit == '#':
                    self.rect(x + col * scale, y + r * scale, scale, scale, c)

    def text(self, s, x, y, scale, c, align='l'):
        s = s.upper()
        if align == 'c':
            x -= text_width(s, scale) // 2
        elif align == 'r':
            x -= text_width(s, scale)
        for ch in s:
            self.glyph(ch, x, y, scale, c)
            x += 7 * scale

    def para(self, text, x, y, max_w, scale, c, leading):
        lines = wrap_words(text, max_w, scale)
        for i, ln in enumerate(lines):
            self.text(ln, x, y + i * leading, scale, c)
        return len(lines)

# ---------------------------------------------------------------- colours
NAVY = bytes((14, 27, 46))
RED = bytes((200, 16, 46))
DARKRED = bytes((140, 10, 30))
BLACK = bytes((10, 10, 12))
PAPER = bytes((247, 244, 236))
INK = bytes((16, 20, 28))
GREY = bytes((52, 58, 70))
YELLOW = bytes((255, 196, 0))
TEAL = bytes((0, 128, 128))
BLUE = bytes((30, 80, 180))
ORANGE = bytes((230, 110, 0))
GREEN = bytes((20, 130, 60))
PURPLE = bytes((110, 60, 160))
BROWN = bytes((120, 70, 20))

# ---------------------------------------------------------------- stories
# (tag, accent, headline, deck, pictogram)
STORIES = [
    ("ASIA - BLAST", ORANGE,
     "BLAST BESIDE SCHOOL KILLS 10",
     "Depot blast in Asadabad, Kunar, kills at least 10 pupils and injures about 110.",
     "blast"),
    ("EUROPE - DRONES", BLUE,
     "RUSSIA CLAIMS 1,246 DRONES DOWNED",
     "Russia claims 1,246 Ukrainian drones downed overnight, a record; Kyiv says 162 fired.",
     "drone"),
    ("MIDDLE EAST - MISSILE", RED,
     "SAUDIS STOP MISSILE AIMED AT RIYADH",
     "Saudi defences stop a Houthi cruise missile aimed at Riyadh, third type fired in 72 hours.",
     "missile"),
    ("MIDDLE EAST - AID", TEAL,
     "ISRAELI STRIKE KILLS TWO MSF STAFF",
     "Two MSF aid workers die outside a Gaza City clinic; 17 of its staff now killed in Gaza.",
     "cross"),
    ("ASIA - VOTE", PURPLE,
     "TAIWAN VOTES AS CHINA SENDS WARPLANES",
     "Taiwan votes in local polls and a nuclear vote; China sends 33 warplanes, 8 ships.",
     "ballot"),
    ("OCEANIA - ELECTION", GREEN,
     "CONSERVATIVES SWEEP VICTORIA",
     "Landslide win ends 12 years of Labor rule in Victoria, Australia.",
     "bars"),
    ("AFRICA - JUSTICE", BROWN,
     "CULT LEADER GUILTY OF 123 DEATHS",
     "Cult leader Mackenzie guilty over 123 followers told to fast to death in Kenya.",
     "gavel"),
    ("S. AMERICA - LAW", DARKRED,
     "TRIBUNAL REJECTS FALKLANDS OIL BAN BID",
     "Judges vote 18-3 against Argentina's bid to halt Sea Lion oil drilling.",
     "scales"),
]

# ---------------------------------------------------------------- pictograms
def draw_icon(cv, kind, x, y, s, accent):
    """Geometric pictogram inside an s x s box at (x, y)."""
    cx, cy = x + s // 2, y + s // 2
    if kind == "blast":
        import math
        pts = []
        for i in range(24):
            ang = i * math.pi / 12
            r = s * 0.48 if i % 2 == 0 else s * 0.20
            pts.append((int(cx + r * math.cos(ang)), int(cy + r * math.sin(ang))))
        cv.poly(pts, YELLOW)
        cv.disc(cx, cy, s // 8, RED)
    elif kind == "drone":
        cv.rect(cx - 14, cy - 6, 28, 12, INK)
        cv.disc(cx - 20, cy - 12, 7, accent)
        cv.disc(cx + 20, cy - 12, 7, accent)
        cv.disc(cx - 20, cy + 12, 7, accent)
        cv.disc(cx + 20, cy + 12, 7, accent)
        cv.line(cx - 14, cy - 4, cx - 20, cy - 12, INK, 2)
        cv.line(cx + 14, cy - 4, cx + 20, cy - 12, INK, 2)
        cv.line(cx - 14, cy + 4, cx - 20, cy + 12, INK, 2)
        cv.line(cx + 14, cy + 4, cx + 20, cy + 12, INK, 2)
        cv.disc(cx, cy, 4, RED)
    elif kind == "missile":
        cv.line(cx - 16, cy + 16, cx + 12, cy - 12, INK, 7)
        cv.poly([(cx + 24, cy - 24), (cx + 6, cy - 12), (cx + 12, cy - 6)], accent)
        cv.poly([(cx - 16, cy + 16), (cx - 28, cy + 10), (cx - 10, cy + 28)], accent)
        cv.poly([(cx - 18, cy + 18), (cx - 32, cy + 24), (cx - 24, cy + 32)], ORANGE)
        cv.disc(cx - 26, cy + 26, 4, YELLOW)
    elif kind == "cross":
        cv.disc(cx, cy, s // 2 - 4, RED)
        cv.rect(cx - 7, cy - 20, 14, 40, PAPER)
        cv.rect(cx - 20, cy - 7, 40, 14, PAPER)
    elif kind == "ballot":
        cv.rect(cx - 24, cy - 6, 48, 32, accent)
        cv.rect(cx - 24, cy - 6, 48, 6, INK)
        cv.line(cx - 12, cy + 12, cx - 2, cy + 22, RED, 4)
        cv.line(cx - 2, cy + 22, cx + 18, cy - 8, RED, 4)
        cv.rect(cx - 28, cy + 26, 56, 6, INK)
    elif kind == "bars":
        cv.rect(cx - 26, cy + 8, 12, 20, accent)
        cv.rect(cx - 8, cy - 4, 12, 32, GREEN)
        cv.rect(cx + 10, cy - 18, 12, 46, YELLOW)
        cv.line(cx - 30, cy + 28, cx + 28, cy + 28, INK, 3)
    elif kind == "gavel":
        cv.line(cx - 20, cy + 20, cx + 12, cy - 12, BROWN, 5)
        cv.line(cx + 2, cy - 24, cx + 24, cy - 2, INK, 11)
        cv.line(cx - 4, cy - 18, cx + 18, cy + 4, INK, 11)
        cv.rect(cx - 28, cy + 24, 56, 5, BROWN)
    elif kind == "scales":
        cv.line(cx, cy - 26, cx, cy + 26, INK, 3)
        cv.line(cx - 26, cy - 22, cx + 26, cy - 22, INK, 3)
        cv.line(cx - 26, cy - 22, cx - 34, cy + 2, INK, 2)
        cv.line(cx - 26, cy - 22, cx - 18, cy + 2, INK, 2)
        cv.line(cx + 26, cy - 22, cx + 18, cy + 2, INK, 2)
        cv.line(cx + 26, cy - 22, cx + 34, cy + 2, INK, 2)
        cv.poly([(cx - 38, cy + 2), (cx - 14, cy + 2), (cx - 26, cy + 14)], accent)
        cv.poly([(cx + 14, cy + 2), (cx + 38, cy + 2), (cx + 26, cy + 14)], accent)
        cv.rect(cx - 22, cy + 26, 44, 5, INK)

# ---------------------------------------------------------------- page
def build():
    cv = Canvas(W, H, NAVY)
    # Masthead: red band + date band.
    cv.rect(0, 0, W, 100, RED)
    cv.text("THE WORLD IN ONE DAY", W // 2, 26, 5, PAPER, 'c')
    cv.rect(0, 100, W, 68, BLACK)
    cv.text("SATURDAY - 28 NOVEMBER 2026", W // 2, 118, 4, YELLOW, 'c')
    # Grid of story cards.
    mx, my, gap = 24, 182, 16
    cw = (W - 2 * mx - gap) // 2
    ch = 187
    for idx, (tag, accent, head, deck, icon) in enumerate(STORIES):
        col, row = idx % 2, idx // 2
        x = mx + col * (cw + gap)
        y = my + row * (ch + gap)
        cv.rect(x, y, cw, ch, PAPER)
        cv.rect(x, y, 10, ch, accent)
        cv.text(tag, x + 22, y + 12, 1, accent)
        draw_icon(cv, icon, x + cw - 92, y + 8, 76, accent)
        hl = wrap_words(head, cw - 22 - 100, 3)
        for i, ln in enumerate(hl[:3]):
            cv.text(ln, x + 22, y + 36 + i * 27, 3, INK)
        dy = y + 36 + min(len(hl), 3) * 27 + 4
        dl = wrap_words(deck, cw - 44, 2)
        for i, ln in enumerate(dl[:3]):
            cv.text(ln, x + 22, dy + i * 19, 2, GREY)
    # Footer.
    cv.text("SOURCES: REUTERS - AP - BBC - AL JAZEERA - MSF - 28 NOVEMBER 2026",
            W // 2, 988, 1, PAPER, 'c')
    return cv

# ---------------------------------------------------------------- PNG out
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    return out + struct.pack(">I", crc32(kind + data) & 0xFFFFFFFF)

def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw.extend(cv.px[y * cv.w * 3:(y + 1) * cv.w * 3])
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)

def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(outdir, exist_ok=True)
    except OSError:
        outdir = "."
    write_png(build(), os.path.join(outdir, "entry.png"))

if __name__ == "__main__":
    main()
