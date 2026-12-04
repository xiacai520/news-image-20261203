#!/usr/bin/env python3
"""news-image-20261203: one image summing up the world news of
Thursday 3 December 2026, drawn as a newspaper front page.

Pure Python 3 standard library. The program paints an RGB buffer
with its own drawing primitives, renders text with a hand-built
5x7 bitmap font defined below, and writes the PNG with its own
encoder (zlib + struct). No files are read, no network, no clock,
no randomness: every run writes byte-identical output.

Layout (1024x1024):
  masthead           - THE WORLD IN ONE DAY / THURSDAY 3 DECEMBER 2026
  lead story         - tanker hit by a mine in the Strait of Hormuz
  three boxes        - Kyiv strike / Bitcoin crash / Nvidia in the Senate
  two boxes          - Nepal flood dead / Eisenkot vs Netanyahu
  ticker strip       - Nobel chief removed, Denmark-France pact, Spotify
"""

import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 234)   # newsprint cream
INK = (22, 26, 36)        # near-black
NAVY = (16, 36, 64)       # masthead blue
NAVY_LT = (38, 66, 104)   # lighter navy for panels
GOLD = (232, 193, 90)     # masthead accent
RED = (178, 34, 34)       # kicker red
SKY = (168, 205, 232)     # lead-scene sky
SEA = (36, 84, 128)       # lead-scene sea
SEA_DK = (24, 60, 96)
HULL = (52, 52, 58)       # tanker hull
FIRE = (240, 140, 32)     # explosion orange
FIRE_Y = (250, 205, 60)   # explosion yellow
SMOKE = (120, 120, 118)
GREY = (148, 146, 140)
WHITE = (255, 255, 255)
GREEN = (34, 120, 70)
CHART_BG = (238, 240, 235)

# ---------------------------------------------------------------- canvas
buf = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = c[0]
        buf[i + 1] = c[1]
        buf[i + 2] = c[2]


def rect(x, y, w, h, c):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            buf[i] = c[0]
            buf[i + 1] = c[1]
            buf[i + 2] = c[2]


def hline(x, y, w, c):
    rect(x, y, w, 1, c)


def vline(x, y, h, c):
    rect(x, y, 1, h, c)


def line(x0, y0, x1, y1, c):
    """Bresenham line."""
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        set_px(x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def circle(cx, cy, r, c):
    """Filled circle."""
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                set_px(xx, yy, c)


def ring(cx, cy, r, c, thick=2):
    for yy in range(cy - r - thick, cy + r + thick + 1):
        for xx in range(cx - r - thick, cx + r + thick + 1):
            d2 = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
            if (r - thick) * (r - thick) <= d2 <= (r + thick) * (r + thick):
                set_px(xx, yy, c)


def poly(points, c):
    """Filled polygon by scanline."""
    if len(points) < 3:
        return
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H, max(ys)) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                if y1 != y0:
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for j in range(0, len(xs) - 1, 2):
            xa = max(0, int(xs[j]))
            xb = min(W - 1, int(xs[j + 1]))
            for x in range(xa, xb + 1):
                set_px(x, y, c)


def box(x, y, w, h, border=INK, fill=None, bw=2):
    if fill is not None:
        rect(x, y, w, h, fill)
    rect(x, y, w, bw, border)
    rect(x, y + h - bw, w, bw, border)
    rect(x, y, bw, h, border)
    rect(x + w - bw, y, bw, h, border)

