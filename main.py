"""Front page -- Friday 27 November 2026.

One 1024x1024 newspaper front page summing up the day's world news:
Iranian drones hit a Kuwait air-defence site, the Bangchak refinery
fire in Bangkok, Kim Jong Un's nuclear build-up, Ramaphosa's court
victory, the storm that moved the 100th Macy's parade, and the Cairo
tanker fire.

Pure Python standard library only. It carries its own 5x7 bitmap
font, its own vector drawing and its own PNG writer (zlib + struct),
so it runs in a bare python:3.13-slim container. No network, no
system fonts, no third-party packages. Deterministic: the same input
always produces the same bytes.

Usage:
    python3 main.py            # /output/entry.png if /output exists
    python3 main.py out.png    # writes out.png instead
"""

import math
import os
import struct
import sys
import zlib

PAGE_W = 1024
PAGE_H = 1024

PAPER = (247, 242, 230)
INK = (24, 24, 24)
CRIMSON = (164, 24, 34)
AZURE = (30, 80, 140)
DEEP = (16, 30, 56)
NIGHT = (20, 34, 60)
SAND = (200, 140, 48)
SAND_DARK = (148, 98, 38)
EMBER = (232, 122, 32)
GOLD = (246, 198, 68)
ASH = (122, 122, 116)
ASH_LIGHT = (202, 202, 194)
PALE_SKY = (233, 202, 162)
IRON = (92, 102, 118)
SNOW = (250, 250, 248)
MOON = (245, 230, 178)

# ---------------------------------------------------------------------------
# 5x7 bitmap font. One glyph = 7 rows of 5 bits, "1" paints a cell.
# ---------------------------------------------------------------------------

GLYPHS = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
}


def measure(text, scale):
    """Pixel width of text at the given scale (6 cells per glyph)."""
    if not text:
        return 0
    return len(text) * 6 * scale - scale


def split_lines(text, max_w, scale):
    """Word-wrap text into lines no wider than max_w pixels."""
    out = []
    for chunk in text.split("\n"):
        words = chunk.split(" ")
        current = ""
        for word in words:
            trial = word if not current else current + " " + word
            if measure(trial, scale) <= max_w:
                current = trial
                continue
            if current:
                out.append(current)
            while measure(word, scale) > max_w:
                cut = max_w // (6 * scale)
                out.append(word[:cut])
                word = word[cut:]
            current = word
        if current:
            out.append(current)
    return out


# ---------------------------------------------------------------------------
# Sheet: an RGB canvas with shape and text drawing.
# ---------------------------------------------------------------------------

