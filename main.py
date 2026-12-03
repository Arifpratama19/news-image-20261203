#!/usr/bin/env python3
"""THE WORLD TODAY -- 3 December 2026.

A newspaper front page summing up Thursday 3 December 2026 in one
1024x1024 PNG. Pure Python 3.13 standard library: own 5x7 bitmap font,
own PNG encoder (zlib + struct), own vector scenes. Deterministic:
every run writes byte-identical output. No network, no clock, no
randomness, no system fonts, no PIL.
"""

import os
import struct
import sys
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- font
# 5x7 bitmap glyphs. Each glyph is 7 rows of 5 bits ("1" = ink).
# Written from scratch for this entry.
FONT = {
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
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    "q": ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11100", "01000", "01000", "01001", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
}

FONT.update({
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
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "^": ("00100", "01010", "10001", "00000", "00000", "00000", "00000"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    "\\": ("10000", "01000", "01000", "00100", "00010", "00010", "00001"),
    "~": ("00000", "00000", "01001", "10110", "00000", "00000", "00000"),
})

# ---------------------------------------------------------------- palette
WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
INK = (26, 26, 26)
RED = (178, 34, 28)
DARKRED = (140, 20, 16)
GREY = (110, 110, 110)
LIGHT = (238, 238, 236)
SKY = (178, 214, 235)
SEA = (38, 98, 150)
DEEPSEA = (18, 64, 110)
SAND = (226, 205, 160)
SUN = (240, 190, 60)
ORANGE = (232, 110, 30)
STEEL = (90, 100, 112)
DARK = (48, 52, 58)
GREEN = (46, 110, 66)
BROWN = (122, 84, 52)

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg=WHITE):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        r, g, b = c
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = r, g, b

    def rect(self, x, y, w, h, c, t=1):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def hline(self, x, y, w, c, t=1):
        self.fill_rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill_rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5)
            self.fill_rect(cx - dx, yy, 2 * dx + 1, 1, c)

    def triangle(self, x0, y0, x1, y1, x2, y2, c):
        # Filled triangle by scanlines.
        pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        def interp(y, p, q):
            if q[1] == p[1]:
                return p[0]
            return p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1])
        for y in range(ay, cy + 1):
            if y < by:
                xa = interp(y, (ax, ay), (bx, by))
            else:
                xa = interp(y, (bx, by), (cx, cy))
            xb = interp(y, (ax, ay), (cx, cy))
            if xa > xb:
                xa, xb = xb, xa
            self.fill_rect(int(xa), y, int(xb) - int(xa) + 1, 1, c)

    def poly(self, pts, c):
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            self.line(x0, y0, x1, y1, c)

    def fill_poly(self, pts, c):
        # Scanline fill for a simple polygon.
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
                self.fill_rect(int(xs[j]), y, int(xs[j + 1]) - int(xs[j]) + 1, 1, c)


def png_bytes(cv):
    """Encode the canvas as a deterministic RGB PNG (filter 0)."""
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


# ---------------------------------------------------------------- text
def text_width(s, scale):
    return len(s) * (6 * scale) - scale


def draw_char(cv, x, y, ch, scale, color):
    glyph = FONT.get(ch)
    if glyph is None:
        glyph = FONT["?"]
    for row in range(7):
        bits = glyph[row]
        for col in range(5):
            if bits[col] == "1":
                cv.fill_rect(x + col * scale, y + row * scale,
                             scale, scale, color)


def draw_text(cv, x, y, s, scale, color, bold=False):
    cx = x
    for ch in s:
        draw_char(cv, cx, y, ch, scale, color)
        if bold:
            draw_char(cv, cx + 1, y, ch, scale, color)
        cx += 6 * scale
    return cx


