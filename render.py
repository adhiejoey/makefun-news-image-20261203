#!/usr/bin/env python3
"""Render the news-image entry for make.fun `news-image-20261203`.

Build-time only: draws Thursday 3 December 2026's world news as one
1024x1024 PNG (white, high-contrast newspaper front page) with PIL.
The shipped entry is the rendered PNG; main.py only copies it.

Stories (all verified against live reporting on 3 Dec 2026):
  1. Russian strikes across Ukraine kill at least 24, injure 90+;
     German embassy in Kyiv damaged (BBC, AP, Reuters).
  2. Migrant boat from Senegal capsizes off Mauritania: 224 dead,
     171 survived of 395 aboard (BBC).
  3. Xi hosts Kim in Beijing: first North Korean state visit to
     China since 1982, 44 years (AP, CCTV/KCNA).
Also reported today: US Senate sends Epstein files bill to Trump
(unanimous); EU boards its first 'shadow fleet' tanker; Spain's
Feijoo to govern after PP wins 132 seats.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
INK = (17, 17, 17)
PAPER = (255, 255, 255)
GRAY = (85, 85, 85)
FAINT = (170, 170, 170)
RED = (200, 16, 46)
BLUE = (11, 61, 145)
GOLD = (166, 124, 0)
SKY = (214, 228, 240)
SEA = (16, 68, 128)
LIGHT = (238, 238, 238)

DJ = "/usr/share/fonts/truetype/dejavu/"
SERIF_B = DJ + "DejaVuSerif-Bold.ttf"
SANS_B = DJ + "DejaVuSans-Bold.ttf"
SANS = DJ + "DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_spaced(draw, xy, text, fnt, fill, spacing=3):
    """Draw text with extra letter spacing."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + spacing
    return x


# ---------------------------------------------------------------- world map
# Coarse equirectangular land grid: 72 cols (lon -170..+185, 5 deg each)
# x 36 rows (lat 75..-51, ~3.6 deg each). Spans are (col_start, col_end).
LAND = [
    [(1, 6), (23, 29), (48, 70)],
    [(0, 8), (10, 20), (24, 30), (46, 70)],
    [(0, 22), (25, 31), (46, 49), (50, 70)],
    [(2, 28), (26, 31), (46, 53), (53, 70)],
    [(4, 30), (46, 54), (54, 70)],
    [(6, 30), (43, 44), (47, 53), (54, 70)],
    [(8, 31), (33, 42), (42, 70)],
    [(10, 31), (34, 42), (42, 70)],
    [(11, 30), (32, 42), (42, 70)],
    [(12, 29), (32, 40), (40, 52), (60, 63)],
    [(13, 28), (32, 41), (41, 61), (60, 63)],
    [(14, 27), (32, 46), (49, 61), (60, 63)],
    [(10, 18), (32, 41), (41, 46), (48, 58)],
    [(11, 17), (32, 40), (41, 46), (48, 58)],
    [(12, 17), (31, 41), (42, 46), (48, 52), (53, 55)],
    [(13, 17), (31, 41), (42, 45), (49, 50), (54, 56)],
    [(15, 17), (31, 40), (49, 50), (54, 56)],
    [(16, 18), (31, 36), (40, 44), (54, 56)],
    [(17, 18), (19, 22), (31, 33), (36, 44), (54, 56)],
    [(19, 20), (31, 33), (36, 44), (53, 58)],
    [(18, 24), (36, 40), (53, 62)],
    [(18, 26), (36, 40), (53, 62)],
    [(18, 26), (36, 40), (54, 62)],
    [(18, 27), (36, 40), (55, 62)],
    [(19, 27), (36, 41), (43, 44), (60, 62)],
    [(20, 26), (36, 41), (43, 44), (57, 62)],
    [(20, 26), (36, 41), (43, 44), (57, 63)],
    [(20, 26), (36, 40), (57, 64)],
    [(20, 24), (37, 40), (57, 65)],
    [(20, 24), (38, 40), (57, 65)],
    [(20, 22), (38, 40), (57, 64), (67, 70)],
    [(20, 22), (58, 64), (67, 70)],
    [(20, 21), (67, 69)],
    [(20, 21), (68, 69)],
    [(19, 20)],
    [(19, 20)],
]

# Pins: (lon, lat, label, dx, dy) - label offset in px from pin.
PINS = [
    (30.5, 50.4, "KYIV", -8, -26),
    (-17.0, 20.9, "NOUADHIBOU", -128, -8),
    (116.4, 39.9, "BEIJING", -14, -26),
]