class Sheet(object):
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.box(0, 0, w, h, bg)

    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = c[0]
            self.px[i + 1] = c[1]
            self.px[i + 2] = c[2]

    def box(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            span = (x1 - x0) * 3
            for k in range(0, span, 3):
                self.px[base + k] = c[0]
                self.px[base + k + 1] = c[1]
                self.px[base + k + 2] = c[2]

    def hline(self, x0, x1, y, c, thick=1):
        lo, hi = min(x0, x1), max(x0, x1)
        for yy in range(y, y + thick):
            for x in range(lo, hi + 1):
                self.put(x, yy, c)

    def vline(self, x, y0, y1, c, thick=1):
        lo, hi = min(y0, y1), max(y0, y1)
        for xx in range(x, x + thick):
            for y in range(lo, hi + 1):
                self.put(xx, y, c)

    def diag(self, x0, y0, x1, y1, c, thick=1):
        """Bresenham line."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            for a in range(thick):
                for b in range(thick):
                    self.put(x + a, y + b, c)
            if x == x1 and y == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.hline(cx - dx, cx + dx, cy + dy, c)

    def ring(self, cx, cy, r, c, thick=1):
        for a in range(360):
            rad = math.radians(a)
            x = int(cx + r * math.cos(rad))
            y = int(cy + r * math.sin(rad))
            for b in range(thick):
                self.put(x + b, y, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        y0 = max(0, min(ys))
        y1 = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y0, y1 + 1):
            xs = []
            for i in range(n):
                x0, yy0 = pts[i]
                x1, yy1 = pts[(i + 1) % n]
                if yy0 == yy1:
                    continue
                if min(yy0, yy1) <= y < max(yy0, yy1):
                    xs.append(x0 + (y - yy0) * (x1 - x0) / (yy1 - yy0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.hline(int(xs[k]), int(xs[k + 1]), y, c)

    def oval(self, cx, cy, rx, ry, c):
        for dy in range(-ry, ry + 1):
            ratio = 1.0 - (dy * dy) / float(ry * ry)
            dx = int(rx * math.sqrt(max(0.0, ratio)))
            self.hline(cx - dx, cx + dx, cy + dy, c)

    def frame(self, x, y, w, h, c, t=2):
        self.box(x, y, w, t, c)
        self.box(x, y + h - t, w, t, c)
        self.box(x, y, t, h, c)
        self.box(x + w - t, y, t, h, c)

    def draw_text(self, s, x, y, scale, c):
        s = s.upper()
        cx = x
        for ch in s:
            g = GLYPHS.get(ch, GLYPHS[" "])
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row[col] == "1":
                        self.box(cx + col * scale, y + r * scale,
                                 scale, scale, c)
            cx += 6 * scale
        return cx

    def draw_center(self, s, cx, y, scale, c):
        x = cx - measure(s, scale) // 2
        self.draw_text(s, x, y, scale, c)

    def draw_para(self, s, x, y, max_w, scale, c, leading=None):
        if leading is None:
            leading = 7 * scale + 4
        yy = y
        for line in split_lines(s, max_w, scale):
            self.draw_text(line, x, yy, scale, c)
            yy += leading
        return yy


# ---------------------------------------------------------------------------
# PNG writer: filter byte 0 per scanline, zlib level 9.
# ---------------------------------------------------------------------------

def _png_chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def png_encode(w, h, px):
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw += px[y * w * 3:(y + 1) * w * 3]
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _png_chunk(b"IHDR", ihdr) +
            _png_chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            _png_chunk(b"IEND", b""))


# ---------------------------------------------------------------------------
# Small pictograms shared by the panels.
# ---------------------------------------------------------------------------

def burst(sh, cx, base_y, w, h):
    """A flame tongue rising from (cx, base_y)."""
    sh.poly([(cx - w // 2, base_y), (cx, base_y - h),
             (cx + w // 2, base_y)], EMBER)
    sh.poly([(cx - w // 4, base_y), (cx, base_y - int(h * 0.62)),
             (cx + w // 4, base_y)], GOLD)
    sh.disc(cx, base_y - h // 5, max(2, w // 8), GOLD)


def puff(sh, cx, cy, r):
    sh.disc(cx, cy, r, ASH)
    sh.disc(cx - r, cy + r // 2, r * 3 // 4, ASH)
    sh.disc(cx + r, cy + r // 2, r * 3 // 4, ASH)
    sh.disc(cx, cy - r, r // 2, ASH_LIGHT)


def tag(sh, x, y, label, scale=2):
    w = measure(label, scale) + 14
    h = 7 * scale + 8
    sh.box(x, y, w, h, CRIMSON)
    sh.draw_text(label, x + 7, y + 4, scale, SNOW)
    return w, h


# ---------------------------------------------------------------------------
# Panels
# ---------------------------------------------------------------------------

def lead_panel(sh, x, y, w, h):
    sh.frame(x, y, w, h, INK, 2)
    ax, ay = x + 16, y + 16
    aw, ah = 540, h - 32
    # --- night sky over the Gulf ---
    sh.box(ax, ay, aw, ah, NIGHT)
    for (sx, sy) in [(40, 26), (120, 60), (210, 30), (300, 70), (380, 40),
                      (470, 26), (520, 80), (90, 110), (250, 120), (430, 110)]:
        sh.box(ax + sx, ay + sy, 3, 3, SNOW)
    sh.disc(ax + 480, ay + 52, 26, MOON)
    sh.disc(ax + 472, ay + 46, 22, NIGHT)
    # desert dunes
    sh.poly([(ax, ay + ah), (ax, ay + ah - 70), (ax + 200, ay + ah - 40),
             (ax + 380, ay + ah - 74), (ax + aw, ay + ah - 44),
             (ax + aw, ay + ah)], SAND_DARK)
    sh.poly([(ax, ay + ah), (ax, ay + ah - 34), (ax + 260, ay + ah - 12),
             (ax + aw, ay + ah - 30), (ax + aw, ay + ah)], SAND)
    # radar station: mast + dish
    mx, my = ax + 150, ay + ah - 96
    sh.box(mx - 4, my - 92, 8, 92, IRON)
    sh.box(mx - 26, my, 52, 8, IRON)
    sh.disc(mx, my - 104, 30, ASH_LIGHT)
    sh.disc(mx, my - 104, 20, ASH)
    sh.diag(mx, my - 104, mx + 58, my - 138, GOLD, 2)
    sh.diag(mx, my - 104, mx + 74, my - 118, GOLD, 2)
    # drone silhouette
    dx, dy = ax + 330, ay + 96
    sh.box(dx - 16, dy - 6, 32, 12, INK)
    sh.hline(dx - 30, dx + 30, dy - 14, INK, 2)
    sh.hline(dx - 30, dx + 30, dy + 14, INK, 2)
    for (px, py) in [(dx - 30, dy - 14), (dx + 30, dy - 14),
                      (dx - 30, dy + 14), (dx + 30, dy + 14)]:
        sh.disc(px, py, 5, INK)
    sh.box(dx - 3, dy + 6, 6, 14, INK)
    # explosion over the station
    ex, ey = ax + 430, ay + 150
    sh.disc(ex, ey, 46, EMBER)
    sh.disc(ex, ey, 30, GOLD)
    sh.disc(ex, ey, 14, SNOW)
    burst(sh, ex - 26, ey - 24, 20, 34)
    burst(sh, ex + 22, ey - 28, 18, 30)
    burst(sh, ex - 2, ey - 40, 20, 38)
    puff(sh, ex - 10, ey - 66, 16)
    puff(sh, ex + 26, ey - 80, 12)
    # --- text column ---
    tx = x + 580
    tw = x + w - 16 - tx
    tag(sh, tx, y + 18, "GULF CRISIS")
    sh.draw_text("DRONES OVER", tx, y + 58, 5, INK)
    sh.draw_text("KUWAIT", tx, y + 104, 5, CRIMSON)
    sh.hline(tx, tx + tw, y + 152, INK, 2)
    sh.draw_para("Iranian drones struck a Kuwait air-defence station "
                 "on Thursday, killing two Italian technicians. "
                 "Italy and Kuwait blame Tehran. Iran denies it.",
                 tx, y + 166, tw, 2, INK)
    sh.draw_text("2 KILLED - 2 WOUNDED", tx, y + 268, 2, CRIMSON)
    sh.draw_text("RHEINMETALL TECHNICIANS", tx, y + 288, 2, INK)
    sh.draw_text("SOURCES: REUTERS - CNN - WSJ", tx, y + 308, 2, ASH)


def mid_panel(sh, x, y, w, h, art, label, head1, head2, body):
    """Row-2 panel: art strip, red tag, two headline lines, body."""
    sh.frame(x, y, w, h, INK, 2)
    art(sh, x + 12, y + 12, w - 24, 58)
    tag(sh, x + 12, y + 78, label)
    sh.draw_text(head1, x + 12, y + 104, 3, INK)
    sh.draw_text(head2, x + 12, y + 124, 3, CRIMSON)
    sh.draw_para(body, x + 12, y + 150, w - 24, 2, INK, leading=15)


def low_panel(sh, x, y, w, h, art, label, head1, head2, body):
    """Row-3 panel: shorter art strip, tag, headlines, body."""
    sh.frame(x, y, w, h, INK, 2)
    art(sh, x + 12, y + 10, w - 24, 44)
    tag(sh, x + 12, y + 60, label)
    sh.draw_text(head1, x + 12, y + 86, 2, INK)
    sh.draw_text(head2, x + 12, y + 102, 2, CRIMSON)
    sh.draw_para(body, x + 12, y + 120, w - 24, 2, INK, leading=14)


def art_refinery(sh, x, y, w, h):
    sh.box(x, y, w, h, PALE_SKY)
    for (tx, twd, th) in [(30, 34, 52), (86, 26, 40), (132, 40, 58)]:
        sh.box(x + tx, y + h - th, twd, th, IRON)
        sh.box(x + tx - 3, y + h - th - 6, twd + 6, 6, INK)
    sh.hline(x + 64, x + 130, y + h - 26, IRON, 4)
    sh.disc(x + 200, y + 40, 22, ASH_LIGHT)
    sh.box(x + 196, y + 40, 8, h - 40, IRON)
    burst(sh, x + 52, y + h - 48, 32, 44)
    burst(sh, x + 150, y + h - 54, 26, 38)
    puff(sh, x + 250, y + 16, 12)
    puff(sh, x + 300, y + 10, 10)


def art_missile(sh, x, y, w, h):
    sh.box(x, y, w, h, DEEP)
    for (sx, sy) in [(30, 18), (90, 40), (160, 14), (240, 34), (330, 20),
                      (400, 44), (60, 52), (280, 50)]:
        sh.box(x + sx, y + sy, 3, 3, SNOW)
    mx, my = x + 210, y + h - 12
    sh.poly([(mx - 9, my), (mx - 9, my - 44), (mx, my - 58),
             (mx + 9, my - 44), (mx + 9, my)], ASH_LIGHT)
    sh.poly([(mx - 9, my - 44), (mx, my - 58), (mx + 9, my - 44)], CRIMSON)
    sh.poly([(mx - 16, my), (mx - 9, my - 12), (mx - 9, my)], CRIMSON)
    sh.poly([(mx + 16, my), (mx + 9, my - 12), (mx + 9, my)], CRIMSON)
    burst(sh, mx, my, 20, 22)
    sh.box(x, y + h - 6, w, 6, INK)


def art_scales(sh, x, y, w, h):
    sh.box(x, y, w, h, PAPER)
    cx = x + w // 2
    sh.box(cx - 3, y + 6, 6, h - 12, INK)
    sh.box(cx - 34, y + h - 8, 68, 6, INK)
    sh.hline(cx - 52, cx + 52, y + 12, INK, 3)
    for sgn in (-1, 1):
        px = cx + sgn * 44
        sh.diag(cx + sgn * 50, y + 12, px, y + 30, INK, 2)
        sh.poly([(px - 16, y + 30), (px + 16, y + 30),
                 (px, y + 44)], SAND)


def art_balloon(sh, x, y, w, h):
    sh.box(x, y, w, h, (168, 190, 214))
    cx = x + w // 2
    sh.oval(cx, y + 22, 46, 20, CRIMSON)
    sh.vline(cx - 22, y + 8, y + 36, SNOW, 2)
    sh.vline(cx + 22, y + 8, y + 36, SNOW, 2)
    sh.box(cx - 8, y + 42, 16, 8, SAND)
    for (rx, ry) in [(20, 8), (60, 20), (110, 6), (160, 22), (210, 10),
                      (250, 26), (40, 34), (140, 38), (220, 40)]:
        sh.diag(x + rx, y + ry, x + rx - 6, y + ry + 10, AZURE, 2)


def art_tanker(sh, x, y, w, h):
    sh.box(x, y, w, h, (214, 196, 168))
    sh.box(x, y + h - 16, w, 16, (70, 70, 70))
    cx = x + w // 2
    sh.box(cx - 70, y + 22, 140, 18, IRON)
    sh.disc(cx - 70, y + 31, 9, INK)
    sh.disc(cx + 70, y + 31, 9, INK)
    sh.disc(cx - 46, y + 44, 7, INK)
    sh.disc(cx + 46, y + 44, 7, INK)
    burst(sh, cx - 30, y + 22, 24, 22)
    burst(sh, cx + 24, y + 22, 20, 18)
    puff(sh, cx + 60, y + 4, 9)


# ---------------------------------------------------------------------------
# Page
# ---------------------------------------------------------------------------

def compose():
    sh = Sheet(PAGE_W, PAGE_H, PAPER)
    # masthead
    sh.draw_center("THE WORLD TODAY", PAGE_W // 2, 20, 8, INK)
    sh.draw_center("FRIDAY 27 NOVEMBER 2026", PAGE_W // 2, 92, 3, INK)
    sh.hline(28, PAGE_W - 28, 122, INK, 2)
    sh.hline(28, PAGE_W - 28, 127, INK, 1)
    # lead story
    lead_panel(sh, 28, 140, 968, 330)
    # second row: three stories
    mid_panel(sh, 28, 482, 312, 230, art_refinery, "THAILAND",
              "BANGKOK", "REFINERY BLAZE",
              "Blast and fire at Bangchak's Phra Khanong refinery "
              "injures nine, three critically.")
    mid_panel(sh, 356, 482, 312, 230, art_missile, "NORTH KOREA",
              "KIM VOWS", "MORE NUKES",
              "Kim tours two nuclear plants and orders more weapons "
              "built, snubbing Trump's offer to meet.")
    mid_panel(sh, 684, 482, 312, 230, art_scales, "SOUTH AFRICA",
              "RAMAPHOSA WINS", "IN COURT",
              "High Court sets aside the Phala Phala report; the "
              "impeachment inquiry ends.")
    # third row: two stories
    low_panel(sh, 28, 724, 476, 158, art_balloon, "USA",
              "STORM STOPS", "MACY'S PARADE",
              "Nor'easter forces the first postponement of the "
              "100th parade.")
    low_panel(sh, 520, 724, 476, 158, art_tanker, "EGYPT",
              "CAIRO TANKER", "FIRE: 31 DEAD",
              "Tanker crash sparks a blaze; 21 hurt, "
              "27 vehicles burned.")
    # footer strip
    sh.hline(28, PAGE_W - 28, 898, INK, 2)
    tag(sh, 28, 912, "ALSO TODAY")
    sh.draw_para("EU LEADERS WEIGH A EUR 1.6 TRILLION BUDGET AND MORE "
                 "AID FOR UKRAINE - FRESH ISRAELI STRIKES HIT GAZA AS "
                 "THE CEASEFIRE STRAINS - CHESS: GUKESH AND SINDAROV "
                 "DRAW MARATHON GAME 3 - INDONESIA SEARCHES FOR MINERS "
                 "TRAPPED IN AN ILLEGAL GOLD MINE - US WEIGHS NEW "
                 "TARIFFS ON INDIA, CHINA AND THE EU",
                 28, 940, PAGE_W - 56, 2, INK)
    return sh


def main(argv):
    if len(argv) > 1:
        out = argv[1]
    elif os.path.isdir("/output"):
        out = "/output/entry.png"
    else:
        out = "out.png"
    sh = compose()
    data = png_encode(PAGE_W, PAGE_H, sh.px)
    d = os.path.dirname(out)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(out, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes)" % (out, len(data)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