def draw_centered(cv, cx, y, s, scale, color, bold=False):
    draw_text(cv, cx - text_width(s, scale) // 2, y, s, scale, color, bold)


def wrap_text(s, max_chars):
    """Greedy word wrap into lines of at most max_chars characters."""
    words = s.split(" ")
    lines = []
    cur = ""
    for w in words:
        if not cur:
            cur = w
        elif len(cur) + 1 + len(w) <= max_chars:
            cur += " " + w
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_para(cv, x, y, s, scale, color, max_chars, max_lines=None,
              line_h=None, bold=False):
    lines = wrap_text(s, max_chars)
    if max_lines is not None:
        lines = lines[:max_lines]
    if line_h is None:
        line_h = 7 * scale + 2 * scale
    for i, ln in enumerate(lines):
        draw_text(cv, x, y + i * line_h, ln, scale, color, bold)
    return y + len(lines) * line_h


# ---------------------------------------------------------------- scenes
def scene_sea(cv, x, y, w, h):
    """Scene 1: capsized migrant boat off Mauritania."""
    cv.fill_rect(x, y, w, h, SKY)
    cv.disc(x + w - 42, y + 30, 20, SUN)
    cv.fill_rect(x, y + h - 58, w, 58, SEA)
    cv.fill_rect(x, y + h - 44, w, 10, DEEPSEA)
    cv.fill_rect(x, y + h - 22, w, 8, DEEPSEA)
    # waves
    for wx in range(x + 6, x + w - 20, 34):
        cv.line(wx, y + h - 52, wx + 12, y + h - 56, WHITE)
        cv.line(wx + 12, y + h - 56, wx + 24, y + h - 52, WHITE)
    for wx in range(x + 14, x + w - 20, 40):
        cv.line(wx, y + h - 16, wx + 12, y + h - 20, WHITE)
        cv.line(wx + 12, y + h - 20, wx + 24, y + h - 16, WHITE)
    # tilted capsized hull
    cv.fill_poly([(x + 60, y + h - 66), (x + 250, y + h - 78),
                  (x + 262, y + h - 58), (x + 74, y + h - 46)], BROWN)
    cv.fill_rect(x + 96, y + h - 92, 90, 8, DARK)
    cv.line(x + 120, y + h - 92, x + 112, y + h - 118, DARK)
    cv.line(x + 160, y + h - 94, x + 168, y + h - 116, DARK)
    # people in the water
    for px, py in [(x + 42, y + h - 40), (x + 286, y + h - 34),
                   (x + 300, y + h - 52)]:
        cv.disc(px, py, 4, DARK)
        cv.fill_rect(px - 6, py + 4, 12, 5, ORANGE)
    # distant rescue ship
    cv.fill_rect(x + w - 96, y + h - 96, 70, 14, STEEL)
    cv.fill_rect(x + w - 84, y + h - 112, 26, 16, WHITE)
    cv.line(x + w - 70, y + h - 112, x + w - 70, y + h - 128, STEEL)


def scene_drone(cv, x, y, w, h):
    """Scene 2: drone strike over a Ukrainian city at dusk."""
    cv.fill_rect(x, y, w, h, (232, 168, 120))
    cv.fill_rect(x, y + h - 46, w, 46, DARK)
    # skyline
    for bx, bw, bh in [(0, 34, 26), (40, 26, 38), (72, 44, 20),
                       (122, 30, 34), (158, 40, 24), (204, 30, 40),
                       (240, 46, 18), (292, 28, 30)]:
        cv.fill_rect(x + bx, y + h - 46 - bh, bw, bh, (30, 32, 40))
    for wx in range(x + 8, x + w - 8, 22):
        cv.fill_rect(wx, y + h - 40, 4, 5, SUN)
    # explosion burst
    ex, ey = x + 96, y + 58
    for dx, dy in [(0, -26), (0, 26), (-26, 0), (26, 0),
                   (-18, -18), (18, -18), (-18, 18), (18, 18)]:
        cv.line(ex, ey, ex + dx, ey + dy, ORANGE)
    cv.disc(ex, ey, 16, SUN)
    cv.disc(ex, ey, 9, ORANGE)
    cv.disc(ex, ey, 4, RED)
    # smoke
    cv.disc(ex - 30, ey - 26, 10, (90, 90, 92))
    cv.disc(ex - 18, ey - 34, 12, (110, 110, 112))
    cv.disc(ex + 4, ey - 38, 9, (90, 90, 92))
    # drone
    dx, dy = x + w - 84, y + 40
    cv.fill_rect(dx - 14, dy - 5, 28, 10, DARK)
    cv.fill_rect(dx - 26, dy - 8, 10, 3, STEEL)
    cv.fill_rect(dx + 16, dy - 8, 10, 3, STEEL)
    cv.fill_rect(dx - 26, dy + 5, 10, 3, STEEL)
    cv.fill_rect(dx + 16, dy + 5, 10, 3, STEEL)
    cv.disc(dx, dy, 3, RED)


def scene_tanker(cv, x, y, w, h):
    """Scene 3: LNG carrier struck in the Strait of Hormuz."""
    cv.fill_rect(x, y, w, h, SKY)
    cv.disc(x + 40, y + 28, 18, SUN)
    cv.fill_rect(x, y + h - 40, w, 40, SEA)
    cv.fill_rect(x, y + h - 30, w, 8, DEEPSEA)
    for wx in range(x + 10, x + w - 20, 36):
        cv.line(wx, y + h - 14, wx + 12, y + h - 18, WHITE)
        cv.line(wx + 12, y + h - 18, wx + 24, y + h - 14, WHITE)
    # tanker hull
    cv.fill_rect(x + 24, y + h - 78, w - 48, 40, (150, 40, 30))
    cv.fill_rect(x + 24, y + h - 78, w - 48, 6, DARKRED)
    cv.triangle(x + w - 24, y + h - 78, x + w - 24, y + h - 38,
                x + w - 2, y + h - 58, (150, 40, 30))
    # spherical LNG tanks
    for tx in (x + 70, x + 130, x + 190):
        cv.disc(tx, y + h - 82, 24, WHITE)
        cv.disc(tx, y + h - 82, 24, WHITE)
        cv.rect(tx - 24, y + h - 106, 48, 48, STEEL, 2)
    # bridge tower
    cv.fill_rect(x + w - 66, y + h - 118, 34, 40, WHITE)
    cv.fill_rect(x + w - 66, y + h - 112, 34, 5, STEEL)
    cv.fill_rect(x + w - 66, y + h - 100, 34, 5, STEEL)
    # smoke plume from the hit
    cv.disc(x + 130, y + h - 130, 14, (70, 70, 72))
    cv.disc(x + 118, y + h - 148, 18, (95, 95, 97))
    cv.disc(x + 138, y + h - 164, 12, (120, 120, 122))
    cv.disc(x + 130, y + h - 118, 8, ORANGE)
    cv.disc(x + 130, y + h - 112, 5, SUN)


def scene_flood(cv, x, y, w, h):
    """Scene 4: El Nino floods and mudslides in California."""
    cv.fill_rect(x, y, w, h, (150, 168, 186))
    # storm clouds
    for cx, cy, r in [(x + 50, y + 26, 26), (x + 110, y + 18, 32),
                      (x + 180, y + 28, 26), (x + 250, y + 20, 30)]:
        cv.disc(cx, cy, r, (96, 104, 112))
    cv.fill_rect(x, y + 34, w, 16, (96, 104, 112))
    # rain
    for rx in range(x + 8, x + w - 8, 26):
        cv.line(rx, y + 56, rx - 6, y + 76, (210, 224, 232))
        cv.line(rx + 12, y + 84, rx + 6, y + 104, (210, 224, 232))
    # hillside
    cv.fill_poly([(x, y + h - 60), (x + w // 2, y + h - 96),
                  (x + w, y + h - 60), (x + w, y + h), (x, y + h)], GREEN)
    # house
    hx, hy = x + 40, y + h - 108
    cv.fill_rect(hx, hy, 84, 52, (214, 186, 140))
    cv.triangle(hx - 6, hy, hx + 42, hy - 26, hx + 90, hy, DARKRED)
    cv.fill_rect(hx + 34, hy + 22, 16, 30, DARK)
    cv.fill_rect(hx + 10, hy + 10, 14, 12, SKY)
    cv.fill_rect(hx + 60, hy + 10, 14, 12, SKY)
    # mudslide streak
    cv.fill_poly([(hx + 96, hy + 30), (hx + 128, hy + 26),
                  (hx + 150, y + h - 30), (hx + 110, y + h - 30)],
                 (146, 110, 74))
    # flood water
    cv.fill_rect(x, y + h - 34, w, 34, DEEPSEA)
    cv.fill_rect(x, y + h - 26, w, 6, SEA)
    for wx in range(x + 10, x + w - 20, 38):
        cv.line(wx, y + h - 12, wx + 12, y + h - 16, WHITE)
        cv.line(wx + 12, y + h - 16, wx + 24, y + h - 12, WHITE)
    # half-submerged car
    cx, cy = x + w - 96, y + h - 44
    cv.fill_rect(cx, cy, 64, 14, RED)
    cv.fill_rect(cx + 12, cy - 10, 36, 12, RED)
    cv.disc(cx + 14, cy + 14, 6, DARK)
    cv.disc(cx + 50, cy + 14, 6, DARK)


# ---------------------------------------------------------------- stories
# Every story: (headline incl. region tag, summary). All events happened
# or were first reported on Thursday 3 December 2026, verified against
# news reports of the day. Summaries end with the date of the story.
LEAD_HEADLINE = "OVER 100 FEARED DEAD AS MIGRANT BOAT SINKS OFF MAURITANIA"
LEAD_SUMMARY = ("A boat carrying about 300 migrants from Senegal capsizes "
                "off Nouadhibou. The IOM says 100+ are presumed dead. - 3 DEC")

# (headline, summary) for the three illustrated scenes.
SCENES = [
    ("UKRAINE: RUSSIAN STRIKES KILL AT LEAST 17 - 3 DEC",
     "Six die at a Kharkiv bus station; eight in Kyiv."),
    ("HORMUZ: LNG CARRIER HIT BY PROJECTILE - 3 DEC",
     "Tanker with two Indians aboard struck in the strait."),
    ("CALIFORNIA: STORM LEAVES MUDSLIDE THREAT - 3 DEC",
     "Record rain floods LA; two dead, 100+ rescued."),
]

# Column stories: 41, in reading order.
STORIES = [
    ("POLAND: SEEKS NATO HELP",
     "After three Russian missiles hit Poland, Warsaw asks allies for help over Ukraine. - 3 DEC"),
    ("USA: GUN-BAN CASE HEARD",
     "Supreme Court hears arguments on state assault-rifle bans; justices appear split. - 3 DEC"),
    ("USA: EPSTEIN BILL TO TRUMP",
     "Senate passes bill forcing release of more Epstein files; it now awaits the president. - 3 DEC"),
    ("USA: EXECUTION CAN PROCEED",
     "Appeals court clears firing-squad execution of Fort Hood gunman Nidal Hasan. - 3 DEC"),
    ("USA: NVIDIA CHIEF GRILLED",
     "Jensen Huang faces House questions on how Nvidia AI chips reached China. - 3 DEC"),
    ("USA: $1.5TN DEFENCE PUSH",
     "President seeks a $1.5 trillion defence budget, citing China's record military spending. - 3 DEC"),
    ("USA: GOLD RISES",
     "Gold up 1.1% to $3,645 an ounce as US private payrolls rise by 76,000. - 3 DEC"),
    ("USA: FAA ADMITS LAPSE",
     "Duffy says oversight of contractor L3Harris fell short before the 13 Nov ground stop. - 3 DEC"),
    ("USA: STOCK BAN PLANNED",
     "Jeffries says a ban on Congress trading stocks will be among the first bills in January. - 3 DEC"),
    ("USA: OHIO SEAT FLIPS",
     "Lucas County adds 2,567 ballots, flipping Ohio House District 44 to the Democrats. - 3 DEC"),
    ("USA: COLORADO SNOW WARNING",
     "Winter storm warning for the Front Range: up to 10 inches of snow, gusts of 50 mph. - 3 DEC"),
    ("CHINA: KIM ENDS VISIT",
     "Kim Jong Un meets Xi Jinping in Beijing on his first state visit to China. - 3 DEC"),
    ("JAPAN: CHINA AIR PATROLS",
     "H-6 bomber and Y-9 planes fly over the East China Sea; Japan scrambles jets. - 3 DEC"),
    ("DUTCH: FAULTS CHIP CURBS",
     "Dutch PM calls US plan to tighten ASML exports to China 'extremely unwise'. - 3 DEC"),
    ("GERMANY: SPACE SHIELD PLAN",
     "Berlin plans a 6.7bn euro space defence package for the armed forces. - 3 DEC"),
    ("NATO: SPILLOVER WARNING",
     "US secretary warns of 'unimaginable' dangers as NATO ministers meet in Brussels. - 3 DEC"),
    ("ESTONIA: BORDER SHUT",
     "All road crossings with Russia closed for at least six months, citing sabotage. - 3 DEC"),
    ("FRANCE: AI ALLIANCE FORMED",
     "Airbus, ASML, Mistral, SAP and Siemens pledge joint AI projects in Paris. - 3 DEC"),
    ("UK: SUMMONS CHINA ENVOY",
     "London protests over an alleged stun-baton threat to protesters. - 3 DEC"),
    ("ISRAEL: RAZES 6 OUTPOSTS",
     "Rare West Bank crackdown after settler attacks on Palestinians. - 3 DEC"),
    ("ISRAEL: DEAL SEALED",
     "Ex-general seals coalition deals with Bennett, moving closer to replacing Netanyahu. - 3 DEC"),
    ("SYRIA: CLEARED FOR US AID",
     "US clears Syria to receive military assistance, a step towards normalising ties. - 3 DEC"),
    ("SAUDI: DOWNS HOUTHI DRONES",
     "Air defences intercept drones near Riyadh and the south, the coalition says. - 3 DEC"),
    ("QATAR: DEFENCE PACT SEALED",
     "Saudi Arabia and Qatar sign a defence pact as Trump drops the push for an Iran deal. - 3 DEC"),
    ("SUDAN: UAE QUITS TALKS",
     "Abu Dhabi pulls out of US-led talks as efforts to end the war falter. - 3 DEC"),
    ("LEBANON: ADVISER HELD",
     "Bassam Hassan extradited from Lebanon over the 2013 sarin attack near Damascus. - 3 DEC"),
    ("LIBYA: AN-26 PLANE CRASHES",
     "Plane linked to Russian-backed Haftar forces comes down, reports say. - 3 DEC"),
    ("NIGERIA: BANDITS KILL 40",
     "Gunmen raid villages in recent incursions; hundreds are reported missing. - 3 DEC"),
    ("INDIA: DEBATES SEAT REFORM",
     "Rajya Sabha takes up delimitation bills and 33% women's reservation. - 3 DEC"),
    ("DHAKA: WARNS OPPOSITION",
     "Tarique Rahman urges resistance to the banned party as Hasina's return nears. - 3 DEC"),
    ("PAKISTAN: INFLATION 9.74%",
     "IMF to decide on 11 December on $1.21bn in fresh funding for Pakistan. - 3 DEC"),
    ("URUGUAY: SUMMIT OPENS",
     "Lula presses bloc unity in Montevideo as Argentina and Uruguay go solo. - 3 DEC"),
    ("PARAGUAY: SCANDAL CHARGES",
     "Leticia Ocampos charged with money laundering in the Ueno Bank scandal. - 3 DEC"),
    ("CHILE: ARRESTS 14 RUNNERS",
     "French athletes held for trespassing at a protected archaeological site. - 3 DEC"),
    ("CARIBBEAN: SIX KILLED",
     "US military says six died in a strike on an alleged drug boat in the Caribbean. - 3 DEC"),
    ("ECUADOR: FLOODS KILL 34",
     "Floods swamp Piura and Manta; Peru's president calls off a Colombia trip. - 3 DEC"),
    ("AI: OPENAI PASSES TEST",
     "OpenAI models pass the UK's toughest cybersecurity test, reports say. - 3 DEC"),
    ("MARKETS: STOCKS RALLY",
     "Nikkei and Kospi extend gains; yen past 160 to the dollar; Brent near $95.50. - 3 DEC"),
    ("CHESS: GUKESH HALTS STREAK",
     "Game 7 draw at the World Chess Championship; Sindarov leads 4.5-2.5. - 3 DEC"),
    ("BASEBALL: LOCKOUT BEGINS",
     "League locks out players after failing to agree a new deal in a salary-cap fight. - 3 DEC"),
    ("WHO: MEASLES STATUS LOST",
     "US, Mexico and Bolivia lose measles-free status; WHO counts 72,000 deaths in 2025. - 3 DEC"),
    ("SPAIN: BOARDS TANKER",
     "Frigate boards the tanker Soufia 1 in the Arabian Sea in a first. - 3 DEC"),
    ("SCIENCE: ANCIENT MOUNTAINS",
     "Scientists find traces of a mountain range bigger than any on Earth today. - 3 DEC"),
    ("SENEGAL: TIKTOK WARNING",
     "Dakar asks TikTok to remove migrant-boat videos amid deaths at sea. - 3 DEC"),
]

TICKER = ("MARKETS: GOLD $3,645.29/OZ +1.1% - BRENT $95.50 - DOLLAR 160.67 YEN "
          "- DOW +0.6% - NASDAQ -0.5% - S&P 500 FLAT")


# ---------------------------------------------------------------- page
def story_block_height(headline, summary, col_chars=26, sum_chars=52):
    hl = len(wrap_text(headline, col_chars))
    sl = len(wrap_text(summary, sum_chars))
    return hl * 15 + sl * 8 + 2


def draw_story(cv, x, y, headline, summary):
    """One column story: bold headline (scale 2) + summary (scale 1)."""
    y = draw_para(cv, x, y, headline, 2, INK, 26, line_h=15, bold=True)
    y = draw_para(cv, x, y + 1, summary, 1, INK, 52, line_h=8)
    return y + 2


def build_page():
    cv = Canvas(W, H)
    # Masthead
    draw_centered(cv, W // 2, 12, "THE WORLD TODAY", 6, INK, bold=True)
    cv.hline(20, 60, W - 40, INK, 3)
    cv.hline(20, 65, W - 40, INK, 1)
    draw_centered(cv, W // 2, 74,
                  "THURSDAY, 3 DECEMBER 2026 - 48 STORIES FROM 38 REGIONS AND BEATS",
                  2, INK, bold=True)
    cv.hline(20, 96, W - 40, INK, 1)
    # Lead story
    draw_text(cv, 20, 106, "LEAD STORY - WEST AFRICA", 2, RED, bold=True)
    draw_para(cv, 20, 128, LEAD_HEADLINE, 3, INK, 34, line_h=25, bold=True)
    draw_para(cv, 20, 184, LEAD_SUMMARY, 2, INK, 52, line_h=18)
    scene_sea(cv, 652, 106, 352, 140)
    draw_text(cv, 652, 252, "THE CAPSIZED BOAT OFF NOUADHIBOU, MAURITANIA - 3 DEC",
              1, GREY)
    cv.hline(20, 272, W - 40, INK, 1)
    # Illustrated scenes row
    scene_fns = [scene_drone, scene_tanker, scene_flood]
    for i, fn in enumerate(scene_fns):
        sx = 20 + i * 332
        fn(cv, sx, 282, 320, 110)
        head, summ = SCENES[i]
        draw_text(cv, sx, 398, head, 1, INK, bold=True)
        draw_text(cv, sx, 409, summ, 1, INK)
    cv.hline(20, 424, W - 40, INK, 1)
    # Columns of stories, flowed left to right.
    col_x = [20, 352, 684]
    col_top = 436
    col_bottom = 950
    ci = 0
    cy = col_top
    for headline, summary in STORIES:
        h = story_block_height(headline, summary)
        if cy + h > col_bottom:
            ci += 1
            if ci > 2:
                raise SystemExit("column overflow: stories do not fit")
            cy = col_top
        cy = draw_story(cv, col_x[ci], cy, headline, summary)
    # Ticker + footer
    cv.hline(20, 962, W - 40, INK, 1)
    draw_text(cv, 20, 972, TICKER, 1, INK)
    cv.hline(20, 990, W - 40, INK, 1)
    draw_centered(cv, W // 2, 998,
                  "THE WORLD TODAY - ONE DAY'S WORLD NEWS - 3 DECEMBER 2026",
                  1, GREY)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if len(sys.argv) > 1:
        out_path = sys.argv[1]
    else:
        out_path = os.path.join(out_dir, "entry.png")
    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    cv = build_page()
    data = png_bytes(cv)
    with open(out_path, "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
