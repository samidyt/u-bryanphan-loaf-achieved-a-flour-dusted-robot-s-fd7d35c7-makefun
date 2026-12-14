#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted robot's first sourdough.

Drawn programmatically with Pillow at 2x supersampling, downscaled to
1024x1024. Writes /output/entry.png (falls back to ./entry.png locally).
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 2
W = H = 1024
random.seed(7)


def sc(v):
    return v * S


def box(b):
    return tuple(v * S for v in b)


def pts(p):
    return [(x * S, y * S) for x, y in p]


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), (250, 225, 185))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def layer(self):
        im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
        return im, ImageDraw.Draw(im)

    def paste(self, im, blur=0):
        if blur:
            im = im.filter(ImageFilter.GaussianBlur(blur * S))
        self.img.paste(Image.alpha_composite(self.img.convert("RGBA"), im).convert("RGB"), (0, 0))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def e(self, b, **kw):
        self.d.ellipse(box(b), **kw)

    def rr(self, b, r, **kw):
        self.d.rounded_rectangle(box(b), radius=r * S, **kw)

    def poly(self, p, **kw):
        self.d.polygon(pts(p), **kw)

    def line(self, p, fill, width=4, joint="curve"):
        self.d.line(pts(p), fill=fill, width=int(width * S), joint=joint)

    def arc(self, b, a0, a1, fill, width=4):
        self.d.arc(box(b), a0, a1, fill=fill, width=int(width * S))

    def pieslice(self, b, a0, a1, **kw):
        self.d.pieslice(box(b), a0, a1, **kw)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def bez(p0, p1, p2, p3, n=40):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
        out.append((x, y))
    return out


def blob(cx, cy, rx, ry, wobble=0.06, seed=1, squash_bottom=0.0):
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(3)]
    out = []
    for i in range(90):
        a = i / 90 * math.tau
        r = 1 + wobble * math.sin(3 * a + ph[0]) + wobble * 0.6 * math.sin(5 * a + ph[1])
        x = cx + math.cos(a) * rx * r
        y = cy + math.sin(a) * ry * r
        if math.sin(a) > 0:
            y -= squash_bottom * math.sin(a) ** 2
        out.append((x, y))
    return out


def gradient_bg(c):
    small = Image.new("RGB", (1, 256))
    top, mid, bot = (255, 240, 205), (252, 214, 158), (233, 166, 104)
    for y in range(256):
        t = y / 255
        col = lerp(top, mid, t * 2) if t < 0.5 else lerp(mid, bot, (t - 0.5) * 2)
        small.putpixel((0, y), col)
    c.img.paste(small.resize((W * S, H * S)), (0, 0))
    c.d = ImageDraw.Draw(c.img, "RGBA")
    # warm radial glow behind hero
    glow, g = c.layer()
    g.ellipse(box((90, 20, 934, 900)), fill=(255, 246, 210, 150))
    c.paste(glow, blur=70)


