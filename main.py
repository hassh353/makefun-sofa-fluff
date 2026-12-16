#!/usr/bin/env python3
"""Sofa Fluff Denial — original procedural editorial cartoon.

Stdlib only. Renders at 2x and box-downsamples for anti-aliasing,
then writes a 1024x1024 PNG to /output/entry.png (fallback ./output/entry.png).
Scene: a golden retriever sits proudly, chin up and eyes averted,
in the middle of exploded sofa-cushion fluff, saying "WASN'T ME."
"""
import math, os, struct, zlib

W = H = 1024
SS = 2                      # supersample factor
IW, IH = W * SS, H * SS

# palette
INK    = (62, 38, 24)
WALL   = (250, 224, 184)
WALL2  = (248, 216, 170)
FLOOR  = (154, 92, 52)
FLOOR2 = (138, 79, 43)
RUG    = (214, 92, 74)
RUG2   = (240, 178, 120)
SOFA   = (27, 105, 114)
SOFA_L = (42, 135, 145)
SOFA_D = (18, 78, 86)
GOLD   = (232, 164, 76)
GOLD_L = (246, 194, 110)
GOLD_D = (190, 118, 42)
CREAM  = (255, 238, 205)
EAR    = (176, 104, 38)
NOSE   = (48, 32, 28)
FLUFF  = (255, 253, 248)
FLUFF_S= (203, 216, 224)
RED    = (196, 52, 48)
TEAL_T = (20, 84, 92)


class Canvas:
    def __init__(self):
        self.buf = bytearray(IW * IH * 3)

    def _span(self, y, x0, x1, col):
        if y < 0 or y >= IH:
            return
        x0 = max(0, x0); x1 = min(IW - 1, x1)
        if x1 < x0:
            return
        i = (y * IW + x0) * 3
        n = x1 - x0 + 1
        self.buf[i:i + n * 3] = bytes(col) * n

    def rect(self, x0, y0, x1, y1, col):
        x0, y0, x1, y1 = [int(v * SS) for v in (x0, y0, x1, y1)]
        for y in range(y0, y1 + 1):
            self._span(y, x0, x1, col)

    def ellipse(self, cx, cy, rx, ry, col):
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self._span(y, int(cx - dx), int(cx + dx), col)

    def ellipse_o(self, cx, cy, rx, ry, col, ow=5):
        self.ellipse(cx, cy, rx + ow, ry + ow, INK)
        self.ellipse(cx, cy, rx, ry, col)

    def rrect(self, x0, y0, x1, y1, r, col):
        self.rect(x0 + r, y0, x1 - r, y1, col)
        self.rect(x0, y0 + r, x1, y1 - r, col)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.ellipse(cx, cy, r, r, col)

    def rrect_o(self, x0, y0, x1, y1, r, col, ow=5):
        self.rrect(x0 - ow, y0 - ow, x1 + ow, y1 + ow, r + ow, INK)
        self.rrect(x0, y0, x1, y1, r, col)

    def poly(self, pts, col):
        p = [(x * SS, y * SS) for x, y in pts]
        ys = [q[1] for q in p]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            for i in range(len(p)):
                x0, y0 = p[i]; x1, y1 = p[(i + 1) % len(p)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self._span(y, int(xs[i]), int(xs[i + 1]), col)

    def line(self, x0, y0, x1, y1, wdt, col):
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) / 3))
        for i in range(steps + 1):
            t = i / steps
            self.ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                         wdt / 2, wdt / 2, col)

    def path(self, pts, wdt, col, closed=False):
        seq = list(pts) + ([pts[0]] if closed else [])
        for a, b in zip(seq, seq[1:]):
            self.line(a[0], a[1], b[0], b[1], wdt, col)

    def arc(self, cx, cy, rx, ry, a0, a1, wdt, col):
        steps = max(8, int(abs(a1 - a0) * 40))
        prev = None
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            pt = (cx + rx * math.cos(a), cy + ry * math.sin(a))
            if prev:
                self.line(prev[0], prev[1], pt[0], pt[1], wdt, col)
            prev = pt

    def cloud(self, cx, cy, s, shadow=True):
        """One tuft of cushion stuffing: irregular cotton blobs, blue-grey
        underside, short fibre ticks. Deliberately not a tidy cloud icon."""
        blobs = [(0, 0, .92), (-.82, .3, .55), (.8, .34, .58), (-.48, -.38, .55),
                 (.3, -.52, .6), (.78, -.18, .46), (-.15, .48, .62),
                 (.52, .5, .5), (-.95, -.05, .38), (.05, -.15, .7)]
        if shadow:
            for dx, dy, r in blobs:
                self.ellipse(cx + dx * s, cy + dy * s + s * .2,
                             r * s, r * s * .8, FLUFF_S)
        for dx, dy, r in blobs:
            self.ellipse(cx + dx * s, cy + dy * s, r * s, r * s * .8, FLUFF)
        # two soft fibre strokes inside the tuft
        for dx, dy, a in ((-.35, .05, .45), (.25, -.2, -.35)):
            self.line(cx + dx * s, cy + dy * s,
                      cx + (dx + .34 * math.cos(a)) * s,
                      cy + (dy + .34 * math.sin(a)) * s,
                      max(2.5, s * .08), FLUFF_S)