def _merge_spans(spans):
    out = []
    for a, b in sorted(spans):
        if out and a <= out[-1][1] + 1:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


# 18-row pixel map: merge each pair of the 36 rows above.
LAND18 = [_merge_spans(LAND[2 * r] + LAND[2 * r + 1]) for r in range(18)]


def draw_map(draw, x0, y0, w, h):
    cols, rows = 72, 18
    cw, ch = w / cols, h / rows
    for r, spans in enumerate(LAND18):
        for c0, c1 in spans:
            for c in range(c0, c1 + 1):
                cx = x0 + c * cw
                cy = y0 + r * ch
                draw.rectangle([cx + 1, cy + 1, cx + cw - 1, cy + ch - 1],
                               fill=(100, 100, 100))
    # pins
    f_pin = font(SANS_B, 15)
    for lon, lat, label, dx, dy in PINS:
        c = (lon + 170) / 5.0
        r = (75 - lat) / 7.22
        px = x0 + (c + 0.5) * cw
        py = y0 + (r + 0.5) * ch
        draw.line([(px, py - 2), (px, py - 16)], fill=RED, width=2)
        draw.ellipse([px - 6, py - 22, px + 6, py - 10], fill=RED,
                     outline=PAPER, width=2)
        draw.ellipse([px - 2, py - 18, px + 2, py - 14], fill=PAPER)
        lx, ly = px + dx, py + dy
        tw = draw.textlength(label, font=f_pin)
        draw.rectangle([lx - 4, ly - 2, lx + tw + 4, ly + 18], fill=RED)
        draw.text((lx, ly), label, font=f_pin, fill=PAPER)


# ------------------------------------------------------------------- scenes
def scene_kyiv(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=SKY)
    # sun / smoke
    draw.ellipse([x + w - 52, y + 14, x + w - 12, y + 54], fill=(245, 200, 90))
    # skyline (heights scaled to the scene height)
    base = y + h
    heights = [62, 96, 74, 118, 88, 66, 104, 78]
    heights = [int(hh * h / 128) for hh in heights]
    bw = w / len(heights)
    for i, hh in enumerate(heights):
        bx = x + i * bw
        draw.rectangle([bx + 2, base - hh, bx + bw - 2, base], fill=(52, 68, 88))
        for wy in range(int(base - hh + 10), int(base - 8), 16):
            draw.rectangle([bx + 6, wy, bx + 12, wy + 8], fill=(250, 220, 120))
    # explosion burst over the centre tower
    cx, cy = x + w * 0.55, y + 48
    for ang in range(0, 360, 30):
        import math
        r1 = 22
        x1 = cx + r1 * math.cos(math.radians(ang))
        y1 = cy + r1 * math.sin(math.radians(ang))
        x2 = cx + 38 * math.cos(math.radians(ang + 12))
        y2 = cy + 38 * math.sin(math.radians(ang + 12))
        draw.polygon([(cx, cy), (x1, y1), (x2, y2)], fill=(240, 120, 20))
    draw.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=(250, 190, 40))
    # grey smoke puffs around the burst
    for sx, sy, sr in [(0.42, 0.22, 9), (0.68, 0.18, 7), (0.60, 0.30, 6)]:
        px, py = x + w * sx, y + h * sy
        draw.ellipse([px - sr, py - sr, px + sr, py + sr], fill=(150, 150, 150))
    # embassy: small white building with German flag, bottom left
    ex, ey = x + 14, base - 34
    draw.rectangle([ex, ey, ex + 58, base], fill=(245, 245, 245),
                   outline=INK, width=2)
    draw.rectangle([ex + 6, ey + 8, ex + 20, ey + 20], fill=INK)
    draw.rectangle([ex + 28, ey + 8, ex + 52, ey + 20], fill=INK)
    draw.line([(ex + 58, ey), (ex + 58, ey - 26)], fill=INK, width=2)
    fx, fy = ex + 58, ey - 26
    draw.rectangle([fx, fy, fx + 26, fy + 7], fill=(0, 0, 0))
    draw.rectangle([fx, fy + 7, fx + 26, fy + 14], fill=RED)
    draw.rectangle([fx, fy + 14, fx + 26, fy + 21], fill=(250, 200, 0))