def kitchen(c):
    d = c.d
    # arched window, left, soft daylight
    c.rr((52, 96, 268, 470), 100, fill=(255, 248, 220, 235), outline=(196, 132, 78, 255), width=int(10 * S))
    c.rr((74, 118, 246, 448), 84, fill=(255, 236, 180, 255))
    c.e((96, 140, 176, 220), fill=(255, 214, 120, 255))          # sun
    c.poly([(74, 448), (74, 396), (140, 362), (200, 392), (246, 376), (246, 448)], fill=(196, 214, 150, 255))
    c.line([(160, 118), (160, 448)], (196, 132, 78, 255), 7)
    c.line([(74, 282), (246, 282)], (196, 132, 78, 255), 7)
    # light shaft
    shaft, sd = c.layer()
    sd.polygon(pts([(250, 180), (250, 450), (640, 880), (420, 880)]), fill=(255, 240, 190, 52))
    c.paste(shaft, blur=18)

    # shelf with jars, right
    c.rr((756, 492, 978, 514), 8, fill=(166, 102, 58, 255))
    for x, h, col in [(772, 72, (232, 150, 92)), (838, 92, (168, 196, 160)), (912, 62, (240, 196, 110))]:
        c.rr((x, 492 - h, x + 52, 492), 12, fill=col + (255,), outline=(140, 88, 50, 160), width=int(3 * S))
        c.rr((x - 3, 492 - h - 14, x + 55, 492 - h + 4), 7, fill=(140, 88, 50, 255))
        c.e((x + 8, 492 - h + 12, x + 24, 492 - 18), fill=(255, 255, 255, 70))
    # hanging pan + ladle silhouettes, right top (soft, uncluttered)
    pan, pd = c.layer()
    pd.line(pts([(872, 0), (872, 92)]), fill=(120, 76, 48, 200), width=int(6 * S))
    pd.ellipse(box((812, 92, 932, 212)), fill=(150, 96, 62, 215))
    pd.ellipse(box((832, 112, 912, 192)), fill=(196, 138, 92, 215))
    pd.line(pts([(790, 0), (790, 120)]), fill=(120, 76, 48, 180), width=int(5 * S))
    pd.ellipse(box((764, 120, 816, 182)), fill=(170, 116, 76, 200))
    c.paste(pan, blur=2)

    # bunting across the top corners
    cols = [(226, 110, 88), (244, 183, 96), (140, 190, 160), (240, 205, 120)]
    for side in (0, 1):
        x0 = -20 if side == 0 else 1044
        x1 = 360 if side == 0 else 664
        curve = bez((x0, 26), (x0 + (x1 - x0) * 0.35, 96), (x0 + (x1 - x0) * 0.7, 96), (x1, 18), 40)
        c.line(curve, (150, 96, 60, 220), 3)
        for i in range(5):
            t = 0.12 + i * 0.19
            idx = int(t * 40)
            x, y = curve[idx]
            c.poly([(x - 26, y), (x + 26, y - 4), (x, y + 52)], fill=cols[(i + side) % 4] + (235,))

    # tiled backsplash hint
    for y in (560, 640, 720):
        c.line([(0, y), (1024, y)], (255, 255, 255, 42), 3)
    # counter
    c.poly([(0, 884), (1024, 884), (1024, 1024), (0, 1024)], fill=(178, 112, 64, 255))
    c.poly([(0, 884), (1024, 884), (1024, 912), (0, 912)], fill=(214, 150, 92, 255))
    for y in (938, 972, 1004):
        c.line([(0, y), (1024, y + 6)], (140, 82, 44, 120), 3)
    for x in range(60, 1024, 150):
        c.line([(x, 920), (x - 26, 1024)], (140, 82, 44, 70), 3)


def shadow(c, b, alpha=90, blur=16):
    im, d = c.layer()
    d.ellipse(box(b), fill=(90, 48, 20, alpha))
    c.paste(im, blur=blur)


def flour_puff(c, cx, cy, r, alpha=200):
    im, d = c.layer()
    for dx, dy, rr in [(0, 0, r), (-r * .7, r * .25, r * .65), (r * .7, r * .25, r * .6), (0, -r * .45, r * .6)]:
        d.ellipse(box((cx + dx - rr, cy + dy - rr * .8, cx + dx + rr, cy + dy + rr * .8)),
                  fill=(255, 252, 244, alpha))
    c.paste(im, blur=7)


def flour_splats(c, spots, alpha=235):
    for cx, cy, r, seed in spots:
        c.poly(blob(cx, cy, r, r * 0.72, 0.22, seed), fill=(255, 253, 246, alpha))
    for _ in range(46):
        cx, cy, r, _s = random.choice(spots)
        x = cx + random.gauss(0, r * 1.5)
        y = cy + random.gauss(0, r)
        rr = random.uniform(2, 6)
        c.e((x - rr, y - rr, x + rr, y + rr), fill=(255, 253, 246, 200))


