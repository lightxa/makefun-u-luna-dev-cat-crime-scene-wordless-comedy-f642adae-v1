#!/usr/bin/env python3
"""Wordless cat comedy illustration, drawn entirely in code with Pillow.

A proud orange tabby sits beside an overturned flowerpot, soil and plant
spilled across the rug, wearing the face of a cat that did nothing.
No text, no lettering, no speech bubbles. Deterministic output.
"""
import math
import os
import random

from PIL import Image, ImageDraw

S = 2  # supersample factor, downscaled at the end for smooth edges
W = H = 1024

# Palette: warm cream wall, teal rug, orange tabby, terracotta, dark soil.
WALL = (250, 238, 214)
WALL_SHADE = (243, 226, 194)
FLOOR = (222, 178, 128)
FLOOR_LINE = (199, 152, 102)
BASEBOARD = (255, 250, 238)
RUG = (38, 128, 128)
RUG_RING = (52, 152, 148)
RUG_INNER = (46, 140, 138)
SHADOW = (0, 0, 0)
CAT = (242, 146, 58)
CAT_DARK = (214, 110, 34)
CAT_LIGHT = (252, 176, 96)
CREAM = (255, 240, 214)
PINK = (244, 140, 150)
PINK_DARK = (226, 104, 122)
EYE_AMBER = (245, 176, 64)
INK = (52, 36, 28)
TERRA = (196, 96, 58)
TERRA_DARK = (164, 72, 42)
TERRA_LIGHT = (220, 124, 78)
SOIL = (84, 56, 38)
SOIL_DARK = (62, 40, 26)
SOIL_LIGHT = (116, 82, 54)
LEAF = (74, 156, 76)
LEAF_DARK = (48, 118, 58)
LEAF_LIGHT = (116, 190, 96)
STEM = (64, 128, 66)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


def ellipse(d, x0, y0, x1, y1, **kw):
    d.ellipse(box(x0, y0, x1, y1), **kw)


def polygon(d, seq, **kw):
    d.polygon(pts(seq), **kw)


def line(d, seq, fill, width):
    d.line(pts(seq), fill=fill, width=int(sc(width)), joint="curve")


def leaf(d, cx, cy, length, width, angle_deg, fill):
    """Pointed oval leaf centered at cx,cy pointing along angle."""
    a = math.radians(angle_deg)
    ux, uy = math.cos(a), math.sin(a)
    vx, vy = -uy, ux
    tip = (cx + ux * length / 2, cy + uy * length / 2)
    base = (cx - ux * length / 2, cy - uy * length / 2)
    shape = []
    for t in [i / 12 for i in range(13)]:
        w = math.sin(math.pi * t) * width / 2
        px = base[0] + (tip[0] - base[0]) * t + vx * w
        py = base[1] + (tip[1] - base[1]) * t + vy * w
        shape.append((px, py))
    for t in [i / 12 for i in range(12, -1, -1)]:
        w = math.sin(math.pi * t) * width / 2
        px = base[0] + (tip[0] - base[0]) * t - vx * w
        py = base[1] + (tip[1] - base[1]) * t - vy * w
        shape.append((px, py))
    polygon(d, shape, fill=fill)
    line(d, [base, tip], fill=LEAF_DARK, width=3)


