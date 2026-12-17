"""One Image: a tiny robot proudly holding a lopsided sourdough.

Design: a single clean comic idea, readable at a glance. A small
round-headed kitchen robot, dusted white with flour and wearing a
tilted chef hat, lifts a loaf almost as wide as itself. The loaf is
the joke: one end swollen huge, the other pinched flat, tilting
like a sinking ship — while the robot beams up at it, utterly
proud. Warm cream wall, teal tiles, wooden counter, no text.

Stdlib only: shapes are scanline-filled into an RGB buffer and the
PNG is encoded with zlib + struct, so it runs in a bare grader.
"""

import math
import os
import random
import struct
import zlib
from pathlib import Path

W = H = 1024
buf = bytearray(W * H * 3)


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(color)


def blend(x, y, color, alpha):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            buf[i + k] = int(buf[i + k] * (1 - alpha) + color[k] * alpha)


def span(y, x0, x1, color, alpha=1.0):
    x0, x1 = max(0, int(x0)), min(W - 1, int(x1))
    if y < 0 or y >= H or x1 < x0:
        return
    if alpha >= 1.0:
        i = (y * W + x0) * 3
        buf[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)
    else:
        for x in range(x0, x1 + 1):
            blend(x, y, color, alpha)


def rect(x0, y0, x1, y1, color, alpha=1.0):
    for y in range(int(y0), int(y1) + 1):
        span(y, x0, x1, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(y, cx - dx, cx + dx, color, alpha)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, alpha)


def polygon(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
            if ay == by:
                continue
            if min(ay, by) <= y < max(ay, by):
                xs.append(ax + (y - ay) * (bx - ax) / (by - ay))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, xs[i], xs[i + 1], color, alpha)


def thick_line(x0, y0, x1, y1, width, color, alpha=1.0):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0)))
    for s in range(steps + 1):
        t = s / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, color, alpha)


def arc(cx, cy, r, a0, a1, width, color, alpha=1.0):
    steps = max(8, int(abs(a1 - a0) * r))
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        circle(cx + r * math.cos(a), cy + r * math.sin(a), width / 2, color, alpha)


def outline_ellipse(cx, cy, rx, ry, width, color):
    for s in range(220):
        a = 2 * math.pi * s / 220
        circle(cx + rx * math.cos(a), cy + ry * math.sin(a), width / 2, color)


# Palette: warm bakery cream, teal tile, crust gold, robot mint/steel.
CREAM = (252, 240, 214)
WALL_LOW = (246, 222, 178)
TEAL = (94, 164, 156)
TEAL_D = (70, 134, 128)
WOOD = (176, 116, 70)
WOOD_D = (140, 88, 50)
CRUST = (214, 144, 62)
CRUST_D = (172, 102, 38)
CRUST_L = (240, 186, 104)
STEEL = (196, 212, 218)
STEEL_D = (120, 142, 152)
MINT = (140, 216, 196)
INK = (43, 52, 64)
WHITE = (255, 253, 248)
PINK = (250, 164, 158)
RED = (216, 84, 72)


def background():
    for y in range(H):  # gentle vertical wall gradient
        t = y / H
        c = tuple(int(CREAM[k] + (WALL_LOW[k] - CREAM[k]) * t) for k in range(3))
        span(y, 0, W - 1, c)
    rect(0, 560, W, 800, TEAL)  # tile band behind the counter
    for x in range(0, W + 1, 128):
        rect(x - 3, 560, x + 3, 800, TEAL_D)
    rect(0, 676, W, 684, TEAL_D)
    rect(0, 560, W, 568, TEAL_D)
    rect(0, 792, W, 800, TEAL_D)
    rect(0, 800, W, H, WOOD)  # counter top and front
    rect(0, 800, W, 828, (196, 136, 84))
    for x in range(60, W, 170):
        rect(x, 856, x + 6, 1000, WOOD_D)
    ellipse(512, 946, 330, 42, (90, 52, 28), 0.35)  # soft ground shadow


