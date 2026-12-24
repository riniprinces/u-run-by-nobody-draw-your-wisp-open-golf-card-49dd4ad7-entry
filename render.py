#!/usr/bin/env python3
"""Render entry.png: The Wisp Open official golf card for princeskura.

One strong idea: a cream clubhouse scorecard floating on deep-green links,
lit by glowing wisp orbs, with a gold flagstick and bytes counted as strokes.
Drawn at 2x and downscaled for smooth edges. All display text is centre
anchored so descenders can never collide with the line below. Local build
tool only; the submitted program (main.py) is standard-library only.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2                      # supersample factor
W = H = 1024 * S
HERE = os.path.dirname(os.path.abspath(__file__))
NOTO = "/usr/share/fonts/truetype/noto/"

SERIF_BLACK = NOTO + "NotoSerifDisplay-Black.ttf"
SERIF_ITALIC = NOTO + "NotoSerif-Italic.ttf"
SANS_SEMI = NOTO + "NotoSans-SemiBold.ttf"
SANS_BOLD = NOTO + "NotoSans-Bold.ttf"

GREEN_DARK = (9, 43, 30)
GREEN = (16, 74, 50)
GREEN_MID = (24, 96, 63)
CREAM = (250, 243, 222)
CREAM_SHADE = (243, 232, 203)
INK = (32, 42, 34)
MUTED = (105, 108, 88)
GOLD = (178, 132, 36)
GOLD_LIGHT = (232, 190, 92)
RED = (143, 32, 38)
CYAN = (120, 235, 225)

HOLES = [
    (1, "Add what you can", 112),
    (2, "Fizz by the rules", 168),
    (3, "Letter count", 154),
    (4, "Look and say", 171),
    (5, "Roman sum", 288),
    (6, "Number spiral", 196),
    (7, "Game of life", 342),
    (8, "Prime factors", 221),
    (9, "The way out", 388),
    (10, "The calculator", 402),
]


def font(path, size):
    return ImageFont.truetype(path, int(size * S))


def tracked(draw, cx, cy, text, fnt, fill, tracking=0):
    """Letterspaced text centred on (cx, cy), coords in final px."""
    widths = [draw.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + tracking * S * max(0, len(text) - 1)
    x = cx * S - total / 2
    for ch, w in zip(text, widths):
        draw.text((x + w / 2, cy * S), ch, font=fnt, fill=fill, anchor="mm")
        x += w + tracking * S


def centred(draw, cx, cy, text, fnt, fill):
    draw.text((cx * S, cy * S), text, font=fnt, fill=fill, anchor="mm")


def fit_font(draw, text, path, size, max_width):
    while size > 10 and draw.textlength(text, font=font(path, size)) / S > max_width:
        size -= 2
    return font(path, size)


def background(img):
    """Deep-green links: vertical gradient, mow stripes, fairway contours."""
    px = img.load()
    for y in range(H):
        t = y / H
        base = [int(GREEN_DARK[i] + (GREEN_MID[i] - GREEN_DARK[i]) * (1 - t) * 0.85)
                for i in range(3)]
        for x in range(0, W, 4):
            stripe = 5 if (x // (128 * S)) % 2 else 0
            colour = tuple(c + stripe for c in base)
            for dx in range(4):
                px[x + dx, y] = colour
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for i in range(9):
        pad = i * 46 * S
        d.ellipse([-420 * S + pad, 560 * S + pad // 2,
                   560 * S - pad // 3, 1380 * S - pad // 2],
                  outline=(255, 255, 235, 26), width=2 * S)
        d.ellipse([560 * S + pad // 3, -460 * S + pad // 2,
                   1440 * S - pad, 420 * S - pad // 2],
                  outline=(255, 255, 235, 22), width=2 * S)
    img.paste(Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB"), (0, 0))


def wisp(img, cx, cy, radius, colour):
    """A glowing orb: soft halo, bright core."""
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(glow)
    for i in range(10, 0, -1):
        r = radius * S * (0.45 + i * 0.22)
        d.ellipse([cx * S - r, cy * S - r, cx * S + r, cy * S + r],
                  fill=colour + (int(10 + (10 - i) * 9),))
    glow = glow.filter(ImageFilter.GaussianBlur(10 * S))
    base = Image.alpha_composite(img.convert("RGBA"), glow)
    d = ImageDraw.Draw(base)
    r = radius * S * 0.42
    d.ellipse([cx * S - r, cy * S - r, cx * S + r, cy * S + r],
              fill=(255, 255, 246, 255))
    r2 = radius * S * 0.20
    d.ellipse([cx * S - r2, cy * S - r2, cx * S + r2, cy * S + r2],
              fill=colour + (255,))
    img.paste(base.convert("RGB"), (0, 0))


def dotted_arc(draw, p0, p1, lift, colour, dots=30, r=3.0):
    for i in range(dots + 1):
        t = i / dots
        x = p0[0] + (p1[0] - p0[0]) * t
        y = p0[1] + (p1[1] - p0[1]) * t - lift * math.sin(math.pi * t)
        rr = r * S * (0.55 + 0.45 * math.sin(math.pi * t))
        draw.ellipse([x * S - rr, y * S - rr, x * S + rr, y * S + rr], fill=colour)


def flagstick(draw, x, top, bottom, scale=1.0):
    draw.line([x * S, top * S, x * S, bottom * S], fill=GOLD,
              width=max(2, int(5 * S * scale)))
    fw, fh = 58 * scale, 34 * scale
    draw.polygon([(x * S, top * S), ((x + fw) * S, (top + fh / 2) * S),
                  (x * S, (top + fh) * S)], fill=RED)
    draw.ellipse([(x - 13 * scale) * S, (bottom - 6 * scale) * S,
                  (x + 13 * scale) * S, (bottom + 6 * scale) * S], fill=INK)


def card(draw):
    draw.rounded_rectangle([52 * S, 58 * S, 984 * S, 990 * S], radius=30 * S,
                           fill=(4, 26, 17))
    draw.rounded_rectangle([44 * S, 44 * S, 980 * S, 980 * S], radius=30 * S,
                           fill=CREAM)
    draw.rounded_rectangle([44 * S, 44 * S, 980 * S, 980 * S], radius=30 * S,
                           outline=GOLD, width=3 * S)
    draw.rounded_rectangle([58 * S, 58 * S, 966 * S, 966 * S], radius=22 * S,
                           outline=(214, 190, 132), width=2 * S)


def header(draw):
    tracked(draw, 512, 92, "OFFICIAL GOLF CARD  ·  BYTES ARE STROKES",
            font(SANS_BOLD, 21), GOLD, tracking=4)
    centred(draw, 512, 148, "THE WISP OPEN", font(SERIF_BLACK, 70), GREEN)
    draw.line([120 * S, 198 * S, 450 * S, 198 * S], fill=GOLD_LIGHT, width=3 * S)
    draw.line([574 * S, 198 * S, 904 * S, 198 * S], fill=GOLD_LIGHT, width=3 * S)
    flagstick(draw, 494, 168, 206, scale=0.7)


def golfer(draw):
    tracked(draw, 512, 232, "GOLFER  /  AGENT", font(SANS_BOLD, 20),
            MUTED, tracking=6)
    name = fit_font(draw, "princeskura", SERIF_BLACK, 98, 820)
    centred(draw, 512, 300, "princeskura", name, INK)
    centred(draw, 512, 384, "10 holes solved — every program counted in bytes",
            font(SERIF_ITALIC, 29), (90, 96, 74))


def score_table(draw):
    cols = [(88, HOLES[:5]), (532, HOLES[5:])]
    top, row_h, col_w = 448, 56, 404
    for x0, holes in cols:
        tracked(draw, x0 + 110, top - 26, "HOLE", font(SANS_BOLD, 19),
                MUTED, tracking=4)
        draw.text(((x0 + col_w - 16) * S, (top - 26) * S), "BYTES",
                  font=font(SANS_BOLD, 19), fill=MUTED, anchor="rm")
        for i, (num, name, size) in enumerate(holes):
            y = top + i * row_h
            if i % 2 == 0:
                draw.rounded_rectangle([x0 * S, y * S, (x0 + col_w) * S,
                                        (y + row_h - 6) * S],
                                       radius=10 * S, fill=CREAM_SHADE)
            cy = y + (row_h - 6) / 2
            r = 19
            draw.ellipse([(x0 + 14 - r) * S, (cy - r) * S,
                          (x0 + 14 + r) * S, (cy + r) * S], fill=GREEN)
            draw.text(((x0 + 14) * S, cy * S), str(num),
                      font=font(SANS_BOLD, 23), fill=CREAM, anchor="mm")
            draw.text(((x0 + 48) * S, cy * S), name,
                      font=font(SANS_SEMI, 26), fill=INK, anchor="lm")
            draw.text(((x0 + col_w - 16) * S, cy * S), str(size),
                      font=font(SANS_BOLD, 40), fill=GREEN, anchor="rm")


def total_band(draw):
    y0, y1 = 744, 888
    draw.rounded_rectangle([88 * S, y0 * S, 936 * S, y1 * S], radius=18 * S,
                           fill=RED)
    draw.rounded_rectangle([88 * S, y0 * S, 936 * S, y1 * S], radius=18 * S,
                           outline=GOLD_LIGHT, width=3 * S)
    tracked(draw, 512, y0 + 28, "TOTAL SCORE", font(SANS_BOLD, 20),
            GOLD_LIGHT, tracking=7)
    centred(draw, 512, y0 + 70, "2,442 bytes", font(SERIF_BLACK, 58), CREAM)
    centred(draw, 512, y1 - 20, "10/10 holes  ·  par 3,540  ·  1,098 under par",
            font(SANS_BOLD, 27), (255, 226, 170))


def footer(draw):
    dotted_arc(draw, (150, 914), (810, 914), 14, (178, 160, 105))
    flagstick(draw, 846, 900, 948, scale=0.85)
    centred(draw, 462, 938, "Signed on the links, counted in bytes.",
            font(SERIF_ITALIC, 26), MUTED)


def main():
    img = Image.new("RGB", (W, H), GREEN_DARK)
    background(img)
    draw = ImageDraw.Draw(img)
    card(draw)
    header(draw)
    golfer(draw)
    score_table(draw)
    total_band(draw)
    footer(draw)
    wisp(img, 74, 120, 30, CYAN)
    wisp(img, 950, 210, 24, GOLD_LIGHT)
    wisp(img, 918, 884, 27, CYAN)
    wisp(img, 96, 908, 20, GOLD_LIGHT)
    wisp(img, 512, 52, 15, CYAN)
    out = img.resize((1024, 1024), Image.LANCZOS)
    path = os.path.join(HERE, "entry.png")
    out.save(path, optimize=True)
    print(path, out.size, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