def scene_boat(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(186, 214, 238))
    draw.ellipse([x + w - 56, y + 12, x + w - 16, y + 52], fill=(250, 205, 80))
    # sea
    draw.rectangle([x, y + h * 0.42, x + w, y + h], fill=SEA)
    # waves
    for wy, ww in [(0.50, 3), (0.66, 3), (0.84, 3)]:
        yy = y + h * wy
        for k in range(4):
            wx = x + 8 + k * (w / 4)
            draw.arc([wx, yy - 8, wx + w / 5, yy + 10], start=200, end=340,
                     fill=(255, 255, 255), width=3)
    # boat: hull + mast + sail, listing slightly
    bx, by = x + w * 0.30, y + h * 0.52
    draw.polygon([(bx, by), (bx + 130, by), (bx + 112, by + 26),
                  (bx + 18, by + 26)], fill=(40, 40, 40))
    draw.line([(bx + 62, by), (bx + 62, by - 48)], fill=(40, 40, 40), width=4)
    draw.polygon([(bx + 66, by - 46), (bx + 66, by - 6),
                  (bx + 118, by - 6)], fill=(245, 245, 245))
    draw.polygon([(bx + 58, by - 40), (bx + 58, by - 6),
                  (bx + 22, by - 6)], fill=(200, 16, 46))
    # figures in the water
    for fx, fy in [(0.72, 0.72), (0.82, 0.80), (0.66, 0.88)]:
        px, py = x + w * fx, y + h * fy
        draw.ellipse([px - 6, py - 6, px + 6, py + 6], fill=(250, 200, 140))
        draw.arc([px - 12, py - 2, px + 12, py + 14], start=180, end=360,
                 fill=(255, 255, 255), width=3)


def scene_beijing(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(252, 240, 220))
    # Great Hall: steps + columns
    base = y + h
    draw.rectangle([x, base - 26, x + w, base], fill=(120, 90, 70))
    draw.rectangle([x + 18, base - 96, x + w - 18, base - 26],
                   fill=(196, 52, 40))
    draw.rectangle([x + 18, base - 110, x + w - 18, base - 96],
                   fill=(120, 40, 30))
    for i in range(7):
        cx = x + 44 + i * ((w - 88) / 6)
        draw.rectangle([cx - 7, base - 92, cx + 7, base - 30],
                       fill=(245, 235, 210))
    # roof: eaves meet the building top, apex near the scene top
    draw.polygon([(x + 8, base - 96), (x + w / 2, base - 118),
                  (x + w - 8, base - 96)], fill=(140, 40, 30))
    # two flags on poles
    for fx, col, star in [(0.22, RED, True), (0.78, (11, 61, 145), False)]:
        px = x + w * fx
        draw.line([(px, y + 8), (px, base - 30)], fill=INK, width=3)
        draw.rectangle([px, y + 8, px + 44, y + 34], fill=col)
        if star:
            draw.ellipse([px + 6, y + 14, px + 16, y + 24], fill=(250, 200, 0))
        else:
            draw.rectangle([px + 4, y + 18, px + 40, y + 24],
                           fill=(255, 255, 255))