# ---------------------------------------------------------------- 5x7 font
# Every glyph is 7 rows of 5 cells; '#' is ink, '.' is empty.
# Designed here from scratch for this entry: blocky capitals with a
# single-cell gap, digits with open counters, punctuation kept bold
# so headlines stay legible when the image is shown small.
FONT = {
    'A': ("..#..", ".#.#.", "#...#", "#...#", "#####", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".....", ".##..", ".#..."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '%': ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    '$': ("..#..", ".####", "#.#.#", ".###.", "..#.#", "####.", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '/': ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '&': (".###.", "#...#", "#...#", ".#.#.", "#.#..", "#..#.", ".##.#"),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    '*': (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
}

CHAR_W = 5
CHAR_H = 7
ADV = 6  # 5 px glyph + 1 px gap


def text_w(s, scale):
    return len(s) * ADV * scale - scale


def draw_text(x, y, s, scale, color):
    """Draw uppercase text; unknown chars fall back to space."""
    cx = x
    for ch in s:
        g = FONT.get(ch.upper(), FONT[' '])
        for r in range(CHAR_H):
            row = g[r]
            for c in range(CHAR_W):
                if row[c] == '#':
                    rect(cx + c * scale, y + r * scale, scale, scale, color)
        cx += ADV * scale
    return cx


def draw_text_centered(cx, y, s, scale, color):
    draw_text(cx - text_w(s, scale) // 2, y, s, scale, color)


def wrap_text(s, scale, max_w):
    """Greedy word wrap; returns list of lines fitting max_w pixels."""
    lines = []
    for para in s.split('\n'):
        words = para.split(' ')
        cur = ''
        for w in words:
            trial = (cur + ' ' + w).strip()
            if text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


def text_block(x, y, s, scale, max_w, color, leading=None):
    """Draw wrapped paragraph; returns y just below the last line."""
    if leading is None:
        leading = CHAR_H * scale + 4
    yy = y
    for ln in wrap_text(s, scale, max_w):
        draw_text(x, yy, ln, scale, color)
        yy += leading
    return yy

# ---------------------------------------------------------------- scenes
def draw_globe(cx, cy, r, c):
    """Small wireframe globe for the masthead."""
    ring(cx, cy, r, c, 2)
    # meridians: vertical ellipse approximated by two arcs of lines
    for k in range(-2, 3):
        off = k * r // 3
        h = int((r * r - off * off) ** 0.5) if abs(off) < r else 0
        if h > 0:
            vline(cx + off, cy - h, 2 * h + 1, c)
    hline(cx - r, cy, 2 * r + 1, c)
    # latitude lines
    for dy in (-r // 2, r // 2):
        wdt = int((r * r - dy * dy) ** 0.5)
        hline(cx - wdt, cy + dy, 2 * wdt + 1, c)


def draw_tanker_scene(x, y, w, h):
    """Lead illustration: a tanker burning in the Strait of Hormuz."""
    box(x, y, w, h, border=INK, fill=SKY, bw=2)
    # sun
    circle(x + w - 52, y + 42, 26, GOLD)
    ring(x + w - 52, y + 42, 26, INK, 1)
    # distant shore
    poly([(x, y + 118), (x + 90, y + 96), (x + 170, y + 118),
          (x + 260, y + 100), (x + w, y + 118), (x + w, y + 128),
          (x, y + 128)], (110, 130, 110))
    # sea
    rect(x + 2, y + 128, w - 4, h - 130, SEA)
    for yy in (y + 150, y + 172, y + 196, y + 222):
        for xx in range(x + 12, x + w - 12, 46):
            hline(xx, yy, 26, SEA_DK)
    # mine: spiked black ball in the water, left of the tanker
    mx, my = x + 66, y + 196
    for ang in range(0, 360, 45):
        import math
        dx = int(13 * math.cos(math.radians(ang)))
        dy = int(13 * math.sin(math.radians(ang)))
        line(mx, my, mx + dx, my + dy, INK)
    circle(mx, my, 9, INK)
    # tanker hull
    hx, hy = x + 130, y + 176
    poly([(hx, hy), (hx + 190, hy), (hx + 176, hy + 34),
          (hx + 12, hy + 34)], HULL)
    rect(hx + 18, hy - 22, 150, 22, (70, 70, 76))
    rect(hx + 18, hy - 40, 44, 18, (70, 70, 76))   # bridge
    # deck cargo: containers
    for i, cc in enumerate((FIRE_Y, WHITE, GOLD, WHITE)):
        rect(hx + 74 + i * 26, hy - 16, 22, 16, cc)
        rect(hx + 74 + i * 26, hy - 16, 22, 2, INK)
    # funnel with smoke
    rect(hx + 150, hy - 44, 16, 22, RED)
    circle(hx + 158, y + 108, 14, SMOKE)
    circle(hx + 168, y + 92, 18, SMOKE)
    circle(hx + 180, y + 74, 22, (150, 150, 148))
    # explosion above the bow
    ex, ey = hx + 30, hy - 34
    for r, c in ((34, FIRE), (26, FIRE_Y), (16, (255, 235, 150))):
        circle(ex, ey, r, c)
    for ang in range(0, 360, 30):
        import math
        dx = int(44 * math.cos(math.radians(ang)))
        dy = int(44 * math.sin(math.radians(ang)))
        line(ex, ey, ex + dx, ey + dy, FIRE)
    circle(ex, ey, 12, WHITE)
    # small escort plane
    px, py = x + 240, y + 52
    poly([(px, py), (px + 46, py + 6), (px, py + 12)], GREY)
    rect(px + 8, py - 6, 26, 6, GREY)


def draw_kyiv_icon(x, y, w, h):
    """Apartment block hit by a strike: smoke and a fireball.
    Drawn to fit an icon area about 280x72."""
    # smoke column above the roof
    circle(x + 96, y + 8, 10, SMOKE)
    circle(x + 112, y + 2, 12, (150, 150, 148))
    # building
    rect(x + 20, y + 22, 120, h - 22, (176, 168, 150))
    rect(x + 20, y + 22, 120, 3, INK)
    for r in range(2):
        for c in range(4):
            rect(x + 30 + c * 28, y + 32 + r * 18, 14, 11, NAVY_LT)
    # broken top corner
    poly([(x + 112, y + 22), (x + 140, y + 22), (x + 140, y + 38),
          (x + 126, y + 30)], INK)
    # fireball at impact
    circle(x + 100, y + 48, 11, FIRE)
    circle(x + 100, y + 48, 6, FIRE_Y)
    # rubble at the foot
    poly([(x + 8, y + h - 2), (x + 40, y + h - 12), (x + 76, y + h - 3),
          (x + 112, y + h - 11), (x + 148, y + h - 2)], GREY)


def draw_chart_icon(x, y, w, h):
    """Bitcoin: a steep falling line chart on graph paper."""
    rect(x, y, w, h, CHART_BG)
    for gx in range(x + 14, x + w - 6, 24):
        vline(gx, y + 6, h - 12, (210, 212, 205))
    for gy in range(y + 12, y + h - 6, 18):
        hline(x + 6, gy, w - 12, (210, 212, 205))
    # points as fractions of the icon height, so the chart fits any h
    fx = [0.06, 0.22, 0.38, 0.54, 0.68, 0.84, 0.96]
    fy = [0.18, 0.26, 0.22, 0.48, 0.44, 0.78, 0.94]
    pts = [(x + int(f * w), y + int(g * h)) for f, g in zip(fx, fy)]
    for a, b in zip(pts, pts[1:]):
        line(a[0], a[1], b[0], b[1], RED)
        line(a[0], a[1] + 1, b[0], b[1] + 1, RED)
    for p in pts:
        circle(p[0], p[1], 3, RED)
    # down arrow at the end
    ex, ey = pts[-1]
    line(ex, ey, ex - 12, ey - 2, RED)
    line(ex, ey, ex - 2, ey - 12, RED)
    # coin
    circle(x + 30, y + h - 16, 14, GOLD)
    ring(x + 30, y + h - 16, 14, INK, 1)
    draw_text(x + 24, y + h - 23, "B", 2, INK)


def draw_chip_icon(x, y, w, h):
    """Nvidia: a processor chip with pins, on a hearing-room bench.
    Drawn compact to fit an icon area about 280x72."""
    # bench
    rect(x, y + h - 10, w, 10, (120, 96, 70))
    rect(x, y + h - 10, w, 2, INK)
    # chip
    cx, cy = x + w // 2, y + (h - 10) // 2
    for dx in (-30, -18, -6, 6, 18, 30):
        vline(cx + dx, cy - 34, 8, INK)
        vline(cx + dx, cy + 26, 8, INK)
    for dy in (-20, -8, 4, 16):
        hline(cx - 44, cy + dy, 8, INK)
        hline(cx + 36, cy + dy, 8, INK)
    rect(cx - 36, cy - 26, 72, 52, (30, 120, 70))
    rect(cx - 36, cy - 26, 72, 3, INK)
    rect(cx - 36, cy + 23, 72, 3, INK)
    rect(cx - 36, cy - 26, 3, 52, INK)
    rect(cx + 33, cy - 26, 3, 52, INK)
    rect(cx - 22, cy - 16, 44, 32, (18, 84, 48))
    draw_text(cx - 16, cy - 10, "AI", 3, WHITE)
    # microphone in front
    line(cx - 78, cy + 24, cx - 52, cy + 8, INK)
    circle(cx - 50, cy + 6, 6, INK)


def draw_nepal_icon(x, y, w, h):
    """Himalayas above flood water, with a memorial candle."""
    # mountains
    poly([(x, y + h - 30), (x + 46, y + 26), (x + 92, y + h - 30)], (96, 110, 130))
    poly([(x + 34, y + 46), (x + 46, y + 26), (x + 58, y + 46)], WHITE)
    poly([(x + 70, y + h - 30), (x + 128, y + 12), (x + 186, y + h - 30)],
         (70, 86, 108))
    poly([(x + 116, y + 34), (x + 128, y + 12), (x + 140, y + 34)], WHITE)
    # flood water
    rect(x, y + h - 30, w, 30, SEA)
    for xx in range(x + 8, x + w - 8, 34):
        hline(xx, y + h - 18, 20, SEA_DK)
    # candle
    rect(x + w - 30, y + h - 58, 12, 28, WHITE)
    rect(x + w - 30, y + h - 58, 12, 2, INK)
    circle(x + w - 24, y + h - 66, 6, FIRE_Y)
    circle(x + w - 24, y + h - 66, 3, FIRE)


def draw_parliament_icon(x, y, w, h):
    """A parliament dome with a ballot box in front."""
    # dome building
    rect(x + 20, y + 66, 150, h - 66, (196, 188, 168))
    rect(x + 20, y + 66, 150, 4, INK)
    # dome
    for r in range(34, 0, -6):
        wdt = int((34 * 34 - (34 - r) * (34 - r)) ** 0.5) if r < 34 else 0
        hline(x + 95 - wdt, y + 66 - r, 2 * wdt + 1, NAVY_LT)
    rect(x + 92, y + 22, 6, 12, NAVY_LT)
    # columns
    for cx in (x + 34, x + 62, x + 90, x + 118, x + 146):
        rect(cx, y + 82, 10, h - 82, WHITE)
        rect(cx, y + 82, 10, 2, INK)
    # ballot box
    rect(x + w - 62, y + h - 44, 44, 44, RED)
    rect(x + w - 62, y + h - 44, 44, 3, INK)
    rect(x + w - 48, y + h - 50, 16, 6, INK)
    draw_text(x + w - 56, y + h - 32, "VOTE", 2, WHITE)

# ---------------------------------------------------------------- layout
def story_box(x, y, w, h, kicker, kcolor, headline, body, icon_fn,
              icon_side=False):
    box(x, y, w, h, border=INK, fill=PAPER, bw=2)
    rect(x + 2, y + 2, w - 4, 26, kcolor)
    draw_text(x + 12, y + 9, kicker, 2, WHITE)
    if icon_side:
        text_w_max = w - 176
        icon_fn(x + w - 158, y + 36, 148, h - 46)
    else:
        text_w_max = w - 24
    hy = y + 38
    for ln in wrap_text(headline, 3, text_w_max)[:3]:
        draw_text(x + 12, hy, ln, 3, INK)
        hy += 25
    by = hy + 6
    if icon_side:
        body_bottom = y + h - 12
    else:
        body_bottom = y + h - 88
    for ln in wrap_text(body, 2, text_w_max):
        if by + 14 > body_bottom:
            break
        draw_text(x + 12, by, ln, 2, INK)
        by += 18
    if not icon_side:
        icon_fn(x + 12, y + h - 80, w - 24, 72)


def paint():
    rect(0, 0, W, H, PAPER)

    # ---- masthead
    rect(0, 0, W, 118, NAVY)
    draw_globe(66, 59, 34, GOLD)
    draw_text_centered(572, 20, "THE WORLD IN ONE DAY", 5, WHITE)
    draw_text_centered(572, 74, "THURSDAY 3 DECEMBER 2026", 3, GOLD)
    rect(0, 118, W, 4, GOLD)

    # ---- lead story
    draw_text(40, 140, "LEAD STORY - MIDDLE EAST", 2, RED)
    hy = 168
    for ln in wrap_text("TANKER STRUCK BY MINE IN THE STRAIT OF HORMUZ",
                        4, 580):
        draw_text(40, hy, ln, 4, INK)
        hy += 32
    by = text_block(
        40, hy + 10,
        "Iran's Revolutionary Guard navy said an oil tanker exploded "
        "and caught fire after hitting a sea mine while leaving the "
        "strait by an unauthorised southern route, under escort of US "
        "warplanes. - Reuters",
        2, 580, INK)
    text_block(
        40, by + 8,
        "The blast deepened fears of a wider war in the Gulf, and oil "
        "prices jumped on the news. The strait carries about a fifth "
        "of the world's seaborne oil.",
        2, 580, INK)
    draw_tanker_scene(648, 140, 336, 296)
    text_block(648, 444,
               "A tanker burns in the Strait of Hormuz.",
               2, 336, INK)
    hline(40, 486, W - 80, INK)

    # ---- three mid boxes
    story_box(40, 500, 304, 248, "UKRAINE WAR", NAVY,
              "RUSSIAN STRIKE HITS KYIV MALL",
              "Four killed as a missile hit a shopping centre in "
              "Obolon.",
              draw_kyiv_icon)
    story_box(360, 500, 304, 248, "MARKETS", RED,
              "BITCOIN CRASHES BELOW $55,000",
              "Bitcoin down 14% in a day to $50,900, lowest since Sept "
              "2024.",
              draw_chart_icon)
    story_box(680, 500, 304, 248, "TECH", GREEN,
              "NVIDIA CHIEF FACES US SENATE",
              "Huang testified to the Senate Banking Committee on "
              "China.",
              draw_chip_icon)

    # ---- two wide boxes
    story_box(40, 762, 464, 188, "ASIA - NEPAL", NAVY,
              "NEPAL DECLARES 4,000 FLOOD MISSING DEAD",
              "4,000 missing in Nepal's August floods declared "
              "legally dead.",
              draw_nepal_icon, icon_side=True)
    story_box(520, 762, 464, 188, "ISRAEL", RED,
              "EISENKOT CLOSER TO OUSTING NETANYAHU",
              "PM-elect Eisenkot gained ground as allied lawmakers "
              "broke ranks.",
              draw_parliament_icon, icon_side=True)

    # ---- ticker strip
    rect(0, 962, W, 62, NAVY)
    draw_text_centered(512, 970,
                       "ALSO: NOBEL PEACE PRIZE CHIEF REMOVED  -  "
                       "DENMARK AND FRANCE SIGN NUCLEAR PACT",
                       2, WHITE)
    draw_text_centered(512, 994,
                       "BAD BUNNY TOPS SPOTIFY WRAPPED FOR A RECORD "
                       "5TH TIME",
                       2, GOLD)


# ---------------------------------------------------------------- PNG out
def chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(path):
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = b"".join(
        b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3]) for y in range(H))
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(data)


def main():
    paint()
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(outdir, exist_ok=True)
    write_png(os.path.join(outdir, "entry.png"))


if __name__ == "__main__":
    main()