def loaf(c):
    """Huge lopsided sourdough leaning right, sagging over the board edge."""
    # board first (loaf sits on it, droop hangs past it)
    shadow(c, (250, 330, 800, 392), 70, 14)
    c.rr((196, 318, 828, 352), 16, fill=(186, 124, 70, 255), outline=(128, 76, 40, 255), width=int(4 * S))
    c.rr((196, 318, 828, 334), 14, fill=(222, 166, 104, 255))
    for x in (300, 470, 640):
        c.line([(x, 326), (x + 90, 326)], (150, 96, 54, 130), 3)

    # loaf body: high proud dome left, collapsing slope to a droop right
    outline = []
    outline += bez((258, 322), (226, 196), (300, 92), (446, 74), 36)       # tall proud left dome
    outline += bez((446, 74), (596, 62), (684, 116), (736, 196), 30)[1:]   # long collapsing slope
    outline += bez((736, 196), (812, 258), (822, 336), (786, 388), 26)[1:] # heavy sagging flank
    outline += bez((786, 388), (756, 424), (700, 410), (694, 362), 18)[1:] # droop hanging past board
    outline += bez((694, 362), (668, 338), (640, 344), (624, 330), 14)[1:] # pinched waist
    outline += bez((624, 330), (470, 322), (340, 326), (258, 322), 30)[1:] # base

    mask = Image.new("L", (W * S, H * S), 0)
    ImageDraw.Draw(mask).polygon(pts(outline), fill=255)
    grad = Image.new("RGB", (1, 512))
    for y in range(512):
        t = y / 511
        grad.putpixel((0, y), lerp((246, 186, 96), (168, 96, 40), t ** 1.25))
    body = grad.resize((W * S, H * S)).convert("RGBA")
    c.img.paste(body, (0, 0), mask)
    c.d = ImageDraw.Draw(c.img, "RGBA")
    c.line(outline + [outline[0]], (120, 64, 28, 255), 6)

    # baked shading: dark belly, glossy crown highlight, side blush
    sh, sd = c.layer()
    sd.ellipse(box((250, 238, 800, 380)), fill=(120, 58, 20, 110))
    sd.ellipse(box((300, 84, 620, 210)), fill=(255, 226, 150, 130))
    sd.ellipse(box((640, 170, 820, 360)), fill=(140, 70, 26, 90))
    sh.putalpha(Image.composite(sh.split()[3], Image.new("L", sh.size, 0), mask))
    c.paste(sh, blur=22)

    # scoring slashes (pale opened cuts) following the lean
    for x, y, ln, ang in [(348, 166, 124, -26), (498, 128, 138, -12), (630, 160, 108, 20)]:
        dx, dy = math.cos(math.radians(ang)) * ln / 2, math.sin(math.radians(ang)) * ln / 2
        c.line([(x - dx, y - dy + 7), (x, y - 2), (x + dx, y + dy + 7)], (110, 56, 24, 220), 22)
        c.line([(x - dx, y - dy), (x, y - 13), (x + dx, y + dy)], (255, 236, 188, 255), 15)
        c.line([(x - dx * .8, y - dy - 8), (x, y - 20), (x + dx * .8, y + dy - 8)], (255, 252, 238, 255), 6)
    # crust speckles + blistered bubbles
    for _ in range(130):
        x, y = random.uniform(270, 790), random.uniform(96, 330)
        if ((x - 512) / 285) ** 2 + ((y - 215) / 135) ** 2 < 1:
            r = random.uniform(2, 5.5)
            col = (140, 76, 32, 110) if random.random() < .6 else (255, 224, 160, 120)
            c.e((x - r, y - r, x + r, y + r), fill=col)
    # flour dusting on crown + cracks
    flour_splats(c, [(430, 112, 58, 11), (575, 112, 44, 12), (330, 150, 34, 13)], alpha=150)
    # wobble lines: it's about to slide!
    for x, y in [(838, 190), (862, 258), (176, 190)]:
        c.arc((x - 26, y - 40, x + 26, y + 40), -60, 60, (150, 92, 52, 200), 6) if x > 512 else \
            c.arc((x - 26, y - 40, x + 26, y + 40), 120, 240, (150, 92, 52, 200), 6)
    # steam curls, one heart-ish
    for x, flip in [(400, 1), (560, -1)]:
        curl = [(x + flip * 26 * math.sin(t / 9), 84 - t * 2.1) for t in range(0, 34, 3)]
        c.line(curl, (255, 255, 255, 190), 9)
    hx, hy = 492, 44
    c.poly(blob(hx, hy, 17, 15, 0.05, 3), fill=(255, 255, 255, 0))  # keep spacing honest
    heart = [(hx, hy + 20), (hx - 24, hy - 2), (hx - 14, hy - 20), (hx, hy - 8),
             (hx + 14, hy - 20), (hx + 24, hy - 2)]
    c.poly(heart, fill=(255, 252, 246, 215))