def props():
    # Shelf with two jars on the left wall, clear of the raised loaf.
    rect(46, 668, 272, 686, WOOD_D)
    for cx, body, lid in ((108, (244, 200, 120), RED), (204, (250, 240, 220), TEAL_D)):
        rect(cx - 34, 572, cx + 34, 668, body)
        ellipse(cx, 668, 34, 9, body)
        rect(cx - 38, 554, cx + 38, 574, lid)
        ellipse(cx - 12, 616, 8, 30, WHITE, 0.45)
    # Hanging lamp, upper right corner, with a warm glow.
    thick_line(928, 0, 928, 104, 8, INK)
    polygon([(856, 178), (1000, 178), (962, 104), (894, 104)], RED)
    circle(928, 184, 24, (255, 226, 140))
    ellipse(928, 220, 150, 100, (255, 226, 140), 0.16)
    # Rolling pin resting on the counter, right side.
    thick_line(742, 880, 918, 856, 44, (222, 170, 110))
    thick_line(706, 886, 746, 880, 20, WOOD_D)
    thick_line(914, 857, 954, 851, 20, WOOD_D)
    # Flour sack slumped on the counter, left side.
    polygon([(96, 902), (120, 792), (196, 776), (238, 806), (246, 902)], (238, 224, 196))
    ellipse(170, 792, 62, 20, WHITE)
    ellipse(170, 906, 86, 14, (120, 84, 48), 0.30)
    thick_line(128, 846, 214, 846, 7, (196, 160, 110))
    circle(170, 864, 20, RED, 0.85)  # sack label
    circle(170, 864, 11, (250, 240, 220))


def loaf():
    """The hero: a sourdough swollen at one end, pinched at the other."""
    tilt = math.radians(-13)
    cx, cy = 512, 308

    def rot(x, y):
        return (cx + x * math.cos(tilt) - y * math.sin(tilt),
                cy + x * math.sin(tilt) + y * math.cos(tilt))

    # Body from a wobbly outline: fat left shoulder, sagging right tip.
    pts = []
    for s in range(90):
        a = 2 * math.pi * s / 90
        bulge = 1.0 + 0.52 * max(0.0, -math.cos(a)) - 0.42 * max(0.0, math.cos(a))
        x = 330 * math.cos(a)
        y = 150 * math.sin(a) * bulge - 34 * max(0.0, -math.cos(a))
        y += 46 * max(0.0, math.cos(a)) ** 3  # the pinched end droops
        pts.append(rot(x, y))
    polygon(pts, CRUST)
    # Toasted rim traced along the lower outline, pale belly highlight.
    for s in range(61):
        a = math.pi * s / 60
        bulge = 1.0 + 0.52 * max(0.0, -math.cos(a)) - 0.42 * max(0.0, math.cos(a))
        x = 322 * math.cos(a)
        y = 146 * math.sin(a) * bulge - 34 * max(0.0, -math.cos(a))
        y += 46 * max(0.0, math.cos(a)) ** 3
        circle(*rot(x, y), 15, CRUST_D, 0.65)
    ellipse(*rot(-120, -72), 190, 62, CRUST_L, 0.75)
    # Three proud score slashes opening pale along the top.
    for ox, oy in ((-190, -96), (-40, -118), (110, -92)):
        for s in range(26):
            t = s / 25
            x, y = rot(ox - 58 + 116 * t, oy + 30 * math.sin(t * math.pi))
            circle(x, y, 13 - 6 * abs(t - 0.5) * 2, (250, 228, 178))
    # A dusting of flour still sitting on the crust.
    rng = random.Random(171)
    for _ in range(130):
        x, y = rot(rng.uniform(-300, 250), rng.uniform(-140, 30))
        circle(x, y, rng.uniform(2, 6), WHITE, 0.55)


