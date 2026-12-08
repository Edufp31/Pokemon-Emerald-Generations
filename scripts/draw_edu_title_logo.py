#!/usr/bin/env python3
"""Draw the EDUFP title logo (EMERALD / GENERATIONS / EDUFP) as 16-colour pixel art.

One-time art tool, NOT run by CI: it needs the Windows fonts Arial Black
and Arial Bold, and Pillow. It writes the editable source image

    assets/edu_fp_title/edu_title_logo.png   (192x96, indexed, 16 colours)

Layout (each band is 32 px tall, cut by the build script into 64x32 OBJ
pieces): EMERALD in rows 0-31 (3 pieces), GENERATIONS in rows 32-63
(3 pieces), EDUFP with side lines in rows 64-95, columns 0-127 (2 pieces).
Palette index 0 is transparent. You can also edit the PNG by hand in any
editor that keeps it indexed with this palette.
"""
import sys
from PIL import Image, ImageDraw, ImageFont

FONT = r"C:/Windows/Fonts/ariblk.ttf"
PAL = [
    (255, 0, 255),   # 0 transparent
    (8, 32, 16),     # 1 darkest outline / shadow
    (24, 80, 40),    # 2 dark green outline
    (248, 248, 248), # 3 white
    (216, 224, 216), # 4 light grey
    (168, 184, 168), # 5 grey
    (224, 248, 136), # 6 lime highlight
    (168, 232, 80),  # 7 light green
    (96, 200, 64),   # 8 green
    (48, 160, 48),   # 9 mid green
    (24, 120, 40),   # 10 deep green
    (64, 192, 96),   # 11 emerald line
    (16, 64, 32),    # 12 banner dark
    (128, 216, 112), # 13 soft green
    (40, 104, 56),   # 14 shadow green
    (0, 0, 0),       # 15 unused
]

def text_mask(text, cap, xscale=1.0, spacing=0, font=FONT):
    S = 8
    f = ImageFont.truetype(font, cap * S * 1.39)
    # measure cap height precisely using 'E'
    bb = f.getbbox("E")
    real_cap = bb[3] - bb[1]
    f = ImageFont.truetype(font, int(cap * S * 1.39 * cap * S / real_cap))
    widths = []
    glyphs = []
    for ch in text:
        b = f.getbbox(ch)
        g = Image.new("L", (b[2] - b[0] + 2, cap * S + 4 * S), 0)
        top = f.getbbox("E")[1]
        ImageDraw.Draw(g).text((-b[0], -top), ch, font=f, fill=255)
        glyphs.append(g)
    tw = sum(g.width for g in glyphs) + spacing * S * (len(glyphs) - 1)
    big = Image.new("L", (tw, cap * S), 0)
    x = 0
    for g in glyphs:
        big.paste(g.crop((0, 0, g.width, cap * S)), (x, 0))
        x += g.width + spacing * S
    w = max(1, round(tw / S * xscale))
    small = big.resize((w, cap), Image.BOX)
    return [[1 if small.getpixel((x, y)) >= 128 else 0 for x in range(w)] for y in range(cap)]

def pad(m, n):
    h, w = len(m), len(m[0])
    return [[0] * (w + 2 * n) for _ in range(n)] + [[0] * n + r + [0] * n for r in m] + [[0] * (w + 2 * n) for _ in range(n)]

def dilate(m, r=1, diag=True):
    h, w = len(m), len(m[0])
    out = [row[:] for row in m]
    for _ in range(r):
        src = [row[:] for row in out]
        for y in range(h):
            for x in range(w):
                if src[y][x]:
                    continue
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        if not diag and dx and dy:
                            continue
                        yy, xx = y + dy, x + dx
                        if 0 <= yy < h and 0 <= xx < w and src[yy][xx]:
                            out[y][x] = 1
    return out

def compose(layers, h, w):
    img = [[0] * w for _ in range(h)]
    for mask, color in layers:  # later layers on top
        for y in range(h):
            for x in range(w):
                if mask[y][x]:
                    c = color(x, y) if callable(color) else color
                    img[y][x] = c
    return img

def shift(m, dx, dy):
    h, w = len(m), len(m[0])
    return [[m[y - dy][x - dx] if 0 <= y - dy < h and 0 <= x - dx < w else 0 for x in range(w)] for y in range(h)]

def word_emerald():
    cap = 22
    m = pad(text_mask("EMERALD", cap, xscale=1.08, spacing=0), 5)
    h, w = len(m), len(m[0])
    o1 = dilate(m, 1)
    o3 = dilate(m, 3)
    o4 = dilate(o3, 1)
    def fill(x, y):
        t = (y - 5) / cap
        return 6 if t < 0.18 else 7 if t < 0.38 else 8 if t < 0.62 else 9 if t < 0.82 else 10
    return compose([(shift(o4, 0, 2), 1), (o4, 1), (o3, 3), (o1, 2), (m, fill)], h, w)

def word_generations():
    cap = 15
    m = pad(text_mask("GENERATIONS", cap, xscale=1.02, spacing=0), 4)
    h, w = len(m), len(m[0])
    o2 = dilate(m, 2)
    o3 = dilate(o2, 1)
    def fill(x, y):
        t = (y - 4) / cap
        return 3 if t < 0.55 else 4 if t < 0.8 else 5
    return compose([(shift(o3, 0, 2), 1), (o3, 1), (o2, 10), (m, fill)], h, w)

def word_edufp():
    cap = 9
    m = pad(text_mask("EDUFP", cap, xscale=1.15, spacing=1, font=r"C:/Windows/Fonts/arialbd.ttf"), 3)
    h, w = len(m), len(m[0])
    o1 = dilate(m, 1)
    txt = compose([(shift(o1, 0, 1), 1), (o1, 1), (m, 3)], h, w)
    line = 29
    W = w + 2 * (line + 4)
    out = [[0] * W for _ in range(h)]
    for y in range(h):
        for x in range(w):
            out[y][x + line + 4] = txt[y][x]
    mid = h // 2
    for side in (range(0, line), range(W - line, W)):
        for x in side:
            out[mid - 2][x] = 1
            out[mid - 1][x] = 11
            out[mid][x] = 11
            out[mid + 1][x] = 1
    return out

def to_image(px):
    img = Image.new("P", (len(px[0]), len(px)))
    flat = []
    for c in PAL:
        flat += list(c)
    img.putpalette(flat)
    img.putdata([v for row in px for v in row])
    return img

def place(sheet, px, top, width):
    h, w = len(px), len(px[0])
    if w > width or h > 32:
        raise SystemExit(f"word {w}x{h} does not fit {width}x32")
    ox, oy = (width - w) // 2, top + (32 - h) // 2
    for y in range(h):
        for x in range(w):
            sheet[oy + y][ox + x] = px[y][x]


if __name__ == "__main__":
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else root / "assets" / "edu_fp_title" / "edu_title_logo.png"
    sheet = [[0] * 192 for _ in range(96)]
    place(sheet, word_emerald(), 0, 192)
    place(sheet, word_generations(), 32, 192)
    place(sheet, word_edufp(), 64, 128)
    to_image(sheet).save(out, optimize=False)
    print(f"wrote {out}")
