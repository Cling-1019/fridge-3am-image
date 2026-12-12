#!/usr/bin/env python3
"""One image: inside a fridge at 3 a.m., food living its secret night life.

Pure-stdlib rasterizer + PNG encoder (no PIL in the sandbox).
Scene: the milk stands guard, leftovers hold a meeting, the cake
pretends it was never touched, eggs peek, a carrot DJs. Clock says 3.
"""
import os, struct, zlib, math

W = H = 1024
px = bytearray(W * H * 3)

def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i+3] = bytes(c)

def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            set_px(x, y, c)

def circle(cx, cy, r, c):
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                set_px(x, y, c)

def ellipse(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                set_px(x, y, c)

def line(x0, y0, x1, y1, c, w=6):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = x0 + (x1 - x0) * s // steps
        y = y0 + (y1 - y0) * s // steps
        circle(x, y, w // 2, c)

def tri(p1, p2, p3, c):
    minx, maxx = min(p1[0], p2[0], p3[0]), max(p1[0], p2[0], p3[0])
    miny, maxy = min(p1[1], p2[1], p3[1]), max(p1[1], p2[1], p3[1])
    def sign(a, b, p):
        return (p[0] - b[0]) * (a[1] - b[1]) - (a[0] - b[0]) * (p[1] - b[1])
    for y in range(miny, maxy + 1):
        for x in range(minx, maxx + 1):
            d1, d2, d3 = sign(p1, p2, (x, y)), sign(p2, p3, (x, y)), sign(p3, p1, (x, y))
            if not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0)):
                set_px(x, y, c)

