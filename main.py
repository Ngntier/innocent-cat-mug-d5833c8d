#!/usr/bin/env python3
"""A flat-illustration scene: an orange tabby, halo and all, sitting in
perfect innocence beside a mug that has somehow fallen over by itself.
Rendered at 2x and box-downscaled for smooth edges; stdlib only."""
import math, os, struct, zlib

S = 2                      # supersample factor
W = H = 1024 * S
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def span(y, x0, x1, c):
    y = int(y); x0 = max(0, int(x0)); x1 = min(W - 1, int(x1))
    if 0 <= y < H and x1 >= x0:
        i = (y * W + x0) * 3
        px[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x, y, w, h, c):
    for yy in range(int(y * S), int((y + h) * S)):
        span(yy, x * S, (x + w) * S, c)


def grad(x, y, w, h, top, bot):
    for yy in range(int(y * S), int((y + h) * S)):
        t = (yy / S - y) / h
        span(yy, x * S, (x + w) * S,
             tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3)))


def ellipse(cx, cy, rx, ry, c, rot=0.0):
    ca, sa = math.cos(rot), math.sin(rot)
    ext = math.hypot(rx, ry)
    for yy in range(int((cy - ext) * S), int((cy + ext) * S) + 1):
        dy = yy / S - cy
        # solve |A t + B|^2 = 1 along the row for the rotated ellipse
        ax, ay = ca / rx, -sa / ry
        bx, by = dy * sa / rx, dy * ca / ry
        qa = ax * ax + ay * ay
        qb = 2 * (ax * bx + ay * by)
        qc = bx * bx + by * by - 1
        disc = qb * qb - 4 * qa * qc
        if disc < 0:
            continue
        r = math.sqrt(disc)
        span(yy, (cx + (-qb - r) / (2 * qa)) * S,
             (cx + (-qb + r) / (2 * qa)) * S, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def poly(pts, c):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        y = yy / S
        xs = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            span(yy, a * S, b * S, c)


def line(x1, y1, x2, y2, w, c):
    n = max(2, int(math.hypot(x2 - x1, y2 - y1) * S))
    for i in range(n + 1):
        t = i / n
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, c)


def arc(cx, cy, rx, ry, a0, a1, w, c):
    n = max(8, int(abs(a1 - a0) * max(rx, ry) * S / 2))
    prev = None
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], w, c)
        prev = p


def rrect(x, y, w, h, r, c):
    rect(x + r, y, w - 2 * r, h, c)
    rect(x, y + r, w, h - 2 * r, c)
    for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)):
        circle(cx, cy, r, c)


# palette
CREAM, WALL = (253, 240, 214), (250, 226, 188)
WOOD, WOOD_D = (176, 116, 72), (146, 90, 54)
ORANGE, ORANGE_D, ORANGE_L = (244, 150, 62), (214, 110, 38), (255, 190, 110)
CREAM_FUR, PINK = (255, 238, 214), (247, 168, 168)
INK, TEAL, TEAL_D = (58, 40, 34), (38, 150, 150), (26, 112, 116)
COFFEE, COFFEE_L = (96, 54, 30), (140, 88, 50)
GREEN, GOLD = (64, 160, 96), (250, 196, 64)


def room():
    grad(0, 0, 1024, 700, (255, 243, 216), WALL)
    # window with morning light, top right
    rrect(712, 64, 252, 300, 18, (255, 252, 240))
    rrect(728, 80, 220, 268, 12, (186, 226, 240))
    circle(886, 150, 42, (255, 224, 130))
    ellipse(792, 150, 58, 26, (255, 255, 255))
    ellipse(830, 132, 44, 22, (255, 255, 255))
    rect(832, 80, 12, 268, (255, 252, 240))
    rect(728, 206, 220, 12, (255, 252, 240))
    # light shaft
    poly([(712, 364), (964, 364), (1024, 700), (560, 700)], (255, 238, 196))
    # crooked picture frame, top left (something happened here)
    poly([(92, 96), (300, 74), (318, 262), (110, 284)], WOOD_D)
    poly([(112, 114), (286, 96), (300, 246), (126, 264)], (214, 236, 228))
    circle(176, 168, 30, GOLD)
    poly([(126, 264), (210, 178), (262, 240), (300, 246)], (120, 178, 140))
    # hanging plant
    line(560, 0, 560, 74, 5, WOOD_D)
    poly([(516, 74), (604, 74), (588, 140), (532, 140)], (198, 96, 70))
    for dx, dy, r in ((-46, 66, 26), (-18, 46, 30), (20, 44, 30),
                      (48, 70, 24), (0, 70, 32)):
        ellipse(560 + dx, dy + 30, r, r * 0.62, (92, 168, 104), dx / 60)
    # tabletop
    grad(0, 690, 1024, 334, WOOD, WOOD_D)
    rect(0, 690, 1024, 10, (198, 140, 92))
    for y in (764, 846, 930):
        rect(0, y, 1024, 5, (128, 78, 46))
    for x, y in ((180, 728), (700, 806), (330, 890), (880, 726), (90, 972)):
        ellipse(x, y, 46, 7, (150, 94, 56))