# ------------------------------------------------------------------- layout
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 48  # margin
    CW = W - 2 * M  # 928

    # masthead
    f_eye = font(SANS_B, 17)
    draw_spaced(d, (M, 34), "THE WORLD IN ONE DAY", f_eye, GRAY, spacing=4)
    d.line([(M, 60), (W - M, 60)], fill=INK, width=2)
    date_txt = "THURSDAY 3 DECEMBER 2026"
    size = 62
    f_date = font(SERIF_B, size)
    while d.textlength(date_txt, font=f_date) > CW and size > 30:
        size -= 2
        f_date = font(SERIF_B, size)
    d.text((M - 3, 70), date_txt, font=f_date, fill=INK)
    f_sub = font(SANS, 21)
    d.text((M, 134),
           "Three stories that defined the day, as reported around the world.",
           font=f_sub, fill=GRAY)
    d.line([(M, 166), (W - M, 166)], fill=RED, width=5)

    # world map band with pins
    f_maplab = font(SANS_B, 14)
    d.text((M, 178), "WHERE IT HAPPENED", font=f_maplab, fill=GRAY)
    draw_map(d, M, 200, CW, 150)

    # three story cards
    cards = [
        dict(kicker="UKRAINE  •  EUROPE", accent=RED, scene=scene_kyiv,
             num="24", numlab="KILLED",
             head="RUSSIAN STRIKES HIT KYIV",
             body=("Strikes kill at least 24 and injure 90+ across Ukraine. "
                   "A drone damages the German embassy \u2014 the second "
                   "foreign mission hit in two days.")),
        dict(kicker="MAURITANIA  •  AFRICA", accent=BLUE, scene=scene_boat,
             num="224", numlab="DEAD",
             head="BOAT SINKS OFF WEST AFRICA",
             body=("A migrant boat from Senegal capsizes near Nouadhibou: "
                   "224 dead, 171 survived of 395 aboard, bound for "
                   "Spain\u2019s Canary Islands.")),
        dict(kicker="CHINA  •  ASIA", accent=GOLD, scene=scene_beijing,
             num="44", numlab="YEARS",
             head="XI HOSTS KIM IN BEIJING",
             body=("First North Korean state visit to China since 1982. "
                   "Xi and Kim agree to deepen ties as the visit enters "
                   "its second day.")),
    ]
    top, ch = 366, 420
    cw = (CW - 2 * 20) // 3  # 296
    f_kick = font(SANS_B, 15)
    f_num = font(SANS_B, 52)
    f_numlab = font(SANS_B, 16)
    f_head = font(SANS_B, 24)
    f_body = font(SANS, 17)
    for i, c in enumerate(cards):
        x = M + i * (cw + 20)
        d.rectangle([x, top, x + cw, top + ch], outline=INK, width=2)
        d.rectangle([x, top, x + cw, top + 8], fill=c["accent"])
        d.text((x + 14, top + 18), c["kicker"], font=f_kick, fill=c["accent"])
        c["scene"](d, x + 1, top + 44, cw - 2, 110)
        ny = top + 166
        d.text((x + 14, ny), c["num"], font=f_num, fill=c["accent"])
        nw = d.textlength(c["num"], font=f_num)
        d.text((x + 14 + nw + 10, ny + 26), c["numlab"], font=f_numlab,
               fill=GRAY)
        hy = ny + 62
        for line in wrap(d, c["head"], f_head, cw - 28):
            d.text((x + 14, hy), line, font=f_head, fill=INK)
            hy += 29
        by = hy + 8
        for line in wrap(d, c["body"], f_body, cw - 28):
            d.text((x + 14, by), line, font=f_body, fill=(40, 40, 40))
            by += 22

    # timeline strip
    ty = 800
    d.line([(M, ty), (W - M, ty)], fill=INK, width=2)
    f_tl = font(SANS_B, 15)
    d.text((M, ty + 10), "HOW THE DAY UNFOLDED  \u2014  UTC", font=f_tl,
           fill=GRAY)
    f_node = font(SANS_B, 16)
    f_nbody = font(SANS, 15)
    nodes = [
        ("OVERNIGHT", "Kyiv toll reported:\n24+ killed"),
        ("MORNING", "Boat toll leads\nthe world\u2019s news: 224"),
        ("THROUGH THE DAY", "Xi & Kim deepen\nties in Beijing"),
    ]
    ny = ty + 36
    d.line([(M, ny + 6), (W - M, ny + 6)], fill=FAINT, width=2)
    seg = CW // 3
    for i, (lab, txt) in enumerate(nodes):
        cx = M + i * seg + 10
        d.ellipse([cx - 6, ny, cx + 6, ny + 12], fill=RED)
        d.text((cx + 14, ny - 3), lab, font=f_node, fill=INK)
        ly = ny + 26
        for line in txt.split("\n"):
            d.text((cx, ly), line, font=f_nbody, fill=GRAY)
            ly += 19

    # also-reported strip: three columns
    ay = 896
    d.line([(M, ay), (W - M, ay)], fill=INK, width=2)
    f_also = font(SANS_B, 15)
    d.text((M, ay + 10), "ALSO REPORTED TODAY", font=f_also, fill=GRAY)
    f_item = font(SANS, 15)
    items = [
        "US Senate sends Epstein files bill to Trump \u2014 unanimous",
        "EU boards its first \u2018shadow fleet\u2019 tanker",
        "Spain: Feijoo to govern as PP wins 132 seats",
    ]
    iy = ay + 34
    for i, it in enumerate(items):
        ix = M + i * seg
        ly = iy
        for line in wrap(d, it, f_item, seg - 24):
            d.text((ix, ly), line, font=f_item, fill=INK)
            ly += 20

    # footer
    fy = 968
    d.line([(M, fy), (W - M, fy)], fill=INK, width=1)
    f_foot = font(SANS, 14)
    d.text((M, fy + 8),
           "Sources: BBC \u00b7 AP \u00b7 Reuters \u2014 figures as reported on 3 December 2026.",
           font=f_foot, fill=GRAY)
    d.text((W - M - d.textlength("All times UTC", font=f_foot), fy + 8),
           "All times UTC", font=f_foot, fill=GRAY)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry.png")
    img.save(out, optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
