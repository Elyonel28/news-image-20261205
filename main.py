#!/usr/bin/env python3
"""news-image-20261205: draws a one-page newspaper front page summing up
Saturday 5 December 2026 in a single 1024x1024 PNG.

Pure Python 3.13 standard library: hand-written PNG encoder (zlib +
struct), hand-drawn 5x7 bitmap font, all artwork drawn from geometric
primitives. No network, no randomness, fully deterministic output.

Output: writes entry.png into MAKEFUN_OUTPUT_DIR if set, else /output,
else the current working directory. File mode is set to 0644.
"""

import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 230)
INK = (20, 20, 20)
RED = (176, 42, 30)
BLUE = (30, 74, 122)
GRAY = (107, 101, 88)
PANEL = (255, 255, 255)
PANEL2 = (239, 232, 216)
GOLD = (198, 148, 32)
GREEN = (46, 110, 60)
SKY = (178, 214, 235)
SEA = (52, 110, 158)
ROCK = (128, 124, 116)
ROCK_D = (96, 92, 84)

# ------------------------------------------------------------- bitmap font
# 5x7 glyphs, each row a 5-char string of "1"/"0".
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
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
}

CHAR_W, CHAR_H = 5, 7


def text_width(text, scale):
    return len(text) * 6 * scale - scale


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else 0
            if fill:
                for xx in range(cx - dx, cx + dx + 1):
                    self.set(xx, yy, c)
            else:
                self.set(cx - dx, yy, c)
                self.set(cx + dx, yy, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for yy in range(cy - ry, cy + ry + 1):
            t = 1.0 - ((yy - cy) / ry) ** 2
            dx = int(rx * (t ** 0.5)) if t > 0 else 0
            for xx in range(cx - dx, cx + dx + 1):
                self.set(xx, yy, c)

    def triangle(self, p1, p2, p3, c):
        xs = [p1[0], p2[0], p3[0]]
        ys = [p1[1], p2[1], p3[1]]
        y0, y1 = min(ys), max(ys)
        for y in range(y0, y1 + 1):
            xs_at = []
            for (ax, ay), (bx, by) in ((p1, p2), (p2, p3), (p3, p1)):
                if ay == by:
                    continue
                if min(ay, by) <= y <= max(ay, by):
                    t = (y - ay) / (by - ay)
                    xs_at.append(ax + t * (bx - ax))
            if len(xs_at) >= 2:
                for x in range(int(min(xs_at)), int(max(xs_at)) + 1):
                    self.set(x, y, c)

    def ring(self, cx, cy, r, c, t=3):
        for yy in range(cy - r - t, cy + r + t + 1):
            for xx in range(cx - r - t, cx + r + t + 1):
                d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
                if r - t <= d <= r + t:
                    self.set(xx, yy, c)

    def star(self, cx, cy, r, c):
        # 5-point star from 10 vertices.
        import math
        pts = []
        for k in range(10):
            ang = -math.pi / 2 + k * math.pi / 5
            rr = r if k % 2 == 0 else r * 0.42
            pts.append((cx + int(rr * math.cos(ang)),
                        cy + int(rr * math.sin(ang))))
        for i in range(5):
            self.triangle(pts[0], pts[2 * i + 1], pts[(2 * i + 2) % 10], c)
            self.triangle(pts[0], pts[(2 * i + 2) % 10], pts[(2 * i + 3) % 10], c)

    # ------------------------------------------------------------ text
    def glyph(self, x, y, ch, scale, c):
        g = FONT.get(ch, FONT["?"])
        for r in range(CHAR_H):
            row = g[r]
            for col in range(CHAR_W):
                if row[col] == "1":
                    self.rect(x + col * scale, y + r * scale, scale, scale, c)

    def text(self, x, y, s, scale, c, align="left"):
        s = s.upper()
        if align == "center":
            x -= text_width(s, scale) // 2
        elif align == "right":
            x -= text_width(s, scale)
        for ch in s:
            self.glyph(x, y, ch, scale, c)
            x += 6 * scale
        return x

    def wrap(self, s, scale, max_w):
        max_chars = max(1, max_w // (6 * scale))
        words, lines, cur = s.upper().split(), [], ""
        for wd in words:
            if not cur:
                cur = wd
            elif len(cur) + 1 + len(wd) <= max_chars:
                cur += " " + wd
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, scale, c, max_w, leading=None):
        lh = leading or (CHAR_H * scale + 4)
        for ln in self.wrap(s, scale, max_w):
            self.text(x, y, ln, scale, c)
            y += lh
        return y


# --------------------------------------------------------------- pictograms
def draw_asteroid(cv, x, y, w, h):
    """Grey cratered asteroid + small probe with solar panels."""
    cx, cy, r = x + w // 2 - 30, y + h // 2, min(w, h) // 2 - 18
    cv.circle(cx, cy, r, ROCK)
    cv.circle(cx - r // 3, cy - r // 4, r // 4, ROCK_D)
    cv.circle(cx + r // 3, cy + r // 5, r // 5, ROCK_D)
    cv.circle(cx + r // 8, cy - r // 2, r // 6, ROCK_D)
    cv.circle(cx - r // 2, cy + r // 3, r // 7, ROCK_D)
    # probe body (outlined so it reads on white) + panels, top right
    px, py = x + w - 108, y + 18
    cv.rect(px - 2, py - 2, 38, 26, INK)
    cv.rect(px, py, 34, 22, PANEL)
    cv.rect(px + 4, py + 4, 26, 4, BLUE)
    cv.rect(px - 28, py + 6, 26, 10, BLUE)
    cv.rect(px + 36, py + 6, 26, 10, BLUE)
    cv.line(px + 17, py + 24, cx + r // 2, cy - r // 2, RED)
    cv.line(px + 17, py + 24, cx + r // 2, cy - r // 2, RED)
    # stars
    for sx, sy in ((x + 14, y + 16), (x + 40, y + 44), (x + w - 20, y + h - 24),
                   (x + 26, y + h - 30)):
        cv.star(sx, sy, 5, GOLD)


def draw_gavel(cv, x, y, w, h):
    """Scales of justice: beam, two pans, base."""
    cx, cy = x + w // 2, y + h // 2
    cv.vline(cx, cy - 42, 84, INK, 4)
    cv.hline(cx - 44, cy - 42, 88, INK, 4)
    cv.hline(cx - 30, cy + 42, 60, INK, 5)
    for sx in (cx - 44, cx + 44):
        cv.line(sx, cy - 42, sx - 16, cy - 8, INK)
        cv.line(sx, cy - 42, sx + 16, cy - 8, INK)
        cv.ellipse(sx, cy - 4, 18, 6, GOLD)
    cv.circle(cx, cy - 46, 6, RED)


def draw_chip(cv, x, y, w, h):
    """Microchip with pins + red falling arrow chart."""
    cx, cy = x + w // 2, y + h // 2 - 6
    s = 44
    cv.rect(cx - s // 2, cy - s // 2, s, s, INK)
    cv.rect(cx - s // 2 + 6, cy - s // 2 + 6, s - 12, s - 12, GREEN)
    cv.text(cx, cy - 7, "AI", 2, PANEL, align="center")
    for k in range(-1, 2):
        cv.hline(cx - s // 2 - 12, cy + k * 12, 12, INK, 3)
        cv.hline(cx + s // 2, cy + k * 12, 12, INK, 3)
    # falling chart arrow, bottom right, clear of the chip
    ax, ay = x + w - 46, y + h - 44
    cv.line(ax, ay, ax + 12, ay + 12, RED)
    cv.line(ax + 12, ay + 12, ax + 24, ay + 24, RED)
    cv.triangle((ax + 24, ay + 24), (ax + 14, ay + 22), (ax + 24, ay + 12), RED)


def draw_bars(cv, x, y, w, h):
    """Prison bars + small barred window."""
    cx, cy = x + w // 2, y + h // 2
    for k in range(-2, 3):
        cv.vline(cx + k * 18, cy - 46, 92, INK, 5)
    cv.hline(cx - 48, cy - 46, 96, INK, 5)
    cv.hline(cx - 48, cy + 46, 96, INK, 5)
    cv.circle(cx, cy, 12, RED)


def draw_jet(cv, x, y, w, h):
    """F-16 silhouette over waves."""
    cx, cy = x + w // 2, y + h // 2 - 8
    cv.triangle((cx - 52, cy + 10), (cx + 30, cy - 6), (cx + 30, cy + 4), BLUE)
    cv.triangle((cx + 30, cy - 6), (cx + 52, cy), (cx + 30, cy + 4), BLUE)
    cv.triangle((cx - 6, cy - 4), (cx + 6, cy - 26), (cx + 18, cy - 4), BLUE)
    cv.triangle((cx - 30, cy + 4), (cx - 18, cy + 18), (cx - 6, cy + 4), BLUE)
    cv.rect(cx - 52, cy + 8, 12, 5, RED)
    for k in range(3):
        wy = y + h - 26 + k * 8
        cv.hline(x + 8 + k * 6, wy, w - 16 - k * 12, SEA, 3)
    cv.text(x + 8, y + 8, "F-16", 2, INK)


def draw_ai_head(cv, x, y, w, h):
    """Robot head with warning triangle."""
    cx, cy = x + w // 2 - 8, y + h // 2
    cv.rect(cx - 30, cy - 30, 60, 56, BLUE)
    cv.rect(cx - 30, cy - 30, 60, 10, INK)
    cv.circle(cx - 14, cy - 6, 6, PANEL)
    cv.circle(cx + 14, cy - 6, 6, PANEL)
    cv.hline(cx - 14, cy + 14, 28, PANEL, 3)
    cv.vline(cx, cy - 42, 12, INK, 3)
    cv.circle(cx, cy - 44, 4, RED)
    tx, ty = x + w - 34, y + 12
    cv.triangle((tx, ty), (tx - 16, ty + 28), (tx + 16, ty + 28), GOLD)
    cv.text(tx - 2, ty + 10, "!", 2, INK, align="center")


def draw_flag(cv, x, y, w, h):
    """Checkered flag + laurel + number 1."""
    cx, cy = x + w // 2, y + h // 2
    fx, fy = cx - 44, cy - 40
    for r in range(4):
        for c in range(5):
            col = INK if (r + c) % 2 == 0 else PANEL
            cv.rect(fx + c * 12, fy + r * 12, 12, 12, col)
    cv.vline(fx, fy, 48, INK, 4)
    cv.text(cx + 26, cy - 8, "1", 4, RED)
    cv.text(x + 6, y + h - 24, "POLE", 2, INK)


def draw_boat(cv, x, y, w, h):
    """Small boat on waves with life ring."""
    cx, cy = x + w // 2, y + h // 2 - 6
    cv.triangle((cx - 44, cy), (cx + 44, cy), (cx + 30, cy + 20), (114, 74, 44))
    cv.rect(cx - 44, cy - 2, 88, 6, (114, 74, 44))
    cv.vline(cx, cy - 30, 30, INK, 3)
    cv.triangle((cx, cy - 30), (cx, cy - 6), (cx + 26, cy - 6), RED)
    for k in range(3):
        wy = y + h - 24 + k * 8
        cv.hline(x + 6 + k * 5, wy, w - 12 - k * 10, SEA, 3)
    cv.ring(x + w - 30, y + 18, 11, RED, 3)


# ------------------------------------------------------------------ layout
def draw_masthead(cv):
    cv.rect(0, 0, W, H, PAPER)
    cv.hline(24, 14, W - 48, INK, 3)
    cv.text(W // 2, 26, "THE WORLD IN ONE DAY", 7, INK, align="center")
    cv.text(W // 2, 84, "SATURDAY 5 DECEMBER 2026", 3, RED, align="center")
    cv.hline(24, 116, W - 48, INK, 2)
    cv.text(W // 2, 124, "EIGHT STORIES THAT DEFINED THE DAY  -  WORLD NEWS IN ONE IMAGE",
            2, GRAY, align="center")


def draw_lead(cv):
    x, y, w, h = 24, 150, W - 48, 252
    cv.rect(x, y, w, h, PANEL)
    cv.rect(x, y, w, h, INK)  # border via outline trick: redraw panel inset
    cv.rect(x + 2, y + 2, w - 4, h - 4, PANEL)
    cv.rect(x + 2, y + 2, w - 4, 4, RED)
    tx = x + 24
    cv.text(tx, y + 22, "SPACE  -  CHINA", 2, RED)
    cv.text(tx, y + 46, "CHINA SAMPLES ASTEROID", 4, INK)
    cv.para(tx, y + 92,
            "TIANWEN-2 COLLECTED THE FIRST SAMPLES FROM ASTEROID "
            "KAMO'OALEWA (2016 HO3), THE SMALLEST BODY EVER SAMPLED. "
            "THE SAMPLES RETURN TO EARTH IN LATE 2027.",
            2, INK, 560)
    cv.text(tx, y + h - 34, "CNSA  -  03:59 UTC  -  FIRST SAMPLES FROM A TINY ASTEROID",
            2, GRAY)
    draw_asteroid(cv, x + w - 330, y + 14, 306, h - 28)


def story_cell(cv, x, y, w, h, kicker, title, body, draw_icon):
    cv.rect(x, y, w, h, PANEL)
    cv.rect(x + 2, y + 2, w - 4, h - 4, PANEL)
    cv.hline(x, y, w, INK, 2)
    ix, iy = x + 12, y + 14
    draw_icon(cv, ix, iy, 104, h - 28)
    tx = x + 128
    # Never let the kicker run past the cell edge: truncate to the width
    # the text column actually has.
    max_kick = (w - 140) // (6 * 2)
    if len(kicker) > max_kick:
        kicker = kicker[:max_kick - 1].rstrip() + "."
    cv.text(tx, y + 16, kicker, 2, RED)
    cv.para(tx, y + 38, title, 2, INK, w - 140, leading=20)
    n_title_lines = len(cv.wrap(title, 2, w - 140))
    by = y + 38 + n_title_lines * 20 + 6
    cv.para(tx, by, body, 2, INK, w - 140, leading=19)


STORIES = [
    ("USA  -  JUSTICE  -  17 YRS", "US EXECUTES FORT HOOD SHOOTER",
     "NIDAL HASAN EXECUTED BY FIRING SQUAD FOR THE 2009 ATTACK THAT "
     "KILLED 13.",
     draw_gavel),
    ("USA  -  MARKETS", "NVIDIA MISSES SEC FILING",
     "NVIDIA MISSED ITS SEC FILING DEADLINE AMID A PROBE. "
     "DOW -0.8%, NASDAQ -2.4%.",
     draw_chip),
    ("USA  -  POLITICS", "BOLTON JAILED",
     "EX-US SECURITY ADVISER JOHN BOLTON WAS SENTENCED TO SIX MONTHS "
     "IN PRISON.",
     draw_bars),
    ("MIDDLE EAST", "F-16 DOWN NEAR HORMUZ",
     "A US F-16 JET CRASHED NEAR THE STRAIT OF HORMUZ. THE PILOT WAS "
     "RESCUED.",
     draw_jet),
    ("UK  -  SECURITY", "MI6 WARNS ON AI",
     "MI6: AI RISKS 'POTENTIALLY CATASTROPHIC'. URGES WEST-CHINA "
     "COOPERATION.",
     draw_ai_head),
    ("SPORT  -  F1", "HADJAR'S FIRST F1 POLE",
     "ISACK HADJAR TOOK HIS FIRST F1 POLE AT THE SEASON-ENDING "
     "ABU DHABI GRAND PRIX.",
     draw_flag),
    ("MEDITERRANEAN", "MIGRANT BOAT SINKS",
     "AT LEAST 23 MIGRANTS, INCLUDING 4 CHILDREN, DIED WHEN A BOAT SANK "
     "OFF THE COAST OF TUNISIA.",
     draw_boat),
]


def draw_grid(cv):
    gx, gy = 24, 418
    cw = (W - 48 - 16) // 2
    ch = 128
    gap = 16
    rows = [(0, 1), (2, 3), (4, 5)]
    y = gy
    for a, b in rows:
        story_cell(cv, gx, y, cw, ch, *STORIES[a])
        story_cell(cv, gx + cw + gap, y, cw, ch, *STORIES[b])
        y += ch + 12
    # last story full width
    story_cell(cv, gx, y, W - 48, ch, *STORIES[6])


def draw_footer(cv):
    y = 972
    cv.hline(24, y, W - 48, INK, 2)
    cv.text(W // 2, y + 12, "5 DECEMBER 2026  -  SOURCES: CNSA, REUTERS, AP, BBC",
            2, GRAY, align="center")


def build_image():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    draw_lead(cv)
    draw_grid(cv)
    draw_footer(cv)
    return cv


# -------------------------------------------------------------- PNG encode
def png_bytes(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if not os.path.isdir(out_dir):
        out_dir = os.getcwd()
    data = png_bytes(build_image())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o644)
    print("wrote %s (%d bytes)" % (path, len(data)))


if __name__ == "__main__":
    main()