def paw_print(x, y, s, rot):
    ellipse(x, y, 17 * s, 13 * s, COFFEE, rot)
    for dx, dy in ((-20, -14), (-7, -20), (7, -20), (20, -14)):
        ca, sa = math.cos(rot), math.sin(rot)
        ellipse(x + (dx * ca - dy * sa) * s, y + (dx * sa + dy * ca) * s,
                6.5 * s, 8 * s, COFFEE, rot)


def mug_and_spill():
    # glossy spill spreading from the fallen mug toward the viewer
    ellipse(742, 884, 238, 58, COFFEE)
    ellipse(560, 916, 150, 40, COFFEE)
    ellipse(880, 850, 120, 34, COFFEE)
    ellipse(700, 872, 150, 30, COFFEE_L)
    ellipse(640, 862, 74, 13, (196, 140, 92))
    for x, y, r in ((512, 862, 13), (966, 912, 16), (900, 956, 11),
                    (452, 916, 10), (990, 846, 9)):
        ellipse(x, y, r, r * 0.5, COFFEE)
    # incriminating coffee paw prints, marching away from the scene
    paw_print(628, 946, 0.95, -0.5)
    paw_print(538, 972, 0.9, -0.9)
    paw_print(452, 950, 0.85, -1.25)
    # a last stream still pouring from the mug's mouth
    poly([(688, 806), (716, 812), (700, 884), (668, 880)], COFFEE)
    # the mug, on its side, mouth toward the spill
    ellipse(806, 800, 128, 40, (120, 72, 44))          # soft shadow
    poly([(700, 700), (852, 664), (884, 806), (724, 844)], TEAL)
    poly([(700, 700), (852, 664), (862, 716), (712, 750)], TEAL_D)
    ellipse(852, 735, 34, 74, TEAL_D, 0.22)             # base rim
    ellipse(852, 735, 24, 60, (70, 170, 170), 0.22)
    ellipse(706, 772, 30, 74, (240, 248, 246), 0.16)    # open mouth
    ellipse(706, 772, 21, 58, COFFEE, 0.16)
    arc(884, 700, 62, 58, -1.9, 1.15, 30, TEAL)        # handle, skyward
    arc(884, 700, 62, 58, -1.9, 1.15, 14, TEAL_D)
    # a paw print stamped on the mug itself
    paw_print(786, 756, 0.8, 0.4)
    # last drops escaping + motion arcs
    for x, y, r in ((664, 812, 12), (632, 846, 9), (678, 752, 8)):
        circle(x, y, r, COFFEE)
    arc(792, 742, 196, 150, -2.5, -1.95, 9, (214, 160, 96))
    arc(792, 742, 238, 184, -2.45, -2.0, 9, (214, 160, 96))
    # steam curling off the spill
    for x0 in (640, 760):
        pts = [(x0 + 26 * math.sin(t * 5.2), 830 - t * 150)
               for t in (i / 40 for i in range(41))]
        for a, b in zip(pts, pts[1:]):
            line(a[0], a[1], b[0], b[1], 6, (238, 228, 212))


