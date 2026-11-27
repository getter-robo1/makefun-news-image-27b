#!/usr/bin/env python3
"""THE WORLD TODAY -- one-page newspaper of Friday 27 November 2026.

Draws a 1024x1024 front page with a hand-built 5x7 bitmap font and a
hand-written PNG encoder. Standard library only: no Pillow, no system
fonts, no network. Deterministic: the same bytes on every run.
"""

import hashlib
import math
import os
import struct
import sys
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 227)   # warm newsprint
INK = (24, 24, 24)        # near-black text
PANEL = (255, 253, 246)   # panel paper, a touch brighter
RED = (168, 35, 42)       # masthead rule / kickers
BLUE = (31, 78, 121)      # dateline / captions
SKY = (178, 205, 224)
SKY_DARK = (52, 84, 122)
SAND = (216, 196, 154)
SEA = (122, 164, 192)
GREY = (120, 120, 116)
DARK_GREY = (74, 74, 72)
ORANGE = (224, 122, 32)
FLAME = (240, 178, 44)
SMOKE = (150, 150, 146)
GREEN = (46, 110, 66)
GOLD = (198, 158, 54)

# ------------------------------------------------- 5x7 bitmap font (mine)
# Each glyph is 7 rows of 5 cells; '#' is ink, '.' is empty. Only the
# characters the page needs are defined; anything else draws blank.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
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
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".....", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".#...", ".#..."),
    "'": ("..#..", "..#..", "..#..", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "&": (".##..", "#..#.", "#.#..", ".#...", ".#.#.", "#..#.", ".##.#"),
    "%": ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    "=": (".....", ".....", ".###.", ".....", ".###.", ".....", "....."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "*": (".....", ".....", ".###.", ".###.", ".###.", ".....", "....."),
}

BLANK = (".....", ".....", ".....", ".....", ".....", ".....", ".....")


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def wrap_words(text, max_w, scale):
    """Greedy word wrap; returns a list of lines fitting max_w pixels."""
    lines = []
    for raw in text.split("\n"):
        words = raw.split(" ")
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


# ------------------------------------------------------------------ canvas
class Page:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def fill(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def rect(self, x, y, w, h, color, t=1):
        self.fill(x, y, w, t, color)
        self.fill(x, y + h - t, w, t, color)
        self.fill(x, y, t, h, color)
        self.fill(x + w - t, y, t, h, color)

    def hline(self, x, y, w, color, t=1):
        self.fill(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.fill(x, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.fill(x0 - t // 2, y0 - t // 2, t, t, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill(cx - dx, yy, 2 * dx + 1, 1, color)

    def half_disc(self, cx, cy, r, color):
        # upper half of a disc (dome)
        for yy in range(cy - r, cy + 1):
            dy = yy - cy
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill(cx - dx, yy, 2 * dx + 1, 1, color)

    def triangle(self, p0, p1, p2, color):
        pts = sorted((p0, p1, p2), key=lambda p: p[1])
        (x0, y0), (x1, y1), (x2, y2) = pts
        if y0 == y2:
            return
        def span(y, xa, ya, xb, yb):
            if yb == ya:
                return None
            return xa + (xb - xa) * (y - ya) / (yb - ya)
        for y in range(y0, y2 + 1):
            if y < y1:
                a = span(y, x0, y0, x1, y1)
                b = span(y, x0, y0, x2, y2)
            else:
                a = span(y, x1, y1, x2, y2)
                b = span(y, x0, y0, x2, y2)
            if a is None or b is None:
                continue
            xa, xb = int(min(a, b)), int(max(a, b))
            self.fill(xa, y, xb - xa + 1, 1, color)

    def poly(self, pts, color):
        # scanline fill for a simple polygon
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (x1 - x0) * (y - y0) / (y1 - y0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.fill(int(xs[j]), y, int(xs[j + 1]) - int(xs[j]) + 1, 1, color)

    # ------------------------------------------------------------ text
    def glyph(self, x, y, ch, scale, color):
        rows = FONT.get(ch, BLANK)
        for r, row in enumerate(rows):
            for c, cell in enumerate(row):
                if cell == "#":
                    self.fill(x + c * scale, y + r * scale, scale, scale, color)

    def text(self, x, y, s, scale, color):
        # the bitmap font only carries capitals, so everything is set
        # in caps, newspaper style
        s = s.upper()
        cx = x
        for ch in s:
            self.glyph(cx, y, ch, scale, color)
            cx += 6 * scale
        return cx

    def centred(self, y, s, scale, color, cx_mid=512):
        self.text(cx_mid - text_width(s, scale) // 2, y, s, scale, color)

    def block(self, x, y, s, scale, color, max_w, leading=4):
        lines = wrap_words(s, max_w, scale)
        yy = y
        for ln in lines:
            self.text(x, yy, ln, scale, color)
            yy += 7 * scale + leading
        return yy


# -------------------------------------------------------------- PNG writer
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(page, path):
    raw = bytearray()
    stride = page.w * 3
    for y in range(page.h):
        raw.append(0)  # filter: none
        raw += page.px[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", page.w, page.h, 8, 2, 0, 0, 0)
    blob = b"\x89PNG\r\n\x1a\n"
    blob += _chunk(b"IHDR", ihdr)
    blob += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    blob += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(blob)
    return blob


# ------------------------------------------------------------------- art
def burst(p, cx, cy, r, color):
    """Starburst: 12 spikes around a centre disc."""
    for k in range(12):
        a = k * 30.0
        dx = int(r * math.cos(math.radians(a)))
        dy = int(r * math.sin(math.radians(a)))
        tip = (cx + dx, cy + dy)
        a2 = a + 15
        dx2 = int(r * 0.45 * math.cos(math.radians(a2)))
        dy2 = int(r * 0.45 * math.sin(math.radians(a2)))
        p.triangle((cx, cy), tip, (cx + dx2, cy + dy2), color)
    p.disc(cx, cy, int(r * 0.45), color)


def art_kuwait(p, x, y, w, h):
    # Gulf sky, city silhouette, radar dome, drone trail, explosion.
    p.fill(x, y, w, int(h * 0.55), SKY)
    p.fill(x, y + int(h * 0.55), w, h - int(h * 0.55), SAND)
    p.disc(x + w - 70, y + 42, 26, (244, 214, 130))
    p.fill(x, y + int(h * 0.55) - 34, w, 34, (96, 110, 122))
    for bx, bw, bh in ((30, 46, 52), (92, 30, 38), (136, 54, 60), (206, 34, 44)):
        p.fill(x + bx, y + int(h * 0.55) - bh, bw, bh, (70, 84, 96))
    # radar tower + dome
    tx = x + 300
    p.fill(tx - 8, y + 96, 16, h - 150, DARK_GREY)
    p.half_disc(tx, y + 96, 44, GREY)
    p.line(tx, y + 96, tx, y + 44, DARK_GREY, 3)
    p.disc(tx, y + 42, 5, RED)
    # drone + dashed trail
    dx, dy = x + 96, y + 66
    for i in range(0, 46, 9):
        p.fill(dx - 8 - i, dy - 1, 5, 2, INK)
    p.poly([(dx, dy - 7), (dx + 12, dy), (dx, dy + 7), (dx - 12, dy)], INK)
    # explosion over the site
    ex, ey = x + 150, y + int(h * 0.62)
    burst(p, ex, ey, 52, ORANGE)
    burst(p, ex, ey, 30, FLAME)
    p.disc(ex, ey, 13, RED)
    for sx, sy, sr in ((ex - 44, ey - 46, 16), (ex + 46, ey - 40, 13),
                       (ex + 58, ey + 18, 15), (ex - 52, ey + 26, 12)):
        p.disc(sx, sy, sr, SMOKE)
    p.fill(x, y + h - 22, w, 22, (196, 172, 128))
    p.fill(x, y + h - 22, w, 2, DARK_GREY)


def art_bangkok(p, x, y, w, h):
    p.fill(x, y, w, h, (238, 214, 178))
    p.fill(x, y + int(h * 0.62), w, h - int(h * 0.62), (120, 116, 108))
    # storage tanks
    for tx in (14, 108, 202):
        p.fill(x + tx, y + 58, 74, h - 58 - 26, (196, 200, 204))
        p.half_disc(x + tx + 37, y + 58, 37, (150, 154, 158))
        p.rect(x + tx, y + 58, 74, h - 58 - 26, DARK_GREY, 2)
    # flames on the middle tank
    fx = x + 145
    p.triangle((fx - 26, y + 62), (fx, y + 6), (fx + 26, y + 62), ORANGE)
    p.triangle((fx - 14, y + 62), (fx, y + 24), (fx + 14, y + 62), FLAME)
    p.triangle((x + 52, y + 66), (x + 66, y + 34), (x + 80, y + 66), ORANGE)
    for sx, sy, sr in ((x + 60, y + 26, 14), (x + 150, y + 12, 18),
                       (x + 205, y + 30, 12), (x + 250, y + 16, 15)):
        p.disc(sx, sy, sr, SMOKE)
    p.fill(x, y + h - 12, w, 12, DARK_GREY)


def art_korea(p, x, y, w, h):
    p.fill(x, y, w, h, SKY_DARK)
    for sx, sy in ((30, 18), (90, 34), (160, 14), (230, 30), (270, 16)):
        p.fill(x + sx, y + sy, 3, 3, (240, 240, 220))
        p.fill(x + sx + 1, y + sy - 3, 1, 9, (240, 240, 220))
        p.fill(x + sx - 3, y + sy + 1, 9, 1, (240, 240, 220))
    # mountains
    p.poly([(x, y + h), (x + 70, y + 46), (x + 150, y + h)], (38, 62, 88))
    p.poly([(x + 110, y + h), (x + 210, y + 58), (x + w, y + h)], (30, 50, 74))
    p.fill(x, y + h - 18, w, 18, (24, 40, 60))
    # missile on its launcher
    mx = x + w // 2 + 40
    p.fill(mx - 34, y + h - 26, 68, 8, DARK_GREY)
    p.fill(mx - 7, y + 34, 14, h - 60, (228, 228, 222))
    p.triangle((mx - 7, y + 34), (mx + 7, y + 34), (mx, y + 12), RED)
    p.poly([(mx - 7, y + h - 44), (mx - 22, y + h - 26),
            (mx - 7, y + h - 26)], RED)
    p.poly([(mx + 7, y + h - 44), (mx + 22, y + h - 26),
            (mx + 7, y + h - 26)], RED)
    p.fill(mx - 2, y + 52, 4, 10, INK)
    for sx, sy, sr in ((mx - 30, y + h - 30, 12), (mx + 26, y + h - 26, 10),
                       (mx - 6, y + h - 18, 14)):
        p.disc(sx, sy, sr, SMOKE)


def art_safrica(p, x, y, w, h):
    p.fill(x, y, w, h, (232, 222, 196))
    # courthouse: pediment, columns, steps
    cx = x + w // 2
    p.triangle((cx - 118, y + 44), (cx + 118, y + 44), (cx, y + 8), (176, 160, 128))
    p.disc(cx, y + 32, 9, GOLD)
    p.fill(x + 22, y + 44, w - 44, 8, (176, 160, 128))
    for col in range(4):
        colx = x + 34 + col * 64
        p.fill(colx, y + 52, 18, h - 52 - 26, (244, 240, 228))
        p.rect(colx, y + 52, 18, h - 52 - 26, DARK_GREY, 1)
    p.fill(x + 22, y + h - 26, w - 44, 8, (176, 160, 128))
    p.fill(x + 10, y + h - 18, w - 20, 8, (150, 134, 102))
    p.fill(x, y + h - 10, w, 10, (120, 106, 80))
    # scales of justice above the roofline
    p.line(cx, y + 52, cx, y + 66, INK, 2)


def art_macys(p, x, y, w, h):
    p.fill(x, y, w, h, (206, 220, 232))
    # storm cloud
    for cx, cy, r in ((44, 34, 24), (76, 24, 28), (112, 34, 24), (146, 28, 20)):
        p.disc(x + cx, y + cy, r, (104, 112, 124))
    p.fill(x + 20, y + 34, 150, 22, (104, 112, 124))
    # rain
    for rx in range(10, w - 6, 22):
        p.line(x + rx, y + 62, x + rx - 8, y + 88, (90, 110, 140), 2)
    # balloon + string
    bx, by = x + w - 52, y + 92
    p.disc(bx, by, 26, RED)
    p.disc(bx - 8, by - 6, 8, (200, 90, 96))
    p.line(bx, by + 26, bx + 6, y + h - 8, INK, 1)
    p.line(bx, by + 26, bx - 14, y + h - 8, INK, 1)
    # confetti
    for cx, cy, col in ((30, 108, RED), (58, 120, GOLD), (86, 104, BLUE),
                        (120, 122, GREEN), (150, 110, ORANGE), (20, 132, BLUE)):
        p.fill(x + cx, y + cy, 7, 4, col)
    p.fill(x, y + h - 8, w, 8, (150, 158, 168))


def art_cairo(p, x, y, w, h):
    p.fill(x, y, w, h, (226, 208, 172))
    p.fill(x, y + 26, w, 12, (150, 140, 120))
    # road in perspective
    p.poly([(x + 78, y + 38), (x + w - 78, y + 38),
            (x + w - 8, y + h), (x + 8, y + h)], (64, 64, 64))
    for i in range(4):
        yy = y + 48 + i * 26
        ww = 4 + i * 3
        p.fill(x + w // 2 - ww // 2, yy, ww, 10, (240, 220, 120))
    # tanker + cars
    p.fill(x + 96, y + 92, 62, 26, (200, 200, 196))
    p.disc(x + 108, y + 120, 8, INK)
    p.disc(x + 146, y + 120, 8, INK)
    p.fill(x + 30, y + 118, 34, 16, RED)
    p.fill(x + 150, y + 122, 30, 14, BLUE)
    # fire and smoke over the tanker
    p.triangle((x + 108, y + 92), (x + 126, y + 52), (x + 144, y + 92), ORANGE)
    p.triangle((x + 116, y + 92), (x + 126, y + 66), (x + 136, y + 92), FLAME)
    for sx, sy, sr in ((x + 104, y + 44, 13), (x + 140, y + 36, 16),
                       (x + 170, y + 48, 11)):
        p.disc(sx, sy, sr, SMOKE)


# ------------------------------------------------------------------ layout
def kicker_head_body(p, x, y, w, kick, head, body, head_scale=2):
    p.text(x, y, kick, 2, RED)
    yy = y + 20
    for ln in wrap_words(head, w, head_scale):
        p.text(x, yy, ln, head_scale, INK)
        yy += 7 * head_scale + 3
    yy += 2
    p.block(x, yy, body, 2, INK, w, leading=3)
    return yy


def build():
    p = Page(W, H, PAPER)
    # outer frame
    p.rect(8, 8, W - 16, H - 16, INK, 3)

    # ---------------------------------------------------------- masthead
    p.centred(30, "THE WORLD TODAY", 5, INK)
    p.hline(24, 96, W - 48, RED, 4)
    p.hline(24, 104, W - 48, INK, 2)
    p.centred(114, "FRIDAY 27 NOVEMBER 2026", 2, BLUE)

    # ------------------------------------------------------- lead: Kuwait
    lx, ly, lw, lh = 24, 140, 976, 280
    p.fill(lx, ly, lw, lh, PANEL)
    p.rect(lx, ly, lw, lh, INK, 3)
    ax, ay, aw, ah = lx + 14, ly + 14, 452, 226
    art_kuwait(p, ax, ay, aw, ah)
    p.rect(ax, ay, aw, ah, INK, 2)
    p.text(ax, ay + ah + 8, "AN AIR-DEFENCE SITE AFTER THE STRIKE", 2, BLUE)
    tx = lx + 486
    tw = lw - 486 - 16
    p.text(tx, ly + 16, "KUWAIT * LEAD STORY", 2, RED)
    yy = ly + 40
    for ln in wrap_words("DRONES HIT KUWAIT AIR DEFENCES", tw, 3):
        p.text(tx, yy, ln, 3, INK)
        yy += 24
    yy += 4
    p.text(tx, yy, "TWO ITALIAN TECHNICIANS KILLED", 2, RED)
    yy += 24
    yy = p.block(tx, yy,
                 "Iranian drones struck a Kuwaiti air-defence site, killing "
                 "two Italian technicians working for Rheinmetall Italia and "
                 "wounding two more. Tehran denied responsibility.",
                 2, INK, tw, leading=3)
    p.text(tx, yy + 10, "SOURCES: REUTERS, CNN, WSJ", 2, BLUE)

    # ---------------------------------------------- middle row: three panels
    my, mh = 436, 254
    mw = 314
    mxs = (24, 355, 686)
    mids = [
        ("BANGKOK", "REFINERY BLAST IN BANGKOK",
         "Blast and fire at the Bangchak refinery in Bangkok hurt nine, "
         "three critically. All units shut down.",
         art_bangkok),
        ("NORTH KOREA", "KIM ORDERS MORE NUCLEAR ARMS",
         "Kim Jong Un toured two nuclear plants and ordered more weapons, "
         "a day after snubbing Trump's offer to meet.",
         art_korea),
        ("SOUTH AFRICA", "RAMAPHOSA CASE FALLS",
         "The Western Cape High Court set aside the Phala Phala report, "
         "ending the case against President Ramaphosa.",
         art_safrica),
    ]
    for (mx, (kick, head, body, art)) in zip(mxs, mids):
        p.fill(mx, my, mw, mh, PANEL)
        p.rect(mx, my, mw, mh, INK, 3)
        ax, ay, aw, ah = mx + 10, my + 10, mw - 20, 88
        art(p, ax, ay, aw, ah)
        p.rect(ax, ay, aw, ah, INK, 2)
        kicker_head_body(p, mx + 12, my + 108, mw - 24, kick, head, body)

    # ---------------------------------------------- bottom row: two panels
    by, bh = 706, 178
    bw = 480
    bxs = (24, 520)
    bots = [
        ("UNITED STATES", "STORM DELAYS MACY'S PARADE",
         "A nor'easter pushed the 100th Macy's Thanksgiving Parade to "
         "Saturday, the first delay in its history.",
         art_macys),
        ("EGYPT", "CAIRO RING ROAD CRASH KILLS 31",
         "A tanker crash on Cairo's ring road killed 31 people, injured "
         "21 and set 27 vehicles ablaze.",
         art_cairo),
    ]
    for (bx, (kick, head, body, art)) in zip(bxs, bots):
        p.fill(bx, by, bw, bh, PANEL)
        p.rect(bx, by, bw, bh, INK, 3)
        ax, ay, aw, ah = bx + 10, by + 10, 176, bh - 20
        art(p, ax, ay, aw, ah)
        p.rect(ax, ay, aw, ah, INK, 2)
        kicker_head_body(p, bx + 198, by + 14, bw - 210, kick, head, body)

    # ---------------------------------------------------------- footer strip
    fy = 900
    p.fill(24, fy, 976, 100, (232, 226, 208))
    p.rect(24, fy, 976, 100, INK, 3)
    p.text(40, fy + 12, "ALSO TODAY", 2, RED)
    p.hline(40, fy + 34, 944, INK, 1)
    p.block(40, fy + 42,
            "EU agrees a EUR 1.6 trillion budget and Ukraine aid * Israeli "
            "strikes in Gaza * Gukesh and Sindarov draw game 3 * Search for "
            "miners at an illegal gold mine in Indonesia * US plans tariffs "
            "on India, China and the EU",
            2, INK, 944, leading=3)
    return p


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    page = build()
    blob = write_png(page, path)
    print("wrote %s (%d bytes) sha256=%s"
          % (path, len(blob), hashlib.sha256(blob).hexdigest()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
