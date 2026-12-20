"""Wordless picture: a reindeer napping on Christmas Eve, harness half on.

Pure Python standard library. Draws at twice the final size with simple
scanline shapes, box-downsamples for smooth edges, and writes a PNG with
zlib and struct. No text anywhere in the picture.
"""

import math
import os
import struct
import zlib

W = 1024
SS = 2
CW = W * SS
CH = W * SS

# Palette: deep night blues, warm reds and golds, snow light.
INK = (38, 32, 58)
SKY_TOP = (16, 24, 64)
SKY_LOW = (52, 70, 130)
MOON = (250, 238, 190)
STAR = (255, 246, 205)
ROOF_FAR = (36, 42, 82)
WINDOW = (255, 190, 92)
SNOW = (238, 244, 255)
SNOW_SHADE = (196, 214, 240)
SNOW_DEEP = (160, 186, 228)
BRICK = (128, 62, 58)
BRICK_DARK = (96, 44, 46)
SMOKE = (214, 220, 238)
FUR = (168, 104, 62)
FUR_DARK = (128, 74, 42)
FUR_LIGHT = (214, 154, 96)
CREAM = (248, 226, 188)
MUZZLE = (232, 184, 138)
ANTLER = (110, 72, 44)
HOOF = (62, 44, 44)
NOSE = (224, 48, 56)
NOSE_GLOW = (255, 110, 105)
TONGUE = (240, 120, 140)
RED = (200, 40, 48)
RED_DARK = (150, 28, 40)
RED_LIGHT = (228, 76, 76)
GOLD = (244, 184, 64)
GOLD_DARK = (196, 132, 36)
GREEN = (44, 122, 82)
GREEN_DARK = (30, 92, 62)
TEAL = (36, 140, 148)
PURPLE = (118, 84, 168)
SKIN = (250, 196, 158)
WHITE = (252, 250, 246)
BLACK = (34, 30, 40)
BUBBLE = (206, 230, 250)


class Canvas:
    def __init__(self):
        self.px = bytearray(CW * CH * 3)

    def _set(self, x, y, color):
        if 0 <= x < CW and 0 <= y < CH:
            i = (y * CW + x) * 3
            self.px[i:i + 3] = bytes(color)

    def _span(self, y, x0, x1, color):
        if y < 0 or y >= CH:
            return
        x0 = max(0, x0)
        x1 = min(CW - 1, x1)
        if x1 < x0:
            return
        row = bytes(color) * (x1 - x0 + 1)
        i = (y * CW + x0) * 3
        self.px[i:i + len(row)] = row

    def rect(self, x, y, w, h, color):
        for yy in range(int(y * SS), int((y + h) * SS)):
            self._span(yy, int(x * SS), int((x + w) * SS) - 1, color)

    def ellipse(self, cx, cy, rx, ry, color, rot=0.0):
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        reach = max(rx, ry)
        cosr, sinr = math.cos(rot), math.sin(rot)
        for yy in range(int(cy - reach), int(cy + reach) + 1):
            dy = yy - cy
            # Solve the rotated ellipse for this scanline.
            a = (cosr / rx) ** 2 + (sinr / ry) ** 2
            b = 2 * dy * cosr * sinr * (1 / rx ** 2 - 1 / ry ** 2)
            c = dy * dy * ((sinr / rx) ** 2 + (cosr / ry) ** 2) - 1
            disc = b * b - 4 * a * c
            if disc < 0:
                continue
            root = math.sqrt(disc)
            x0 = cx + (-b - root) / (2 * a)
            x1 = cx + (-b + root) / (2 * a)
            self._span(yy, int(math.ceil(x0)), int(math.floor(x1)), color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def ring(self, cx, cy, r, width, color):
        steps = max(24, int(r * 2))
        for i in range(steps + 1):
            t = 2 * math.pi * i / steps
            self.circle(cx + r * math.cos(t), cy + r * math.sin(t),
                        width / 2, color)

    def polygon(self, points, color):
        pts = [(x * SS, y * SS) for x, y in points]
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    nodes.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self._span(yy, int(math.ceil(nodes[i])),
                           int(math.floor(nodes[i + 1])), color)

    def capsule(self, x0, y0, x1, y1, width, color):
        # Thick line with round caps: stamp circles along the segment.
        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(2, int(dist * SS / 2))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                        width / 2, color)

    def polyline(self, points, width, color):
        for i in range(len(points) - 1):
            self.capsule(points[i][0], points[i][1],
                         points[i + 1][0], points[i + 1][1], width, color)

    def curve(self, p0, p1, p2, width, color):
        # Quadratic Bezier as a thick stroke.
        steps = 90
        prev = p0
        for i in range(1, steps + 1):
            t = i / steps
            x = ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0]
                 + t * t * p2[0])
            y = ((1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1]
                 + t * t * p2[1])
            self.capsule(prev[0], prev[1], x, y, width, color)
            prev = (x, y)

    def arc(self, cx, cy, r, start, end, width, color):
        steps = max(12, int(abs(end - start) * r / 3))
        prev = None
        for i in range(steps + 1):
            t = start + (end - start) * i / steps
            p = (cx + r * math.cos(t), cy + r * math.sin(t))
            if prev:
                self.capsule(prev[0], prev[1], p[0], p[1], width, color)
            prev = p

    def sparkle(self, cx, cy, r, color):
        self.polygon([(cx, cy - r), (cx + r * 0.22, cy - r * 0.22),
                      (cx + r, cy), (cx + r * 0.22, cy + r * 0.22),
                      (cx, cy + r), (cx - r * 0.22, cy + r * 0.22),
                      (cx - r, cy), (cx - r * 0.22, cy - r * 0.22)], color)