# tiny stroke font for the speech bubble (unit box, y down)
FONT = {
    'W': [[(0, 0), (.22, 1), (.5, .25), (.78, 1), (1, 0)]],
    'A': [[(0, 1), (.5, 0), (1, 1)], [(.22, .62), (.78, .62)]],
    'S': [[(.85, .18), (.55, 0), (.18, .12), (.15, .4), (.5, .52),
           (.85, .62), (.82, .88), (.45, 1), (.12, .85)]],
    'N': [[(0, 1), (0, 0), (1, 1), (1, 0)]],
    "'": [[(.5, 0), (.42, .3)]],
    'T': [[(0, 0), (1, 0)], [(.5, 0), (.5, 1)]],
    'M': [[(0, 1), (0, 0), (.5, .55), (1, 0), (1, 1)]],
    'E': [[(1, 0), (0, 0), (0, 1), (1, 1)], [(0, .5), (.75, .5)]],
    '.': [[(.5, .92), (.52, 1)]],
    '!': [[(.5, 0), (.5, .68)], [(.5, .92), (.52, 1)]],
}


def draw_text(c, text, cx, cy, size, col, wdt=7):
    widths = [size * (0.34 if ch in "'!." else 0.78) for ch in text]
    x = cx - sum(widths) / 2
    for ch, cw in zip(text, widths):
        for stroke in FONT.get(ch, []):
            pts = [(x + px * size * 0.58, cy - size / 2 + py * size)
                   for px, py in stroke]
            c.path(pts, wdt, col)
        x += cw