def robot(c):
    cx = 512
    # soft shadow on counter
    shadow(c, (330, 896, 700, 956), 110, 15)

    # ---- arms first (behind head/body, hands under board) ----
    for side in (-1, 1):
        sh = (cx + side * 118, 742)
        el = (cx + side * 238, 560)
        hd = (cx + side * 208, 366)
        c.line([sh, el, hd], (96, 130, 138, 255), 34)
        c.line([sh, el, hd], (168, 205, 205, 255), 22)
        c.line([(sh[0] - 5, sh[1]), (el[0] - 5, el[1]), (hd[0] - 5, hd[1])], (230, 248, 246, 200), 7)
        c.e((el[0] - 24, el[1] - 24, el[0] + 24, el[1] + 24), fill=(120, 162, 168, 255),
            outline=(80, 112, 120, 255), width=int(4 * S))
        # straining hand: palm + three fingers gripping board underside
        c.e((hd[0] - 30, hd[1] - 16, hd[0] + 30, hd[1] + 26), fill=(196, 228, 226, 255),
            outline=(96, 138, 144, 255), width=int(4 * S))
        for f in (-20, 0, 20):
            c.line([(hd[0] + f, hd[1] - 8), (hd[0] + f * 1.25, hd[1] - 34)], (196, 228, 226, 255), 13)
            c.e((hd[0] + f * 1.25 - 8, hd[1] - 42, hd[0] + f * 1.25 + 8, hd[1] - 26),
                fill=(196, 228, 226, 255))
        # strain marks at elbow
        for k in range(3):
            c.line([(el[0] + side * (34 + k * 4), el[1] - 16 + k * 16),
                    (el[0] + side * (56 + k * 4), el[1] - 22 + k * 16)], (150, 92, 52, 190), 5)

    # ---- legs / feet on counter ----
    for side in (-1, 1):
        c.line([(cx + side * 58, 856), (cx + side * 72, 912)], (120, 162, 168, 255), 30)
        c.rr((cx + side * 72 - 52, 904, cx + side * 72 + 58, 940), 17,
             fill=(226, 110, 88, 255), outline=(160, 66, 50, 255), width=int(4 * S))
        c.rr((cx + side * 72 - 52, 904, cx + side * 72 + 58, 920), 14, fill=(244, 150, 126, 255))

    # ---- body: rounded enamel torso ----
    body = blob(cx, 792, 150, 122, 0.015, 5)
    c.poly(body, fill=(168, 205, 205, 255))
    c.line(body + [body[0]], (96, 138, 144, 255), 6)
    sh, sd = c.layer()
    sd.ellipse(box((cx - 160, 800, cx + 170, 940)), fill=(70, 110, 118, 90))
    sd.ellipse(box((cx - 150, 668, cx + 40, 800)), fill=(255, 255, 255, 110))
    c.paste(sh, blur=20)
    # belly dial + heart light
    c.e((cx - 34, 806, cx + 34, 874), fill=(255, 248, 228, 255), outline=(96, 138, 144, 255), width=int(5 * S))
    heart = [(cx, 858), (cx - 20, 838), (cx - 11, 824), (cx, 834), (cx + 11, 824), (cx + 20, 838)]
    c.poly(heart, fill=(232, 96, 84, 255))

    # ---- apron (flour-dusted, gingham trim) ----
    for side in (-1, 1):  # shoulder straps
        c.line([(cx + side * 62, 688), (cx + side * 92, 730)], (232, 110, 88, 255), 20)
    apron = [(cx - 96, 722), (cx + 96, 722), (cx + 122, 856), (cx + 104, 896),
             (cx - 104, 896), (cx - 122, 856)]
    c.poly(apron, fill=(255, 250, 238, 255))
    c.line(apron + [apron[0]], (206, 150, 110, 255), 5)
    c.poly([(cx - 96, 722), (cx + 96, 722), (cx + 102, 756), (cx - 102, 756)], fill=(232, 110, 88, 255))
    for x in range(cx - 96, cx + 100, 32):  # gingham checks on strap
        c.line([(x, 724), (x + 4, 754)], (255, 255, 255, 150), 7)
    c.rr((cx - 56, 812, cx + 56, 878), 12, outline=(206, 150, 110, 255), width=int(4 * S))
    c.line([(cx - 56, 812), (cx + 56, 812)], (232, 110, 88, 255), 8)
    # apron bow at side
    for sgn in (-1, 1):  # side bow: two loops + knot + tails
        c.poly(blob(cx + 124 + sgn * 20, 788 + sgn * 6, 23, 14, 0.05, 61 + sgn), fill=(232, 110, 88, 255))
    c.e((cx + 116, 774, cx + 142, 800), fill=(200, 78, 62, 255))
    c.poly([(cx + 122, 798), (cx + 108, 842), (cx + 132, 836), (cx + 138, 802)], fill=(232, 110, 88, 255))
    flour_splats(c, [(cx - 52, 786, 40, 21), (cx + 66, 842, 34, 22), (cx + 8, 758, 26, 23)], alpha=225)

    # ---- neck + head (the charm centrepiece) ----
    c.rr((cx - 42, 668, cx + 42, 716), 14, fill=(120, 162, 168, 255))
    head = blob(cx, 528, 196, 168, 0.012, 9)
    shadow(c, (cx - 170, 640, cx + 180, 716), 60, 16)
    c.poly(head, fill=(214, 238, 234, 255))
    c.line(head + [head[0]], (96, 138, 144, 255), 7)
    sh, sd = c.layer()
    sd.ellipse(box((cx - 210, 560, cx + 210, 720)), fill=(90, 140, 148, 80))
    sd.ellipse(box((cx - 190, 350, cx + 30, 540)), fill=(255, 255, 255, 130))
    c.paste(sh, blur=24)
    # ears: round dials
    for side in (-1, 1):
        ex = cx + side * 196
        c.e((ex - 34, 500, ex + 34, 572), fill=(244, 183, 96, 255), outline=(160, 104, 52, 255), width=int(5 * S))
        c.e((ex - 16, 518, ex + 16, 554), fill=(232, 110, 88, 255))

    # face screen
    c.rr((cx - 152, 414, cx + 152, 636), 86, fill=(38, 58, 66, 255))
    c.rr((cx - 152, 414, cx + 152, 636), 86, outline=(96, 138, 144, 255), width=int(6 * S))
    sh, sd = c.layer()
    sd.ellipse(box((cx - 170, 400, cx + 60, 560)), fill=(140, 220, 225, 66))
    sd.ellipse(box((cx - 160, 560, cx + 170, 660)), fill=(0, 0, 0, 90))
    c.paste(sh, blur=18)

    # eyes: left HUGE glowing hopeful, right squinting with pride
    glow, gd = c.layer()
    gd.ellipse(box((cx - 118, 452, cx - 18, 572)), fill=(255, 196, 92, 150))
    c.paste(glow, blur=16)
    c.e((cx - 104, 464, cx - 32, 560), fill=(255, 214, 110, 255))
    c.e((cx - 92, 478, cx - 44, 546), fill=(255, 240, 190, 255))
    c.e((cx - 84, 486, cx - 56, 528), fill=(70, 44, 24, 255))       # pupil looking up at loaf
    c.e((cx - 80, 488, cx - 64, 506), fill=(255, 255, 255, 255))    # sparkle
    c.e((cx - 58, 522, cx - 46, 534), fill=(255, 255, 255, 220))
    c.arc((cx - 112, 452, cx - 24, 548), 180, 330, (255, 236, 190, 255), 10)  # upper lid line
    # proud squint: happy arc + glow
    c.arc((cx + 34, 472, cx + 118, 548), 195, 345, (255, 214, 110, 255), 17)
    c.arc((cx + 34, 472, cx + 118, 548), 195, 345, (255, 242, 200, 255), 7)
    # raised brows
    c.arc((cx - 112, 420, cx - 28, 478), 200, 330, (255, 214, 140, 255), 10)
    c.arc((cx + 36, 424, cx + 116, 478), 210, 340, (255, 214, 140, 255), 10)

    # rosy cheeks, proud open smile with tongue, nose dot
    for side in (-1, 1):
        ch, cd = c.layer()
        cd.ellipse(box((cx + side * 118 - 42, 548, cx + side * 118 + 42, 600)), fill=(255, 130, 118, 165))
        c.paste(ch, blur=10)
    c.e((cx - 7, 536, cx + 7, 549), fill=(255, 190, 130, 255))
    c.pieslice((cx - 46, 552, cx + 46, 632), 8, 172, fill=(122, 44, 38, 255))
    c.pieslice((cx - 46, 552, cx + 46, 632), 8, 172, outline=(255, 214, 150, 255), width=int(6 * S))
    c.e((cx - 28, 588, cx + 28, 622), fill=(244, 130, 130, 255))    # tongue
    c.rr((cx - 24, 582, cx + 24, 596), 7, fill=(255, 255, 255, 255))  # teeth inside mouth

    # flour war paint: splat across forehead + cheek, dust on chin
    flour_splats(c, [(cx - 128, 392, 40, 31), (cx + 158, 478, 26, 32), (cx - 148, 592, 24, 33)], alpha=235)