def draw():
    img = Image.new("RGB", (W * S, H * S), WALL)
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(42)

    # ---- room: wall, soft light patch, baseboard, floor ----
    d.rectangle(box(0, 0, W, 648), fill=WALL)
    polygon(d, [(60, 0), (430, 0), (300, 648), (0, 648)], fill=WALL_SHADE + (90,))
    d.rectangle(box(0, 648, W, H), fill=FLOOR)
    for y in (716, 792, 872, 956):
        line(d, [(0, y), (W, y)], fill=FLOOR_LINE, width=4)
    for x, y in ((180, 648), (520, 716), (860, 648), (330, 792), (700, 872), (120, 872)):
        line(d, [(x, y), (x - 26, y + 72)], fill=FLOOR_LINE, width=4)
    d.rectangle(box(0, 624, W, 656), fill=BASEBOARD)
    line(d, [(0, 624), (W, 624)], fill=(226, 210, 182), width=4)

    # ---- rug ----
    ellipse(d, 70, 700, 970, 985, fill=RUG)
    ellipse(d, 104, 722, 936, 964, fill=RUG_RING)
    ellipse(d, 150, 748, 890, 940, fill=RUG_INNER)

    # soft contact shadows
    ellipse(d, 205, 838, 585, 922, fill=SHADOW + (46,))
    ellipse(d, 600, 812, 955, 902, fill=SHADOW + (52,))

    # ---- soil spill: a fan from the pot mouth toward the cat ----
    spill = [(700, 690), (640, 716), (566, 742), (505, 792), (478, 848),
             (540, 888), (650, 892), (740, 862), (768, 800), (748, 726)]
    polygon(d, spill, fill=SOIL)
    for cx, cy, r in ((620, 780, 52), (556, 826, 44), (680, 830, 48),
                      (520, 776, 30), (716, 752, 40), (610, 856, 38)):
        ellipse(d, cx - r, cy - r * 0.62, cx + r, cy + r * 0.62, fill=SOIL)
    for _ in range(90):
        cx = rng.uniform(490, 760)
        cy = rng.uniform(730, 880)
        r = rng.uniform(3, 9)
        col = SOIL_LIGHT if rng.random() < 0.5 else SOIL_DARK
        ellipse(d, cx - r, cy - r * 0.7, cx + r, cy + r * 0.7, fill=col)
    # stray clumps that escaped onto the rug and floor
    for cx, cy, r in ((452, 884, 13), (486, 912, 9), (806, 896, 12),
                      (858, 922, 8), (430, 826, 8), (770, 700, 9)):
        ellipse(d, cx - r, cy - r * 0.65, cx + r, cy + r * 0.65, fill=SOIL)
        ellipse(d, cx - r * 0.4, cy - r * 0.5, cx + r * 0.3, cy, fill=SOIL_LIGHT)

    # paw prints in the soil, leading straight back to the suspect
    for cx, cy, ang in ((596, 812, -18), (548, 842, 12), (505, 820, -14)):
        ellipse(d, cx - 13, cy - 10, cx + 13, cy + 12, fill=SOIL_DARK)
        for dx, dy in ((-16, -14), (-5, -19), (6, -19), (16, -13)):
            ellipse(d, cx + dx - 5, cy + dy - 6, cx + dx + 5, cy + dy + 6,
                    fill=SOIL_DARK)

    # ---- overturned flowerpot, mouth facing the cat ----
    # body tapering from rim (left) to base (right)
    polygon(d, [(692, 612), (898, 652), (898, 812), (692, 852)], fill=TERRA)
    polygon(d, [(692, 612), (898, 652), (898, 706), (692, 678)], fill=TERRA_LIGHT)
    polygon(d, [(692, 792), (898, 762), (898, 812), (692, 852)], fill=TERRA_DARK)
    # decorative band lines along the body
    line(d, [(700, 700), (896, 730)], fill=TERRA_DARK, width=6)
    line(d, [(700, 762), (896, 748)], fill=TERRA_DARK, width=6)
    # base end cap
    ellipse(d, 866, 648, 932, 816, fill=TERRA_DARK)
    ellipse(d, 878, 666, 922, 798, fill=TERRA)
    ellipse(d, 890, 716, 912, 750, fill=TERRA_DARK)
    # rim and dark mouth full of soil
    ellipse(d, 640, 596, 746, 868, fill=TERRA_LIGHT)
    ellipse(d, 652, 610, 734, 854, fill=TERRA)
    ellipse(d, 664, 628, 722, 836, fill=SOIL_DARK)
    ellipse(d, 672, 648, 716, 820, fill=SOIL)
    for _ in range(26):
        cx = rng.uniform(676, 714)
        cy = rng.uniform(656, 812)
        r = rng.uniform(3, 7)
        ellipse(d, cx - r, cy - r, cx + r, cy + r, fill=SOIL_LIGHT)

    # ---- the plant, sprawled out of the mouth across the soil ----
    stems = [
        [(692, 700), (620, 668), (548, 676), (492, 716)],
        [(692, 736), (612, 742), (540, 782), (500, 830)],
        [(694, 668), (640, 612), (576, 584), (522, 600)],
        [(690, 772), (626, 806), (572, 852)],
    ]
    for st in stems:
        line(d, st, fill=STEM, width=9)
    # roots dangling from the mouth
    for rx, ry in ((676, 660), (684, 700), (680, 748), (688, 792)):
        line(d, [(rx, ry), (rx - 34, ry + 16), (rx - 58, ry + 8)],
             fill=(196, 168, 128), width=5)
    leaves = [
        (492, 716, 118, 52, 168, LEAF), (528, 664, 104, 46, 196, LEAF_LIGHT),
        (500, 830, 110, 50, 140, LEAF_DARK), (548, 776, 96, 44, 176, LEAF),
        (522, 600, 112, 50, 188, LEAF), (584, 576, 96, 42, 214, LEAF_LIGHT),
        (572, 852, 92, 42, 128, LEAF_LIGHT), (612, 700, 88, 40, 160, LEAF_DARK),
        (640, 620, 84, 38, 206, LEAF), (620, 812, 80, 36, 150, LEAF),
    ]
    for cx, cy, ln, wd, ang, col in leaves:
        leaf(d, cx, cy, ln, wd, ang, col)

    # ---- the cat: sitting tall, chest out, deeply innocent ----
    # tail curling around the front, neat as you please
    tail = [(548, 820), (596, 862), (566, 902), (478, 916), (396, 908)]
    line(d, tail, fill=CAT_DARK, width=52)
    line(d, tail, fill=CAT, width=42)
    for tx, ty in ((578, 846), (540, 888), (472, 906)):
        line(d, [(tx - 8, ty - 18), (tx + 10, ty + 16)], fill=CAT_DARK, width=10)

    # haunches and body
    ellipse(d, 196, 668, 386, 902, fill=CAT)
    ellipse(d, 404, 668, 588, 902, fill=CAT)
    ellipse(d, 222, 428, 562, 896, fill=CAT)
    ellipse(d, 292, 540, 492, 886, fill=CREAM)  # proud chest and belly
    # side stripes
    for sx, sy, ex, ey in ((238, 560, 300, 584), (232, 632, 296, 650),
                           (546, 560, 486, 584), (552, 632, 490, 650)):
        line(d, [(sx, sy), (ex, ey)], fill=CAT_DARK, width=13)
    # hind paws peeking out
    ellipse(d, 214, 852, 330, 908, fill=CAT_LIGHT)
    ellipse(d, 452, 852, 568, 908, fill=CAT_LIGHT)
    for px in (252, 284, 492, 524):
        line(d, [(px, 862), (px, 894)], fill=CAT_DARK, width=6)

    # straight front leg, planted like an alibi
    d.rounded_rectangle(box(330, 652, 388, 884), radius=sc(28), fill=CAT)
    ellipse(d, 318, 842, 402, 900, fill=CAT_LIGHT)
    for px in (344, 368):
        line(d, [(px, 852), (px, 886)], fill=CAT_DARK, width=6)
    # a little soil on that paw, purely circumstantial
    ellipse(d, 350, 856, 378, 880, fill=SOIL)

    # raised front paw: who, me? Arm routed clear of the belly so it reads.
    line(d, [(486, 692), (562, 634), (592, 562)], fill=CAT_DARK, width=66)
    line(d, [(486, 692), (562, 634), (592, 562)], fill=CAT, width=54)
    ellipse(d, 548, 500, 636, 594, fill=CAT_LIGHT)
    ellipse(d, 574, 540, 612, 580, fill=PINK)          # main pad
    for tx, ty in ((564, 522), (592, 510), (618, 524)):
        ellipse(d, tx - 11, ty - 13, tx + 11, ty + 13, fill=PINK)

    # ears
    polygon(d, [(262, 252), (238, 104), (368, 176)], fill=CAT)
    polygon(d, [(522, 252), (546, 104), (416, 176)], fill=CAT)
    polygon(d, [(276, 226), (262, 142), (336, 186)], fill=PINK)
    polygon(d, [(508, 226), (522, 142), (448, 186)], fill=PINK)

    # head
    ellipse(d, 212, 158, 572, 518, fill=CAT)
    ellipse(d, 262, 356, 522, 518, fill=CREAM)  # muzzle and cheeks
    ellipse(d, 212, 158, 572, 300, fill=CAT)    # restore forehead over muzzle
    # forehead stripes
    for sx in (336, 392, 448):
        line(d, [(sx, 186), (sx, 244)], fill=CAT_DARK, width=14)
    # cheek stripes
    line(d, [(228, 352), (292, 368)], fill=CAT_DARK, width=11)
    line(d, [(556, 352), (492, 368)], fill=CAT_DARK, width=11)

    # huge innocent eyes, gazing up and away from the evidence
    for cx in (318, 466):
        ellipse(d, cx - 56, 272, cx + 56, 392, fill=(255, 255, 255))
        ellipse(d, cx - 44, 284, cx + 44, 380, fill=EYE_AMBER)
        # pupils shifted up-left, away from the pot on the right
        ellipse(d, cx - 34, 292, cx + 6, 356, fill=INK)
        ellipse(d, cx - 28, 298, cx - 8, 322, fill=(255, 255, 255))
        ellipse(d, cx - 6, 336, cx + 6, 350, fill=(255, 255, 255))
        # raised brow arcs of pure surprise
        d.arc(box(cx - 58, 238, cx + 58, 318), start=200, end=340,
              fill=CAT_DARK, width=int(sc(9)))

    # nose and tiny closed mouth
    polygon(d, [(368, 404), (416, 404), (392, 432)], fill=PINK_DARK)
    line(d, [(392, 432), (392, 448)], fill=INK, width=6)
    d.arc(box(356, 428, 394, 468), start=20, end=150, fill=INK, width=int(sc(6)))
    d.arc(box(390, 428, 428, 468), start=30, end=160, fill=INK, width=int(sc(6)))
    # blush
    ellipse(d, 252, 404, 322, 448, fill=PINK + (120,))
    ellipse(d, 462, 404, 532, 448, fill=PINK + (120,))
    # whiskers
    for wy, ey in ((404, 388), (428, 428), (452, 466)):
        line(d, [(300, wy), (196, ey)], fill=(176, 132, 96), width=6)
        line(d, [(484, wy), (588, ey)], fill=(176, 132, 96), width=6)

    # ---- foreground mess, drawn last so the evidence cannot hide ----
    # soil mound spilling from the pot mouth across the front of the rug
    mound = [(700, 776), (640, 812), (588, 856), (596, 900), (676, 922),
             (782, 910), (828, 862), (796, 806), (740, 776)]
    polygon(d, mound, fill=SOIL)
    for cx, cy, r in ((676, 856, 54), (748, 848, 46), (622, 880, 34)):
        ellipse(d, cx - r, cy - r * 0.6, cx + r, cy + r * 0.6, fill=SOIL)
    for _ in range(70):
        cx = rng.uniform(600, 820)
        cy = rng.uniform(800, 912)
        r = rng.uniform(3, 9)
        col = SOIL_LIGHT if rng.random() < 0.5 else SOIL_DARK
        ellipse(d, cx - r, cy - r * 0.7, cx + r, cy + r * 0.7, fill=col)
    # plant sprawled over the mound, leaves big and unmistakable
    line(d, [(700, 800), (636, 836), (578, 884)], fill=STEM, width=10)
    line(d, [(706, 772), (652, 778), (600, 812)], fill=STEM, width=9)
    for cx, cy, ln, wd, ang, col in (
            (578, 884, 126, 58, 146, LEAF), (600, 812, 118, 54, 172, LEAF_LIGHT),
            (648, 868, 104, 48, 118, LEAF_DARK), (664, 788, 96, 44, 196, LEAF),
            (736, 884, 100, 46, 96, LEAF_LIGHT)):
        leaf(d, cx, cy, ln, wd, ang, col)
    # fresh paw prints crossing the mound toward the cat
    for cx, cy in ((716, 862), (660, 892), (606, 862)):
        ellipse(d, cx - 14, cy - 11, cx + 14, cy + 13, fill=SOIL_DARK)
        for dx, dy in ((-17, -15), (-6, -20), (6, -20), (17, -14)):
            ellipse(d, cx + dx - 5, cy + dy - 6, cx + dx + 5, cy + dy + 6,
                    fill=SOIL_DARK)
    # a few soil chunks still settling, arcing from pot to cat
    for cx, cy, r in ((668, 528, 8), (706, 496, 6), (742, 540, 7),
                      (688, 584, 6)):
        ellipse(d, cx - r, cy - r, cx + r, cy + r, fill=SOIL)

    # one incriminating leaf resting on the head
    leaf(d, 486, 150, 128, 56, -38, LEAF)
    line(d, [(440, 176), (416, 196)], fill=STEM, width=6)
    # a dusting of soil on the forehead
    for cx, cy, r in ((300, 238, 7), (322, 222, 5), (282, 258, 5)):
        ellipse(d, cx - r, cy - r, cx + r, cy + r, fill=SOIL)

    return img.resize((W, H), Image.LANCZOS)


def main():
    img = draw()
    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.path.join(here, "output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    img.save(path, "PNG", optimize=True)

    # Also mirror to /output/entry.png when that location is writable.
    try:
        os.makedirs("/output", exist_ok=True)
        img.save("/output/entry.png", "PNG", optimize=True)
    except OSError:
        pass

    check = Image.open(path)
    size = os.path.getsize(path)
    assert check.size == (1024, 1024), check.size
    assert check.format == "PNG", check.format
    assert size <= 1024 * 1024, size
    print(f"entry.png {check.size[0]}x{check.size[1]} {size} bytes")


if __name__ == "__main__":
    main()