def scene(c):
    # ---- room ----
    c.rect(0, 0, 1024, 768, WALL)
    for i, y in enumerate(range(0, 768, 96)):          # subtle wall bands
        if i % 2:
            c.rect(0, y, 1024, y + 96, WALL2)
    c.rect(0, 768, 1024, 1024, FLOOR)
    for x in range(-200, 1200, 170):                  # floor planks
        c.line(x, 1024, x + 130, 768, 5, FLOOR2)
    c.line(0, 768, 1024, 768, 8, INK)

    # crooked picture frame, top-left (collateral damage)
    frame = [(92, 96), (268, 66), (292, 224), (116, 254)]
    c.poly(frame, INK)
    c.poly([(110, 108), (254, 84), (272, 210), (128, 234)], (255, 246, 224))
    c.ellipse(192, 168, 30, 24, GOLD_D)               # paw print in frame
    for dx, dy in ((-38, -34), (-13, -46), (14, -46), (38, -32)):
        c.ellipse(192 + dx, 168 + dy, 11, 14, GOLD_D)

    # ---- rug ----
    c.ellipse_o(512, 902, 448, 118, RUG, 5)
    c.ellipse(512, 902, 372, 88, RUG2)
    c.ellipse(512, 902, 300, 64, RUG)

    # ---- sofa (wide, low arms so the cushions stay readable) ----
    c.rrect_o(96, 306, 928, 650, 64, SOFA, 6)         # back
    for x0 in (128, 384, 640):                        # back cushions
        c.rrect_o(x0, 334, x0 + 244, 586, 42, SOFA_L, 4)
        c.line(x0 + 22, 372, x0 + 222, 372, 5, SOFA)  # cushion piping
    c.rrect_o(124, 580, 900, 714, 40, SOFA_D, 5)      # seat base
    c.rrect_o(146, 566, 494, 676, 36, SOFA_L, 4)      # left seat cushion
    c.rrect_o(530, 566, 878, 676, 36, SOFA_L, 4)      # right seat cushion
    c.rrect_o(52, 496, 196, 742, 56, SOFA, 6)         # arms
    c.rrect_o(828, 496, 972, 742, 56, SOFA, 6)
    c.ellipse(124, 534, 60, 38, SOFA_L)
    c.ellipse(900, 534, 60, 38, SOFA_L)
    for x in (138, 852):                              # legs
        c.rrect_o(x, 730, x + 34, 786, 8, INK, 2)

    # torn-open right seat cushion, pushed out where the dog cannot hide it:
    # jagged dark wound with stuffing bursting up and out
    wound = [(716, 600), (756, 574), (786, 606), (830, 580), (856, 618),
             (818, 640), (836, 668), (778, 656), (748, 682), (724, 644),
             (690, 646)]
    c.poly(wound, INK)
    c.poly([(734, 606), (772, 592), (800, 614), (830, 604), (820, 634),
            (776, 630), (748, 650), (732, 630)], (24, 52, 58))
    c.cloud(800, 562, 34); c.cloud(716, 596, 24)
    # matching tear on the left cushion
    c.poly([(196, 612), (244, 590), (278, 618), (250, 648), (204, 642)], INK)
    c.cloud(252, 584, 28)

    # fluff already settled on sofa arms / back
    c.cloud(150, 462, 30); c.cloud(884, 458, 34); c.cloud(240, 338, 26)
    c.cloud(812, 330, 30)

    # ---- feathered retriever tail, curled round the left side in front ----
    c.path([(330, 812), (224, 828), (168, 884), (206, 934)], 68, INK)
    c.path([(330, 812), (224, 828), (168, 884), (206, 934)], 54, GOLD)
    c.path([(224, 828), (168, 884)], 30, GOLD_L)      # plume highlight
    c.cloud(168, 872, 24)

    # ---- dog body: sitting proudly, chest out ----
    c.ellipse_o(512, 762, 238, 196, GOLD, 6)         # haunches
    c.ellipse(512, 714, 158, 182, GOLD_L)             # chest mass
    c.ellipse(512, 762, 106, 142, CREAM)              # cream chest/belly
    # neck ruff: short golden strokes where head meets chest
    for rx0 in (452, 492, 532, 566):
        c.line(rx0, 636, rx0 - 8, 668, 7, GOLD)
    # hind paws splayed, kept clear of the foreground fluff
    c.ellipse_o(330, 902, 74, 38, GOLD_L, 5)
    c.ellipse_o(694, 902, 74, 38, GOLD_L, 5)
    for px in (306, 338, 670, 702):
        c.line(px, 886, px - 4, 916, 5, GOLD_D)
    # straight front legs (the proud sit), slightly tapered by shading
    c.rrect_o(428, 688, 494, 900, 30, GOLD, 5)
    c.rrect_o(530, 688, 596, 900, 30, GOLD, 5)
    c.line(446, 716, 446, 872, 8, GOLD_L)
    c.line(578, 716, 578, 872, 8, GOLD_L)
    c.ellipse_o(461, 906, 54, 30, CREAM, 5)           # front paws
    c.ellipse_o(563, 906, 54, 30, CREAM, 5)
    for px in (444, 474, 546, 576):
        c.line(px, 890, px, 918, 5, GOLD_D)

    # ---- head: chin up, muzzle turned right, eyes averted left ----
    # retriever ears: broad, feathered, ending at the jaw (not spaniel-long)
    c.ellipse_o(362, 452, 72, 126, EAR, 6)
    c.ellipse_o(662, 452, 72, 126, EAR, 6)
    c.ellipse(368, 466, 38, 90, GOLD_D)
    c.ellipse(656, 466, 38, 90, GOLD_D)
    c.ellipse_o(512, 412, 182, 162, GOLD_L, 6)        # skull
    c.ellipse(512, 356, 150, 104, GOLD)               # crown shading
    c.ellipse(440, 470, 84, 70, GOLD_L)               # cheek
    # forehead fur tuft
    c.path([(478, 262), (500, 232), (516, 260), (538, 234), (550, 266)],
           9, GOLD_D)
    # muzzle pushed to the right = head turned away
    c.ellipse_o(588, 482, 112, 76, CREAM, 5)
    c.ellipse_o(668, 450, 40, 30, NOSE, 3)            # nose
    c.ellipse(654, 438, 13, 8, (255, 255, 255))       # nose shine
    # smug closed-mouth smile, big enough to read at a glance
    c.arc(606, 492, 62, 42, math.pi * 0.05, math.pi * 0.68, 10, INK)
    c.line(668, 480, 668, 516, 8, INK)
    c.arc(548, 512, 18, 12, math.pi * 0.1, math.pi * 0.8, 7, INK)  # smirk hook
    # eyes: whites with pupils darted hard left/up (not looking at the mess)
    for ex, ey in ((452, 398), (566, 386)):
        c.ellipse_o(ex, ey, 34, 38, (255, 255, 255), 4)
        c.ellipse(ex - 15, ey - 13, 15, 17, INK)
        c.ellipse(ex - 20, ey - 20, 5, 6, (255, 255, 255))
    # raised innocent brows
    c.arc(452, 348, 44, 26, math.pi * 1.08, math.pi * 1.92, 10, GOLD_D)
    c.arc(566, 336, 44, 26, math.pi * 1.08, math.pi * 1.92, 10, GOLD_D)
    # blush of innocence
    c.ellipse(402, 486, 30, 16, (244, 150, 120))
    # red collar + tag
    c.arc(512, 512, 138, 96, math.pi * 0.18, math.pi * 0.82, 30, RED)
    c.ellipse_o(512, 612, 22, 22, (250, 196, 64), 4)
    c.ellipse(512, 612, 8, 8, GOLD_D)

    # ---- the evidence: fluff EVERYWHERE ----
    c.cloud(512, 252, 46)                             # on top of the head
    c.cloud(348, 352, 30)                             # stuck to left ear
    c.cloud(676, 330, 26)                             # stuck to right ear
    c.cloud(612, 566, 20)                             # on the chin
    c.cloud(470, 700, 26)                             # on the chest
    c.cloud(428, 886, 22)                             # on a front paw
    # airborne explosion, all around
    for cx, cy, s in ((150, 300, 40), (300, 210, 30), (880, 300, 44),
                      (760, 190, 28), (96, 620, 38), (932, 640, 40),
                      (210, 790, 44), (830, 812, 46), (120, 880, 36),
                      (920, 900, 38), (640, 130, 24), (390, 120, 22)):
        c.cloud(cx, cy, s)
    # motion swooshes
    for cx, cy, r in ((210, 420, 90), (826, 430, 96)):
        c.arc(cx, cy, r, r * 0.55, math.pi * 1.15, math.pi * 1.55, 6, FLUFF_S)
    # foreground piles around (not over) the paws
    for cx, cy, s in ((238, 958, 54), (392, 978, 46), (640, 978, 48),
                      (150, 972, 42), (512, 990, 42)):
        c.cloud(cx, cy, s)
    # stray single tufts
    for cx, cy in ((180, 540), (856, 540), (300, 860), (724, 856),
                   (96, 420), (940, 430), (452, 300), (590, 286)):
        c.cloud(cx, cy, 16)

    # a whole cushion dragged onto the floor at bottom-right, ripped open,
    # drawn last in the scene so nothing buries the evidence
    c.poly([(742, 818), (902, 782), (950, 896), (796, 944)], INK)
    c.poly([(756, 824), (894, 792), (936, 888), (806, 930)], SOFA_L)
    c.line(772, 836, 884, 808, 5, SOFA)               # cushion piping
    c.poly([(806, 836), (856, 818), (884, 852), (846, 882), (810, 872)], INK)
    c.poly([(824, 842), (852, 832), (868, 852), (842, 868)], (24, 52, 58))
    c.cloud(872, 812, 28); c.cloud(800, 880, 24); c.cloud(904, 868, 22)
    c.cloud(752, 900, 22)                             # stuffing trail to the paw

    # ---- speech bubble: the denial ----
    c.poly([(716, 196), (648, 300), (772, 214)], INK)
    c.poly([(722, 192), (664, 282), (762, 208)], (255, 255, 255))
    c.rrect_o(664, 52, 972, 212, 62, (255, 255, 255), 6)
    draw_text(c, "WASN'T", 818, 104, 56, TEAL_T, 8)
    draw_text(c, "ME!", 818, 168, 56, TEAL_T, 8)