def cat():
    ellipse(372, 902, 252, 44, (120, 72, 44))           # shadow
    # tail curling round the front, tip suspiciously near the spill
    arc(372, 838, 238, 84, 0.15, 2.95, 52, ORANGE)
    arc(372, 838, 238, 84, 0.15, 0.75, 52, ORANGE_D)
    for a in (1.15, 1.7, 2.25):
        x, y = 372 + 238 * math.cos(a), 838 + 84 * math.sin(a)
        line(x - 8, y - 24, x + 8, y + 24, 15, ORANGE_D)
    # haunches + body
    ellipse(238, 786, 104, 128, ORANGE, 0.35)
    ellipse(502, 786, 104, 128, ORANGE, -0.35)
    ellipse(370, 700, 178, 216, ORANGE)
    ellipse(370, 736, 112, 164, CREAM_FUR)              # chest bib
    for x, y, r in ((222, 640, 0.7), (518, 640, -0.7), (210, 724, 0.9),
                    (530, 724, -0.9)):
        line(x, y, x + 44 * math.sin(r), y + 40, 16, ORANGE_D)
    # front legs, paws neatly together (but one is coffee-stained)
    rrect(300, 742, 56, 158, 26, ORANGE)
    rrect(388, 742, 56, 158, 26, ORANGE)
    ellipse(328, 904, 42, 24, CREAM_FUR)
    ellipse(416, 904, 42, 24, CREAM_FUR)
    paw_print(416, 902, 0.62, 0.15)                     # the evidence
    for x in (312, 328, 344, 400, 432):
        line(x, 892, x, 912, 5, (214, 170, 140))
    # ears
    poly([(238, 420), (262, 262), (378, 348)], ORANGE)
    poly([(502, 420), (478, 262), (362, 348)], ORANGE)
    poly([(268, 392), (282, 304), (344, 356)], PINK)
    poly([(472, 392), (458, 304), (396, 356)], PINK)
    # head
    ellipse(370, 452, 172, 150, ORANGE)
    ellipse(370, 516, 104, 78, CREAM_FUR)               # muzzle
    for dx in (-52, 0, 52):                             # forehead stripes
        line(370 + dx, 318, 370 + dx * 0.8, 368, 15, ORANGE_D)
    for sx in (-1, 1):                                  # cheek stripes
        line(370 + sx * 150, 470, 370 + sx * 104, 486, 13, ORANGE_D)
        line(370 + sx * 146, 516, 370 + sx * 104, 524, 13, ORANGE_D)
    # halo of total innocence
    arc(370, 238, 86, 24, 0, 2 * math.pi, 15, GOLD)
    arc(370, 238, 86, 24, 3.4, 5.6, 15, (255, 226, 140))
    # huge innocent eyes, gazing up and away from the mug
    for cx in (296, 444):
        ellipse(cx, 452, 46, 54, (255, 255, 255))
        ellipse(cx - 12, 434, 30, 38, GREEN)
        ellipse(cx - 13, 434, 15, 26, INK)
        circle(cx - 24, 416, 11, (255, 255, 255))
        circle(cx - 2, 452, 6, (255, 255, 255))
        arc(cx, 446, 48, 56, 3.35, 6.05, 8, INK)        # upper lash line
    # raised brows: who, me?
    arc(296, 392, 44, 26, 3.5, 5.9, 10, ORANGE_D)
    arc(444, 392, 44, 26, 3.5, 5.9, 10, ORANGE_D)
    # nose + tiny 'o' of surprise
    poly([(352, 512), (388, 512), (370, 532)], (232, 110, 128))
    ellipse(370, 560, 15, 19, INK)
    ellipse(370, 566, 8, 9, (190, 90, 100))
    # blush + whiskers
    ellipse(252, 528, 34, 18, (250, 178, 158))
    ellipse(488, 528, 34, 18, (250, 178, 158))
    for sx in (-1, 1):
        for dy, tilt in ((-16, -14), (2, 2), (20, 18)):
            line(370 + sx * 62, 522 + dy, 370 + sx * 196, 522 + dy + tilt,
                 5, (255, 250, 240))


def save(path):
    small = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        r0, r1 = (2 * y) * W * 3, (2 * y + 1) * W * 3
        out = y * 1024 * 3
        for x in range(1024):
            i0, i1 = r0 + 6 * x, r1 + 6 * x
            for k in range(3):
                small[out + 3 * x + k] = (
                    px[i0 + k] + px[i0 + 3 + k] +
                    px[i1 + k] + px[i1 + 3 + k] + 2) // 4
    raw = b''.join(b'\x00' + bytes(small[y * 3072:(y + 1) * 3072])
                   for y in range(1024))

    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

    png = (b'\x89PNG\r\n\x1a\n'
           + chunk(b'IHDR', struct.pack('>IIBBBBB', 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b'IDAT', zlib.compress(raw, 9))
           + chunk(b'IEND', b''))
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    with open(path, 'wb') as f:
        f.write(png)


if __name__ == '__main__':
    room()
    mug_and_spill()
    cat()
    out = os.path.join(os.environ.get('MAKEFUN_OUTPUT_DIR', '/output'),
                       'entry.png')
    save(out)
    print('wrote', out)