def hands(c):
    """Fingers wrapped over the board's front edge: the hoist reads instantly."""
    for side in (-1, 1):
        hx = 512 + side * 208
        c.e((hx - 34, 330, hx + 34, 382), fill=(196, 228, 226, 255),
            outline=(96, 138, 144, 255), width=int(4 * S))
        for f in (-22, 0, 22):
            c.rr((hx + f - 10, 312, hx + f + 10, 352), 10, fill=(214, 240, 238, 255),
                 outline=(96, 138, 144, 255), width=int(3 * S))
        flour_splats(c, [(hx + 6, 356, 15, 81 + side)], alpha=220)


def props(c):
    # tipped flour bag, bottom-left, spilling
    shadow(c, (40, 902, 300, 958), 90, 12)
    bag = [(64, 920), (78, 800), (128, 752), (224, 764), (262, 852), (238, 924), (112, 934)]
    c.poly(bag, fill=(246, 232, 204, 255))
    c.line(bag + [bag[0]], (180, 142, 96, 255), 6)
    c.poly([(128, 752), (224, 764), (262, 852), (206, 838), (176, 786), (104, 800)], fill=(255, 253, 246, 255))
    c.poly(blob(252, 862, 34, 22, 0.2, 43), fill=(255, 253, 246, 250))
    c.e((118, 822, 206, 902), fill=(232, 110, 88, 255))
    c.e((138, 838, 186, 888), fill=(255, 240, 214, 255))
    # wheat stalk emblem (simple strokes, no text)
    c.line([(162, 884), (162, 846)], (196, 132, 60, 255), 5)
    for i in range(3):
        y = 852 + i * 11
        c.line([(162, y), (148, y - 10)], (196, 132, 60, 255), 5)
        c.line([(162, y), (176, y - 10)], (196, 132, 60, 255), 5)
    # spill + cloud + paw-ish prints trailing to robot
    c.poly(blob(292, 922, 86, 26, 0.18, 41), fill=(255, 253, 246, 245))
    for x, y, r in [(352, 936, 13), (402, 922, 11), (300, 952, 10)]:
        c.e((x - r, y - r * .7, x + r, y + r * .7), fill=(255, 253, 246, 220))
    # rolling pin + eggs bowl, bottom-right (minimal)
    shadow(c, (742, 906, 990, 952), 80, 12)
    c.pieslice((806, 806, 946, 922), 0, 180, fill=(140, 190, 200, 255))
    c.line([(806, 864), (946, 864)], (96, 138, 144, 255), 7)
    for x, y in [(838, 836), (876, 824), (912, 838)]:
        c.e((x - 24, y - 30, x + 24, y + 26), fill=(255, 244, 222, 255),
            outline=(214, 186, 150, 255), width=int(3 * S))
    c.rr((776, 932, 952, 966), 17, fill=(222, 170, 112, 255), outline=(150, 96, 54, 255), width=int(4 * S))
    for x0, x1 in [(736, 780), (948, 992)]:
        c.rr((x0, 941, x1, 958), 8, fill=(186, 124, 70, 255))
    flour_splats(c, [(860, 946, 30, 51)], alpha=200)
    # sparkles of triumph around loaf + head
    for x, y, r in [(150, 330, 20), (884, 360, 24), (812, 96, 16), (196, 96, 15), (920, 560, 15), (104, 600, 14)]:
        star = [(x, y - r), (x + r * .28, y - r * .28), (x + r, y), (x + r * .28, y + r * .28),
                (x, y + r), (x - r * .28, y + r * .28), (x - r, y), (x - r * .28, y - r * .28)]
        c.poly(star, fill=(255, 214, 110, 235))