def downsample(c):
    """Box-average the 2x buffer down to 1024x1024 RGB bytes."""
    src, out = c.buf, bytearray(W * H * 3)
    stride = IW * 3
    for y in range(H):
        r0 = (2 * y) * stride
        r1 = r0 + stride
        o = y * W * 3
        for x in range(W):
            i = x * 6
            j = o + x * 3
            out[j]     = (src[r0 + i]     + src[r0 + i + 3] +
                          src[r1 + i]     + src[r1 + i + 3]) >> 2
            out[j + 1] = (src[r0 + i + 1] + src[r0 + i + 4] +
                          src[r1 + i + 1] + src[r1 + i + 4]) >> 2
            out[j + 2] = (src[r0 + i + 2] + src[r0 + i + 5] +
                          src[r1 + i + 2] + src[r1 + i + 5]) >> 2
    return bytes(out)


def write_png(path, rgb):
    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3] for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(raw, 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    c = Canvas()
    scene(c)
    rgb = downsample(c)
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
    except OSError:
        out = os.path.join("output", "entry.png")
        os.makedirs("output", exist_ok=True)
    size = write_png(out, rgb)
    assert size <= 1_048_576, f"entry.png too large: {size} bytes"
    print(f"wrote {out}: {W}x{H}, {size} bytes")


if __name__ == "__main__":
    main()