def blend(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def draw_sky(c):
    for y in range(0, 800, 4):
        c.rect(0, y, W, 4, blend(SKY_TOP, SKY_LOW, y / 800))
    c.rect(0, 800, W, W - 800, SKY_LOW)
    # Stars, placed by a fixed pattern so the picture never changes.
    seed = 20261224
    for _ in range(150):
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        x = seed % 1024
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        y = seed % 560
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        r = 1.4 + (seed % 3)
        c.circle(x, y, r, STAR)
    for x, y, r in [(330, 120, 13), (560, 80, 10), (905, 210, 12),
                    (90, 330, 10), (700, 150, 9)]:
        c.sparkle(x, y, r, STAR)
    # Crescent moon, top left.
    c.circle(148, 138, 66, MOON)
    c.circle(184, 118, 58, blend(SKY_TOP, SKY_LOW, 0.16))
    c.sparkle(96, 96, 12, MOON)


def draw_background(c):
    # Distant rooftops with warm windows.
    c.polygon([(0, 700), (150, 620), (300, 700), (300, 820), (0, 820)],
              ROOF_FAR)
    c.polygon([(620, 690), (790, 600), (960, 690), (1024, 650),
               (1024, 820), (620, 820)], ROOF_FAR)
    for x, y in [(80, 720), (190, 740), (700, 720), (860, 730), (950, 700)]:
        c.rect(x, y, 34, 44, WINDOW)
        c.rect(x + 15, y, 4, 44, ROOF_FAR)
        c.rect(x, y + 20, 34, 4, ROOF_FAR)
    # Pine silhouettes at the edges.
    for base_x, top_y, wdt in [(36, 470, 96), (985, 440, 110)]:
        for i in range(4):
            y = top_y + i * 62
            half = wdt * (0.32 + i * 0.2)
            c.polygon([(base_x, y), (base_x - half, y + 92),
                       (base_x + half, y + 92)], (24, 62, 62))
        c.rect(base_x - 8, top_y + 300, 16, 60, (70, 46, 34))
    # Chimney with curling smoke, left of the reindeer.
    c.rect(66, 540, 92, 230, BRICK)
    for row in range(6):
        c.rect(66, 566 + row * 34, 92, 5, BRICK_DARK)
    c.rect(54, 516, 116, 30, BRICK_DARK)
    c.ellipse(112, 514, 66, 18, SNOW)
    for cx, cy, r in [(124, 484, 17), (152, 452, 23), (138, 414, 30)]:
        c.circle(cx, cy, r, blend(SMOKE, SKY_LOW, 0.25))


def draw_roof(c):
    # The snowy rooftop everyone is standing (and sleeping) on.
    c.polygon([(0, 786), (1024, 724), (1024, 1024), (0, 1024)], SNOW)
    c.polygon([(0, 786), (1024, 724), (1024, 756), (0, 822)], SNOW_SHADE)
    c.ellipse(430, 838, 330, 52, SNOW_SHADE)          # reindeer hollow
    c.ellipse(430, 830, 300, 44, blend(SNOW, SNOW_SHADE, 0.45))
    c.ellipse(850, 800, 190, 34, SNOW_SHADE)          # sleigh shadow
    # Sleigh tracks trailing away to the right edge.
    c.curve((760, 838), (900, 862), (1024, 852), 7, SNOW_DEEP)
    c.curve((780, 872), (910, 896), (1024, 888), 7, SNOW_DEEP)
    # Snow sparkles and soft drifts.
    for x, y in [(120, 930), (330, 960), (620, 930), (900, 950),
                 (520, 880), (210, 880)]:
        c.sparkle(x, y, 9, WHITE)
    c.ellipse(90, 1010, 220, 46, SNOW_SHADE)
    c.ellipse(950, 1016, 240, 50, SNOW_SHADE)


def draw_sleigh(c):
    # Gift sack bulging behind the seat, tied at the neck.
    c.ellipse(918, 556, 96, 108, (110, 70, 40))
    c.ellipse(906, 544, 82, 96, (146, 96, 58))
    c.ellipse(884, 576, 40, 56, (168, 116, 74))
    c.rect(930, 580, 44, 44, GREEN)
    c.rect(948, 580, 9, 44, GOLD)
    c.polygon([(884, 468), (946, 468), (928, 412), (902, 412)], (110, 70, 40))
    c.rect(880, 458, 70, 20, GOLD_DARK)
    c.circle(915, 468, 13, GOLD)
    # Presents poking out of the sack mouth.
    c.rect(832, 462, 58, 58, PURPLE)
    c.rect(855, 462, 12, 58, GOLD)
    c.rect(832, 485, 58, 12, GOLD)
    c.rect(936, 448, 52, 52, TEAL)
    c.rect(956, 448, 12, 52, RED_LIGHT)
    c.circle(962, 442, 12, RED)
    # Sleigh body, tilted nose-down as if it stopped in a hurry.
    c.polygon([(742, 624), (1012, 578), (998, 690), (768, 722),
               (732, 672)], RED_DARK)
    c.polygon([(752, 618), (1002, 574), (990, 672), (776, 702),
               (744, 660)], RED)
    c.polyline([(752, 618), (1002, 574)], 16, GOLD)
    c.polyline([(776, 702), (990, 672)], 10, GOLD_DARK)
    c.circle(880, 640, 26, GOLD)
    c.sparkle(880, 640, 17, RED_DARK)
    # Curled front and the runner.
    c.arc(750, 650, 32, math.pi * 0.5, math.pi * 2.1, 15, GOLD)
    c.polyline([(730, 748), (990, 712)], 13, GOLD_DARK)
    c.arc(730, 722, 27, math.pi * 0.4, math.pi * 1.45, 13, GOLD_DARK)
    c.capsule(816, 706, 822, 738, 12, GOLD_DARK)
    c.capsule(946, 688, 952, 718, 12, GOLD_DARK)
    # A lantern hanging at the back, still lit for the trip.
    c.capsule(988, 580, 988, 612, 6, INK)
    c.rect(966, 612, 44, 54, GOLD_DARK)
    c.rect(974, 620, 28, 38, WINDOW)
    c.circle(988, 639, 11, (255, 226, 150))


def draw_santa(c):
    # Standing clear of the sleigh, arms crossed, one boot tapping.
    x = 664
    c.ellipse(x, 792, 96, 20, SNOW_SHADE)
    # Legs and boots; the right boot is lifted mid-tap.
    c.capsule(x - 30, 664, x - 34, 758, 44, RED_DARK)
    c.capsule(x + 32, 664, x + 60, 732, 44, RED_DARK)
    c.polygon([(x - 64, 750), (x - 8, 750), (x - 4, 786), (x - 70, 786)],
              BLACK)
    c.polygon([(x + 38, 716), (x + 94, 730), (x + 98, 762), (x + 44, 754)],
              BLACK)
    # Tapping motion arcs under the raised boot.
    c.arc(x + 72, 790, 30, math.pi * 1.05, math.pi * 1.75, 7, SNOW_DEEP)
    c.arc(x + 72, 790, 48, math.pi * 1.1, math.pi * 1.7, 7, SNOW_DEEP)
    # Coat, wide enough to read at a glance.
    c.polygon([(x - 70, 478), (x + 70, 478), (x + 82, 692), (x - 82, 692)],
              RED)
    c.ellipse(x, 616, 80, 90, RED)
    c.rect(x - 82, 662, 164, 28, WHITE)
    c.rect(x - 11, 478, 22, 188, WHITE)
    c.rect(x - 78, 586, 156, 36, BLACK)
    c.rect(x - 26, 590, 52, 28, GOLD)
    c.rect(x - 14, 596, 28, 16, BLACK)
    # Crossed arms over the belly.
    c.capsule(x - 74, 518, x + 58, 580, 46, RED_DARK)
    c.capsule(x + 74, 518, x - 58, 580, 46, RED_LIGHT)
    c.circle(x + 62, 582, 20, WHITE)
    c.circle(x - 62, 582, 20, WHITE)
    c.circle(x + 70, 588, 15, SKIN)
    c.circle(x - 70, 588, 15, SKIN)
    # Head, beard and a floppy hat that sits on the head.
    c.circle(x, 430, 56, SKIN)
    c.ellipse(x, 492, 62, 70, WHITE)
    c.ellipse(x - 42, 466, 32, 50, WHITE)
    c.ellipse(x + 42, 466, 32, 50, WHITE)
    c.ellipse(x, 456, 36, 22, WHITE)
    c.circle(x, 446, 14, (240, 150, 130))
    c.circle(x - 38, 452, 13, (246, 170, 150))
    c.circle(x + 38, 452, 13, (246, 170, 150))
    # One raised, unimpressed eyebrow and a flat stare.
    c.capsule(x - 34, 406, x - 10, 397, 8, INK)
    c.capsule(x + 10, 413, x + 34, 413, 8, INK)
    c.circle(x - 20, 424, 6.5, INK)
    c.circle(x + 20, 424, 6.5, INK)
    c.capsule(x - 44, 396, x + 34, 322, 76, RED)
    c.capsule(x + 34, 322, x + 96, 398, 48, RED)
    c.ellipse(x, 402, 66, 21, WHITE)
    c.circle(x + 100, 414, 24, WHITE)


def draw_reindeer(c):
    # Far-side legs first, splayed in deep sleep.
    c.capsule(330, 742, 196, 806, 44, FUR_DARK)
    c.ellipse(178, 812, 34, 20, HOOF, rot=0.3)
    c.capsule(560, 740, 668, 800, 46, FUR_DARK)
    c.ellipse(686, 806, 36, 21, HOOF, rot=-0.3)

    # Little tail, limp against the snow behind the body.
    c.ellipse(656, 700, 42, 26, FUR_DARK, rot=-0.4)
    c.ellipse(650, 694, 30, 18, CREAM, rot=-0.4)
    # Body: one big sprawled oval, belly up toward the viewer.
    c.ellipse(432, 684, 238, 122, FUR_DARK)
    c.ellipse(432, 672, 232, 118, FUR)
    c.ellipse(452, 706, 168, 82, CREAM)
    c.ellipse(452, 694, 150, 70, blend(CREAM, WHITE, 0.35))
    # Gift box used as a pillow, squashed under the head.
    c.rect(84, 714, 216, 108, TEAL)
    c.rect(84, 714, 216, 28, blend(TEAL, WHITE, 0.25))
    c.rect(176, 714, 32, 108, RED)
    c.rect(84, 756, 216, 24, RED)
    c.ellipse(192, 720, 118, 22, SNOW)

    # Near hind leg kicked up in the air, hoof flopped over.
    c.capsule(540, 664, 596, 566, 52, FUR)
    c.capsule(596, 566, 556, 486, 42, FUR_LIGHT)
    c.ellipse(550, 468, 30, 36, HOOF, rot=0.4)
    c.capsule(540, 446, 560, 488, 7, INK)
    # Near front leg stretched out along the snow.
    c.capsule(320, 726, 176, 776, 48, FUR)
    c.ellipse(158, 782, 36, 21, HOOF, rot=0.25)

    # Head resting sideways on the gift pillow.
    c.ellipse(238, 618, 112, 92, FUR_DARK, rot=-0.25)
    c.ellipse(234, 610, 108, 88, FUR, rot=-0.25)
    c.ellipse(168, 650, 72, 54, MUZZLE, rot=-0.2)
    c.ellipse(150, 664, 48, 34, CREAM, rot=-0.2)
    # Glowing red nose, dimmed by sleep.
    c.circle(104, 632, 34, blend(NOSE, SKY_LOW, 0.25))
    c.circle(104, 632, 27, NOSE)
    c.circle(94, 620, 10, NOSE_GLOW)
    # Tongue lolling out, with a drool drop about to fall.
    c.ellipse(150, 706, 20, 34, TONGUE, rot=0.25)
    c.ellipse(146, 716, 12, 22, blend(TONGUE, WHITE, 0.3), rot=0.25)
    c.polygon([(176, 724), (188, 750), (164, 750)], BUBBLE)
    c.circle(176, 752, 12, BUBBLE)
    # Closed eye: one contented curve, plus a rosy cheek.
    c.arc(238, 606, 30, math.pi * 0.15, math.pi * 0.85, 9, INK)
    c.circle(272, 652, 20, (232, 140, 120))
    # Flopped ear.
    c.ellipse(322, 566, 52, 24, FUR_DARK, rot=0.7)
    c.ellipse(322, 566, 36, 14, MUZZLE, rot=0.7)

    # Antlers, with the harness bells and a string of lights tangled in.
    for points in [
            [(262, 540), (238, 452), (196, 376)],
            [(238, 452), (168, 420)],
            [(220, 410), (196, 336)],
            [(196, 376), (140, 360)],
            [(306, 528), (330, 438), (392, 372)],
            [(330, 438), (404, 420)],
            [(356, 402), (392, 330)],
            [(392, 372), (452, 366)]]:
        c.polyline(points, 17, ANTLER)
    for x, y in [(196, 376), (140, 360), (392, 372), (452, 366),
                 (168, 420), (404, 420)]:
        c.circle(x, y, 11, ANTLER)
    # Tangled light string sagging between the antlers.
    c.curve((150, 372), (300, 500), (446, 378), 6, GREEN_DARK)
    c.curve((196, 386), (300, 452), (392, 384), 6, GREEN_DARK)
    bulbs = [(196, 424, RED_LIGHT), (248, 452, GOLD), (300, 462, TEAL),
             (352, 448, PURPLE), (402, 416, RED_LIGHT), (238, 428, GOLD),
             (330, 434, RED_LIGHT)]
    for x, y, color in bulbs:
        c.circle(x, y, 17, blend(color, WHITE, 0.45))
        c.circle(x, y, 12, color)
        c.circle(x - 4, y - 4, 4, WHITE)


def draw_harness(c):
    # The harness, half on: collar slipped down over one shoulder,
    # bells along it, one strap looped around the raised hoof,
    # and the reins sagging slack to Santa's crossed arms.
    c.curve((300, 566), (392, 640), (386, 776), 34, RED_DARK)
    c.curve((300, 566), (392, 640), (386, 776), 24, RED)
    for x, y in [(322, 604), (352, 652), (368, 706), (380, 754)]:
        c.circle(x, y, 17, GOLD_DARK)
        c.circle(x, y, 14, GOLD)
        c.circle(x - 5, y - 5, 5, (255, 232, 170))
        c.capsule(x - 8, y + 8, x + 8, y + 8, 4, GOLD_DARK)
    # A second strap dangling loose, buckle swinging free.
    c.curve((386, 776), (470, 836), (560, 812), 16, RED_DARK)
    c.ring(574, 806, 20, 9, GOLD)
    # Strap still looped around the raised hind hoof.
    c.ring(560, 500, 34, 15, RED)
    c.circle(594, 520, 15, GOLD)
    c.circle(589, 515, 5, (255, 232, 170))
    # Slack reins from collar to Santa, dipping almost to the snow.
    c.curve((330, 592), (490, 752), (628, 588), 9, (96, 60, 40))
    c.curve((560, 500), (668, 636), (756, 630), 9, (96, 60, 40))


def draw_sleep_signs(c):
    # Snore bubbles drifting up from the nose, growing as they rise.
    for cx, cy, r in [(70, 560, 14), (46, 502, 20), (66, 436, 28),
                      (42, 360, 37)]:
        c.circle(cx, cy, r, blend(BUBBLE, SKY_LOW, 0.3))
        c.circle(cx, cy, r - 5, BUBBLE)
        c.circle(cx - r * 0.35, cy - r * 0.35, max(4, r * 0.28), WHITE)
    # One ear twitch mark and a soft breath puff at the muzzle.
    c.arc(372, 540, 26, -0.6, 0.7, 7, SNOW_DEEP)
    c.ellipse(84, 688, 30, 17, blend(SMOKE, SNOW, 0.4))


def draw_alarm(c):
    # A ringing alarm clock in the snow, completely ignored.
    cx, cy = 112, 918
    c.capsule(cx - 34, cy + 44, cx - 48, cy + 76, 12, GOLD_DARK)
    c.capsule(cx + 34, cy + 44, cx + 48, cy + 76, 12, GOLD_DARK)
    c.ellipse(cx - 44, cy - 58, 30, 20, GOLD, rot=-0.6)
    c.ellipse(cx + 44, cy - 58, 30, 20, GOLD, rot=0.6)
    c.circle(cx, cy, 62, RED_DARK)
    c.circle(cx, cy, 54, RED)
    c.circle(cx, cy, 44, CREAM)
    for i in range(12):
        t = i * math.pi / 6
        c.circle(cx + 36 * math.cos(t), cy + 36 * math.sin(t), 3.5, INK)
    c.capsule(cx, cy, cx - 6, cy - 30, 8, INK)
    c.capsule(cx, cy, cx + 28, cy + 10, 8, INK)
    c.circle(cx, cy, 7, RED)
    # Ringing arcs.
    c.arc(cx, cy, 84, math.pi * 1.15, math.pi * 1.55, 8, GOLD)
    c.arc(cx, cy, 84, math.pi * 1.45, math.pi * 1.85, 8, GOLD)
    c.arc(cx, cy, 104, math.pi * 1.2, math.pi * 1.8, 8,
          blend(GOLD, SNOW, 0.4))


def draw_snowfall(c):
    seed = 987654321
    for _ in range(150):
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        x = seed % 1024
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        y = seed % 1024
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        r = 2 + (seed % 4)
        c.circle(x, y, r, blend(WHITE, SKY_LOW, 0.18))


def render():
    c = Canvas()
    draw_sky(c)
    draw_background(c)
    draw_roof(c)
    draw_sleigh(c)
    draw_santa(c)
    draw_reindeer(c)
    draw_harness(c)
    draw_sleep_signs(c)
    draw_alarm(c)
    draw_snowfall(c)
    # Box-downsample from 2048 to 1024 for smooth edges.
    out = bytearray(W * W * 3)
    for y in range(W):
        for x in range(W):
            i = (y * W + x) * 3
            j = ((2 * y) * CW + 2 * x) * 3
            for ch in range(3):
                total = (c.px[j + ch] + c.px[j + 3 + ch]
                         + c.px[j + CW * 3 + ch]
                         + c.px[j + CW * 3 + 3 + ch])
                out[i + ch] = total // 4
    return out


def write_png(path, pixels):
    raw = bytearray()
    stride = W * 3
    for y in range(W):
        raw.append(0)
        raw += pixels[y * stride:(y + 1) * stride]

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    out_dir = "/output" if os.path.isdir("/output") else "."
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, render())
    # Read the file back and verify the PNG header and size cap.
    with open(path, "rb") as fh:
        head = fh.read(24)
    assert head[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    width, height = struct.unpack(">II", head[16:24])
    assert (width, height) == (W, W), "unexpected dimensions"
    assert size <= 1048576, "image over the 1 MiB cap"
    print(f"wrote {path}: {width}x{height}, {size} bytes")


if __name__ == "__main__":
    main()
