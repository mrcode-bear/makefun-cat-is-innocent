"""One Image: The Cat Is Innocent.

A perfectly composed cat sits like a statue, eyes serenely closed,
wearing a stolen string of sausages as an elegant scarf. The empty
plate beside it tells the whole story. Pure-Python rasterizer + PNG
writer, drawn at 2x and downsampled for smooth edges.
"""
import math
import os
import struct
import zlib

S = 2
W = H = 1024 * S
px = bytearray(W * H * 3)


def rect(x0, y0, x1, y1, c):
    x0, y0, x1, y1 = x0 * S, y0 * S, x1 * S, y1 * S
    row = bytes(c) * max(x1 - x0, 0)
    for y in range(max(y0, 0), min(y1, H)):
        i = (y * W + max(x0, 0)) * 3
        px[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        t = (y - cy) / ry
        dx = int(rx * math.sqrt(max(0.0, 1 - t * t)))
        rect(cx - dx, y, cx + dx + 1, y + 1, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        for i in range(len(points)):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % len(points)]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(int(x0 + (y - y0) * (x1 - x0) / (y1 - y0)))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(xs[i], y, xs[i + 1] + 1, y + 1, c)


def line(x0, y0, x1, y1, r, c):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        circle(x0 + (x1 - x0) * i // steps, y0 + (y1 - y0) * i // steps, r, c)


def arc(cx, cy, rx, ry, a0, a1, r, c):
    steps = 60
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (int(cx + rx * math.cos(a)), int(cy + ry * math.sin(a)))
        if prev:
            line(prev[0], prev[1], p[0], p[1], r, c)
        prev = p


def capsule(x0, y0, x1, y1, r, c, hi):
    line(x0, y0, x1, y1, r, c)
    line(x0 - r // 3, y0 - r // 3, x1 - r // 3, y1 - r // 3, max(r // 4, 2), hi)


INK = (43, 36, 48)
CREAM = (252, 240, 214)
WALL = (250, 226, 178)
FLOOR = (84, 143, 138)
FLOOR2 = (70, 126, 122)
ORANGE = (244, 141, 52)
ORANGE_D = (214, 105, 32)
BELLY = (255, 214, 160)
PINK = (244, 150, 160)
SAUSAGE = (168, 62, 48)
SAUSAGE_D = (128, 42, 36)
SAUSAGE_HI = (214, 110, 88)
WHITE = (255, 252, 244)

# --- room: warm wall, checkered kitchen floor ---
rect(0, 0, 1024, 1024, WALL)
for i in range(9):
    rect(i * 128, 0, i * 128 + 4, 760, (242, 210, 150))
rect(0, 752, 1024, 1024, FLOOR)
for row in range(3):
    y0 = 752 + row * 92
    for col in range(8):
        if (row + col) % 2 == 0:
            rect(col * 128, y0, col * 128 + 128, y0 + 92, FLOOR2)
rect(0, 744, 1024, 758, (196, 120, 74))

# soft rug under the cat
ellipse(470, 905, 360, 74, (196, 84, 78))
ellipse(470, 905, 322, 58, (214, 104, 92))
ellipse(470, 905, 250, 40, (226, 128, 108))

# shadow
ellipse(452, 888, 265, 42, (58, 104, 100))

# --- tail curled around the base, tip up like a question mark ---
arc(452, 830, 262, 66, math.radians(8), math.radians(168), 30, ORANGE_D)
arc(452, 830, 262, 66, math.radians(8), math.radians(168), 22, ORANGE)
for a in (0.45, 0.85, 1.25):
    x = int(452 + 262 * math.cos(a))
    y = int(830 + 66 * math.sin(a))
    line(x - 8, y - 18, x + 8, y + 18, 7, ORANGE_D)

# --- body: a plump, dignified statue ---
ellipse(452, 668, 212, 238, INK)
ellipse(452, 660, 202, 230, ORANGE)
ellipse(452, 716, 118, 158, BELLY)
# haunches
ellipse(286, 812, 86, 66, INK)
ellipse(286, 806, 78, 60, ORANGE)
ellipse(618, 812, 86, 66, INK)
ellipse(618, 806, 78, 60, ORANGE)
# front legs, paws placed together with great propriety
for x in (408, 496):
    rect(x - 30, 700, x + 30, 876, INK)
    rect(x - 22, 700, x + 22, 876, ORANGE)
    ellipse(x, 884, 40, 24, INK)
    ellipse(x, 880, 34, 19, BELLY)
    line(x - 12, 868, x - 12, 890, 3, ORANGE_D)
    line(x + 12, 868, x + 12, 890, 3, ORANGE_D)
# body stripes
for y, dx in ((560, 150), (616, 172), (676, 182)):
    arc(452, y - 60, dx, 74, math.radians(38), math.radians(72), 8, ORANGE_D)
    arc(452, y - 60, dx, 74, math.radians(108), math.radians(142), 8, ORANGE_D)

# --- head ---
# ears
poly([(318, 330), (352, 168), (452, 268)], INK)
poly([(330, 316), (358, 196), (432, 268)], ORANGE)
poly([(348, 300), (364, 228), (408, 272)], PINK)
poly([(586, 330), (552, 168), (452, 268)], INK)
poly([(574, 316), (546, 196), (472, 268)], ORANGE)
poly([(556, 300), (540, 228), (496, 272)], PINK)
circle(452, 372, 168, INK)
circle(452, 366, 160, ORANGE)
ellipse(452, 436, 96, 66, BELLY)
# forehead stripes
for x in (404, 452, 500):
    line(x, 226, x, 272, 9, ORANGE_D)
line(308, 352, 352, 364, 8, ORANGE_D)
line(596, 352, 552, 364, 8, ORANGE_D)
# serenely closed eyes: the picture of innocence
arc(386, 372, 34, 20, math.radians(15), math.radians(165), 7, INK)
arc(518, 372, 34, 20, math.radians(15), math.radians(165), 7, INK)
# raised, blameless brows
arc(386, 338, 36, 16, math.radians(200), math.radians(340), 5, ORANGE_D)
arc(518, 338, 36, 16, math.radians(200), math.radians(340), 5, ORANGE_D)
# nose and a tiny, satisfied mouth
poly([(434, 424), (470, 424), (452, 444)], (214, 84, 96))
arc(434, 446, 18, 13, math.radians(10), math.radians(160), 5, INK)
arc(470, 446, 18, 13, math.radians(20), math.radians(170), 5, INK)
# one incriminating crumb of sausage skin on the chin
circle(492, 472, 9, SAUSAGE)
circle(489, 469, 3, SAUSAGE_HI)
# whiskers, perfectly still
for dy, tilt in ((-16, -26), (0, 0), (16, 26)):
    line(356, 428 + dy, 238, 428 + dy + tilt, 4, WHITE)
    line(548, 428 + dy, 666, 428 + dy + tilt, 4, WHITE)
# blush of virtue
ellipse(340, 430, 30, 15, (250, 178, 150))
ellipse(564, 430, 30, 15, (250, 178, 150))

# --- the evidence: a string of sausages worn as a scarf ---
# drape down the left side
left = [(330, 520), (292, 596), (272, 678), (278, 762), (306, 838)]
for (x0, y0), (x1, y1) in zip(left, left[1:]):
    capsule(x0, y0, x1, y1, 27, SAUSAGE_D, SAUSAGE_HI)
    capsule(x0, y0, x1, y1, 22, SAUSAGE, SAUSAGE_HI)
    line(x1 - 24, y1, x1 + 24, y1, 6, SAUSAGE_D)
# drape down the right side, one link already bitten
right = [(574, 520), (616, 600), (638, 684), (634, 770), (606, 846)]
for (x0, y0), (x1, y1) in zip(right, right[1:]):
    capsule(x0, y0, x1, y1, 27, SAUSAGE_D, SAUSAGE_HI)
    capsule(x0, y0, x1, y1, 22, SAUSAGE, SAUSAGE_HI)
    line(x1 - 24, y1, x1 + 24, y1, 6, SAUSAGE_D)
circle(606, 852, 17, BELLY)  # the bite
circle(620, 838, 13, BELLY)
# the loop around the neck, tied like a bow of pure confidence
arc(452, 512, 142, 58, math.radians(0), math.radians(180), 30, SAUSAGE_D)
arc(452, 512, 142, 58, math.radians(0), math.radians(180), 24, SAUSAGE)
for a in (0.35, 0.8, 1.25, 1.7, 2.15, 2.6):
    x = int(452 + 142 * math.cos(a))
    y = int(512 + 58 * math.sin(a))
    line(x, y - 22, x, y + 22, 6, SAUSAGE_D)
    circle(x - 8, y - 12, 5, SAUSAGE_HI)
circle(452, 572, 26, SAUSAGE_D)
circle(452, 572, 20, SAUSAGE)
circle(444, 563, 6, SAUSAGE_HI)

# --- the empty plate: case closed ---
ellipse(812, 892, 150, 40, (58, 104, 100))
ellipse(812, 880, 148, 42, INK)
ellipse(812, 876, 140, 38, WHITE)
ellipse(812, 876, 104, 26, (232, 236, 238))
# a single grease shine where the sausages used to be
arc(812, 874, 66, 16, math.radians(200), math.radians(320), 5, (250, 214, 150))
# butcher's paper, torn, beside the plate
poly([(700, 812), (792, 788), (806, 846), (716, 862)], (246, 226, 196))
line(716, 824, 792, 806, 4, (222, 196, 158))
line(722, 842, 796, 826, 4, (222, 196, 158))

# a few floating sparkles of innocence
for cx, cy, r in ((196, 240, 16), (724, 196, 13), (806, 330, 11), (150, 470, 10)):
    poly([(cx, cy - r), (cx + r // 4, cy - r // 4), (cx + r, cy),
          (cx + r // 4, cy + r // 4), (cx, cy + r), (cx - r // 4, cy + r // 4),
          (cx - r, cy), (cx - r // 4, cy - r // 4)], (255, 206, 92))


def chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data
            + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))


# downsample 2x for smooth edges
out = bytearray(1024 * 1024 * 3)
for y in range(1024):
    for x in range(1024):
        i = ((2 * y) * W + 2 * x) * 3
        j = (y * 1024 + x) * 3
        for ch in range(3):
            out[j + ch] = (px[i + ch] + px[i + 3 + ch]
                           + px[i + W * 3 + ch] + px[i + W * 3 + 3 + ch]) // 4

raw = b"".join(b"\x00" + bytes(out[y * 3072:(y + 1) * 3072]) for y in range(1024))
png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(raw, 9))
       + chunk(b"IEND", b""))
os.makedirs("/output", exist_ok=True)
with open("/output/entry.png", "wb") as fh:
    fh.write(png)