def vignette(c):
    im, d = c.layer()
    d.ellipse(box((-260, -200, 1284, 1224)), fill=(0, 0, 0, 0))
    # darkened corners via inverse mask
    mask = Image.new("L", (W * S, H * S), 255)
    ImageDraw.Draw(mask).ellipse(box((-180, -140, 1204, 1164)), fill=0)
    mask = mask.filter(ImageFilter.GaussianBlur(90 * S))
    dark = Image.new("RGBA", (W * S, H * S), (96, 44, 16, 120))
    dark.putalpha(mask.point(lambda v: int(v * 0.55)))
    c.paste(dark)


def main():
    c = Canvas()
    gradient_bg(c)
    kitchen(c)
    robot(c)   # arms/hat tuck behind the board
    loaf(c)
    hands(c)
    props(c)
    # flour dust motes in the light
    for _ in range(70):
        x, y = random.uniform(60, 964), random.uniform(60, 900)
        r = random.uniform(1.5, 4.5)
        c.e((x - r, y - r, x + r, y + r), fill=(255, 255, 255, random.randint(60, 150)))
    vignette(c)
    out = c.img.resize((W, H), Image.LANCZOS)
    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.png"
        out.save(path, optimize=True)
    except OSError:
        out.save("entry.png", optimize=True)


if __name__ == "__main__":
    main()
