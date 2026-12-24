"""Draw a golden retriever sitting innocently amid exploded sofa fluff.

Pure-stdlib 1024x1024 PNG renderer: flat shapes, no external assets.
"""

import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, rgb):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(rgb)


def rect(x0, y0, x1, y1, rgb):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            put(x, y, rgb)


def ellipse(cx, cy, rx, ry, rgb):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                put(x, y, rgb)


def tri(x0, y0, x1, y1, x2, y2, rgb):
    minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
    miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
    d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
    for y in range(miny, maxy + 1):
        for x in range(minx, maxx + 1):
            a = ((y1 - y2) * (x - x2) + (x2 - x1) * (y - y2)) / d
            b = ((y2 - y0) * (x - x2) + (x0 - x2) * (y - y2)) / d
            if a >= 0 and b >= 0 and a + b <= 1:
                put(x, y, rgb)


WALL = (238, 226, 205)
FLOOR = (176, 132, 92)
SOFA = (96, 128, 150)
SOFA_D = (74, 102, 124)
FLUFF = (250, 248, 240)
GOLD = (222, 168, 84)
GOLD_D = (196, 138, 60)
CREAM = (246, 226, 182)
DARK = (52, 40, 34)
PINK = (232, 140, 150)


def scene():
    rect(0, 0, W, 700, WALL)
    rect(0, 700, W, H, FLOOR)
    # sofa: back, seat, arms, one cushion torn open
    rect(90, 300, 934, 640, SOFA)
    rect(90, 560, 934, 700, SOFA_D)
    rect(60, 430, 180, 720, SOFA_D)
    rect(844, 430, 964, 720, SOFA_D)
    rect(200, 340, 500, 560, SOFA_D)
    rect(530, 340, 830, 560, (240, 236, 224))  # gutted cushion
    tri(560, 380, 800, 400, 680, 540, FLUFF)
    # fluff everywhere
    blobs = [(180, 760, 90, 34), (330, 830, 120, 40), (700, 800, 130, 42),
             (860, 740, 90, 32), (512, 900, 170, 44), (250, 660, 70, 26),
             (790, 660, 76, 28), (430, 720, 80, 28), (620, 700, 70, 24),
             (140, 880, 100, 36), (900, 880, 96, 34), (512, 640, 90, 26)]
    for cx, cy, rx, ry in blobs:
        ellipse(cx, cy, rx, ry, FLUFF)
        ellipse(cx - rx // 3, cy - ry // 2, rx // 2, ry // 2, FLUFF)
    # dog body sitting centre, proud and innocent
    ellipse(512, 640, 185, 190, GOLD)          # body
    ellipse(512, 680, 120, 140, CREAM)         # chest
    ellipse(372, 800, 95, 52, GOLD_D)          # haunches
    ellipse(652, 800, 95, 52, GOLD_D)
    rect(438, 700, 492, 850, GOLD)             # front legs
    rect(532, 700, 586, 850, GOLD)
    ellipse(465, 858, 52, 26, CREAM)           # paws, one on fluff
    ellipse(559, 858, 52, 26, CREAM)
    # tail thumping guiltily
    for t in range(60):
        a = t / 60 * math.pi * 0.9
        ellipse(int(680 + 130 * math.sin(a)), int(790 - 60 * math.cos(a)),
                34, 22, GOLD_D)
    # head
    ellipse(512, 400, 150, 138, GOLD)
    ellipse(378, 420, 52, 110, GOLD_D)         # ears
    ellipse(646, 420, 52, 110, GOLD_D)
    ellipse(512, 470, 88, 66, CREAM)           # muzzle
    ellipse(512, 438, 34, 24, DARK)            # nose
    rect(508, 458, 516, 492, DARK)
    ellipse(512, 512, 40, 30, PINK)            # tongue out, unbothered
    # eyes looking sideways at the fluff, halo of innocence
    ellipse(452, 382, 26, 30, (255, 255, 255))
    ellipse(572, 382, 26, 30, (255, 255, 255))
    ellipse(462, 390, 13, 16, DARK)
    ellipse(582, 390, 13, 16, DARK)
    ellipse(466, 384, 5, 6, (255, 255, 255))
    ellipse(586, 384, 5, 6, (255, 255, 255))
    # raised brows
    rect(424, 338, 480, 350, GOLD_D)
    rect(544, 338, 600, 350, GOLD_D)
    # fluff stuck on head and ear: the smoking gun
    ellipse(512, 262, 70, 34, FLUFF)
    ellipse(560, 240, 44, 24, FLUFF)
    ellipse(470, 282, 40, 22, FLUFF)
    ellipse(640, 520, 44, 24, FLUFF)
    ellipse(400, 600, 48, 26, FLUFF)


def write_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 6))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main() -> None:
    scene()
    os.makedirs("/output", exist_ok=True)
    write_png("/output/entry.png")


if __name__ == "__main__":
    main()