def eyes(cx, cy, gap=26, r=13, look=0):
    for s in (-1, 1):
        circle(cx + s * gap, cy, r, (255, 255, 255))
        circle(cx + s * gap + look, cy + 2, r // 2, (25, 25, 35))

# --- night kitchen background ---
rect(0, 0, W, H, (18, 22, 48))
for i in range(60):  # stars / dust
    x, y = (i * 173) % W, (i * 291) % 300
    circle(x, y, 3, (200, 210, 255))
# wall clock showing 3:00
circle(880, 130, 78, (240, 238, 225))
circle(880, 130, 66, (30, 34, 60))
for a in range(12):
    ang = a * math.pi / 6
    circle(int(880 + 52 * math.sin(ang)), int(130 - 52 * math.cos(ang)), 5, (240, 238, 225))
line(880, 130, 880, 82, (255, 210, 90), 10)    # minute hand up
line(880, 130, 922, 130, (255, 120, 120), 12)  # hour hand at 3

# --- fridge body, door swung open ---
rect(120, 90, 760, 970, (210, 220, 232))          # outer shell
rect(150, 120, 730, 940, (255, 246, 205))         # warm lit interior
tri((760, 90), (960, 210), (960, 900), (170, 185, 205))   # open door
tri((760, 970), (960, 900), (760, 90), (185, 198, 216))
rect(790, 330, 930, 345, (140, 155, 175))         # door shelves
rect(790, 560, 930, 575, (140, 155, 175))
for i, c in enumerate([(220, 80, 80), (90, 180, 90), (240, 190, 60)]):  # bottles
    rect(805 + i * 42, 250, 835 + i * 42, 330, c)
    rect(815 + i * 42, 232, 825 + i * 42, 250, (60, 60, 70))

# shelves
for y in (360, 600, 830):
    rect(150, y, 730, y + 16, (190, 200, 215))

# --- top shelf: milk stands guard with a spoon spear ---
rect(230, 170, 350, 360, (250, 250, 252))
tri((230, 170), (350, 170), (290, 105), (90, 150, 230))
rect(230, 250, 350, 300, (90, 150, 230))
eyes(290, 215, 30, 15, look=5)
line(275, 320, 305, 320, (25, 25, 35), 7)         # stern mouth
line(360, 140, 360, 360, (150, 155, 165), 10)     # spoon spear shaft
ellipse(360, 118, 20, 34, (190, 196, 208))        # spoon head
line(350, 270, 362, 250, (250, 250, 252), 16)     # arm gripping spear

# cake pretending it was never touched (slice clearly missing)
ellipse(540, 330, 130, 42, (255, 205, 220))
rect(410, 255, 670, 330, (255, 225, 235))
ellipse(540, 255, 130, 42, (255, 240, 246))
tri((540, 255), (670, 290), (600, 345), (255, 246, 205))  # missing slice wedge
for i in range(6):  # cherries, one conspicuously gone
    if i == 4:
        continue
    a = i * math.pi / 3
    circle(int(540 + 95 * math.cos(a)), int(255 + 28 * math.sin(a)), 15, (215, 40, 70))
eyes(500, 300, 26, 12, look=-6)                   # shifty eyes
circle(565, 322, 9, (215, 40, 70))                # cherry juice on its 'chin'

# --- middle shelf: leftovers hold a meeting around a pickle table ---
ellipse(440, 585, 190, 30, (120, 200, 120))       # pickle-slice table
rect(250, 430, 380, 560, (240, 170, 90))          # pizza box chair back
circle(315, 500, 62, (245, 205, 120))             # pizza
for dx, dy in [(-30, -20), (25, -30), (0, 25), (35, 15)]:
    circle(315 + dx, 500 + dy, 14, (200, 60, 60))
eyes(315, 485, 24, 12)
rect(520, 450, 650, 560, (170, 210, 240))         # leftover container
rect(510, 430, 660, 455, (120, 170, 215))
eyes(585, 500, 26, 12, look=-4)
line(565, 535, 605, 535, (25, 25, 35), 6)
circle(440, 470, 46, (250, 200, 70))              # cheese wheel presenting
tri((440, 470), (486, 445), (486, 495), (255, 246, 205))
for dx, dy in [(-18, -12), (8, 14), (-5, 22)]:
    circle(440 + dx, 470 + dy, 8, (225, 165, 45))
eyes(425, 455, 18, 10)
line(440, 515, 440, 560, (120, 90, 40), 8)        # pointer stick

# --- bottom shelf: eggs peek, carrot DJs, jam jar dances ---
rect(200, 740, 420, 830, (225, 215, 195))         # egg carton
for i in range(4):
    ellipse(240 + i * 52, 745, 24, 32, (252, 248, 238))
    if i in (1, 2):
        eyes(240 + i * 52, 740, 10, 7, look=3)
tri((560, 830), (620, 830), (590, 660), (245, 130, 40))   # carrot body
for dx in (-28, 0, 28):                           # carrot hair
    line(590, 665, 590 + dx, 605, (70, 175, 80), 12)
eyes(590, 725, 18, 11)
line(575, 765, 605, 765, (25, 25, 35), 6)
line(565, 760, 505, 715, (245, 130, 40), 14)      # arms up, DJing
line(615, 760, 675, 715, (245, 130, 40), 14)
circle(505, 705, 30, (40, 40, 55))                # headphones / records
circle(675, 705, 30, (40, 40, 55))
circle(505, 705, 11, (255, 210, 90))
circle(675, 705, 11, (255, 210, 90))
rect(665, 730, 745, 830, (205, 45, 85))           # jam jar
rect(660, 705, 750, 732, (240, 200, 80))
eyes(705, 775, 18, 11, look=-4)

# music notes from the carrot DJ + a crisper drawer of sleepy lettuce
for nx, ny in [(470, 650), (700, 640), (640, 600)]:
    circle(nx, ny, 12, (90, 70, 160))
    line(nx + 11, ny, nx + 11, ny - 42, (90, 70, 160), 7)
    line(nx + 11, ny - 42, nx + 30, ny - 32, (90, 70, 160), 7)
rect(190, 855, 690, 925, (205, 225, 205))         # crisper drawer
rect(190, 855, 690, 872, (160, 190, 165))
for i in range(5):                                # lettuce heads, eyes shut
    cx = 260 + i * 95
    circle(cx, 905, 34, (130, 205, 130))
    line(cx - 16, 902, cx - 4, 902, (40, 90, 40), 5)
    line(cx + 4, 902, cx + 16, 902, (40, 90, 40), 5)

# light spill on the floor + fridge feet
ellipse(440, 985, 330, 34, (90, 85, 60))
rect(170, 970, 220, 1000, (120, 130, 145))
rect(660, 970, 710, 1000, (120, 130, 145))

def write_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    assert len(png) <= 1048576, len(png)
    with open(path, "wb") as f:
        f.write(png)
    print(path, len(png), "bytes")

def main():
    os.makedirs("/output", exist_ok=True)
    write_png("/output/entry.png")

if __name__ == "__main__":
    main()