def robot():
    # Stubby legs and big feet planted wide under the load.
    thick_line(452, 828, 438, 918, 40, STEEL_D)
    thick_line(572, 828, 586, 918, 40, STEEL_D)
    ellipse(428, 932, 58, 24, INK)
    ellipse(596, 932, 58, 24, INK)
    # Pear-shaped body in a floury apron.
    polygon([(404, 712), (620, 712), (656, 876), (368, 876)], MINT)
    polygon([(448, 748), (576, 748), (606, 876), (418, 876)], WHITE)
    rect(448, 748, 576, 772, (240, 232, 214))
    circle(512, 812, 17, RED)  # one brave apron button
    thick_line(404, 732, 620, 732, 10, STEEL_D)
    # Arms raised high overhead, mitten hands cupping the loaf beneath.
    thick_line(420, 740, 278, 478, 46, STEEL)
    thick_line(604, 740, 746, 484, 46, STEEL)
    circle(268, 466, 40, STEEL_D)
    circle(756, 472, 40, STEEL_D)
    for dx in (-26, 0, 26):  # stubby fingers gripping the crust
        thick_line(268 + dx, 444, 268 + dx * 1.2, 400, 17, STEEL_D)
        thick_line(756 + dx, 450, 756 + dx * 1.2, 408, 17, STEEL_D)
    # Round head held high under the loaf, ears, antenna ball peeking out.
    thick_line(636, 520, 676, 468, 12, STEEL_D)
    circle(682, 458, 22, RED)
    circle(674, 450, 7, WHITE, 0.8)
    circle(382, 612, 34, STEEL_D)
    circle(642, 612, 34, STEEL_D)
    circle(382, 612, 16, MINT)
    circle(642, 612, 16, MINT)
    rect(392, 500, 632, 720, STEEL)
    ellipse(512, 500, 120, 34, STEEL)
    ellipse(512, 720, 120, 34, STEEL)
    # Face screen: eyes squeezed shut with pride, open smiling mouth.
    rect(428, 544, 596, 692, INK)
    ellipse(512, 544, 84, 22, INK)
    ellipse(512, 692, 84, 22, INK)
    arc(472, 608, 26, math.radians(200), math.radians(340), 11, (140, 240, 220))
    arc(552, 608, 26, math.radians(200), math.radians(340), 11, (140, 240, 220))
    arc(512, 628, 34, math.radians(15), math.radians(165), 12, (255, 214, 120))
    circle(452, 648, 17, PINK, 0.85)
    circle(572, 648, 17, PINK, 0.85)
    # (The chef hat ends up perched on the loaf itself — see hat_on_loaf.)


def hat_on_loaf():
    """The robot's chef hat, knocked onto the loaf's swollen end."""
    ellipse(316, 168, 84, 26, WHITE)
    circle(268, 138, 42, WHITE)
    circle(320, 118, 52, WHITE)
    circle(370, 140, 40, WHITE)
    rect(244, 156, 388, 184, (240, 236, 226))
    ellipse(316, 186, 72, 10, (120, 84, 48), 0.25)


def flour_dust():
    rng = random.Random(99)
    # White dusting across head, shoulders, apron and counter.
    for _ in range(240):
        zone = rng.choice([(512, 500, 190, 60), (512, 800, 150, 110),
                           (512, 880, 380, 60), (310, 520, 90, 110), (714, 526, 90, 110)])
        x = rng.gauss(zone[0], zone[2] / 2)
        y = rng.gauss(zone[1], zone[3] / 2)
        circle(x, y, rng.uniform(2, 7), WHITE, rng.uniform(0.35, 0.8))
    # Two flour puffs still hanging in the air.
    for cx, cy in ((238, 430), (792, 452)):
        for dx, dy, r in ((0, 0, 34), (-30, 12, 24), (30, 10, 26), (0, -24, 22)):
            circle(cx + dx, cy + dy, r, WHITE, 0.5)


def write_png(path):
    raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    path.write_bytes(png)


def main():
    background()
    props()
    robot()       # robot first so the loaf overlaps its raised hands
    loaf()
    hat_on_loaf()
    flour_dust()
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    out = Path(env) if env else Path(__file__).resolve().parent
    out.mkdir(parents=True, exist_ok=True)
    write_png(out / "entry.png")


if __name__ == "__main__":
    main()
