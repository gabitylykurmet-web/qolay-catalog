"""Procedural scenes for the Khubayb ibn Adi Short (grapes in chains).

Only objects and places are drawn. Khubayb, the woman of the house, his captors and any
Companion are never shown in any form. The only figure is the faceless modern narrator.
Importing this module adds its scenes to stickman_scenes.SCENES.
"""
import math, random
from PIL import Image, ImageDraw, ImageFilter
from stickman_scenes import (s_story_frame, W, H, BLUE, BLUE_D, NAVY, WHITE, GOLD, GOLD_D, SAND,
                             SCENES, background, glow, stickman, star, ease, lerp, _n)

IRON = (150, 160, 180)
IRON_D = (80, 88, 110)
GRAPE = (128, 56, 170)
GRAPE_L = (178, 110, 220)
WOOD = (120, 72, 40)
WOOD_D = (80, 46, 24)


def chain(d, pts, link=34, col=IRON, w=9):
    """Draw chain links along a polyline."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg = math.hypot(x1 - x0, y1 - y0); n = max(1, int(seg / (link * 0.85)))
        ang = math.atan2(y1 - y0, x1 - x0)
        for i in range(n):
            u = (i + 0.5) / n
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            if i % 2 == 0:
                a, b = link * 0.62, link * 0.36
            else:
                a, b = link * 0.62, link * 0.14
            pts_e = []
            for k in range(20):
                th = 2 * math.pi * k / 20
                ex, ey = a * math.cos(th), b * math.sin(th)
                pts_e.append((cx + ex * math.cos(ang) - ey * math.sin(ang), cy + ex * math.sin(ang) + ey * math.cos(ang)))
            d.line(pts_e + [pts_e[0]], fill=col if i % 2 == 0 else IRON_D, width=w, joint="curve")


def hanging_chain(x0, y0, length, swing, n=14):
    """Points of a chain hanging from (x0,y0), swinging by angle `swing` (radians)."""
    pts = []
    for i in range(n + 1):
        u = i / n
        a = swing * u
        pts.append((x0 + math.sin(a) * length * u, y0 + math.cos(a) * length * u))
    return pts


def grapes(d, x, y, s=1.0, hidden=()):
    """Bunch of grapes, top at (x,y). `hidden` = indices of grapes already eaten."""
    d.line([x, y - 40 * s, x + 6 * s, y + 10 * s], fill=(110, 80, 40), width=int(10 * s))
    d.polygon([(x + 4 * s, y - 20 * s), (x + 80 * s, y - 60 * s), (x + 60 * s, y - 5 * s)], fill=(90, 170, 80), outline=WHITE)
    rows = [5, 5, 4, 4, 3, 2, 1]
    r = 27 * s; idx = 0
    for ri, cnt in enumerate(rows):
        for ci in range(cnt):
            gx = x + (ci - (cnt - 1) / 2) * r * 1.7
            gy = y + 20 * s + ri * r * 1.5
            if idx not in hidden:
                d.ellipse([gx - r, gy - r, gx + r, gy + r], fill=GRAPE, outline=WHITE, width=max(2, int(4 * s)))
                d.ellipse([gx - r * 0.45, gy - r * 0.6, gx - r * 0.05, gy - r * 0.2], fill=GRAPE_L)
            idx += 1
    return idx


def sparkles(d, cx, cy, rad, t, n=14, seed=7, col=(255, 230, 140)):
    random.seed(seed)
    for i in range(n):
        a = random.uniform(0, 2 * math.pi); rr = random.uniform(0.5, 1.0) * rad
        ph = random.uniform(0, 6)
        k = 0.5 + 0.5 * math.sin(t * 5 + ph)
        if k > 0.25:
            star(d, cx + math.cos(a) * rr, cy + math.sin(a) * rr, int(4 + 10 * k), col)


def mud_houses(d, base, col=(150, 100, 70), outline=WHITE):
    for x, w, h in [(90, 170, 150), (250, 130, 220), (370, 200, 170), (560, 150, 250), (700, 210, 160), (900, 160, 200)]:
        d.rectangle([x, base - h, x + w, base], fill=col, outline=outline, width=5)
        d.rectangle([x + w * 0.4, base - h * 0.55, x + w * 0.6, base - h * 0.3], fill=(60, 40, 30))


# ---------------- scenes
def k_hook(t, dur, calm=False):
    """A heavy chain swings; a bunch of grapes drops in and glows."""
    im = background(NAVY, (14, 22, 70)); d = ImageDraw.Draw(im)
    damp = 0.35 if calm else 0.8
    swing = damp * math.exp(-t * 0.6) * math.sin(t * 2.6) + 0.08 * math.sin(t * 1.3)
    chain(d, hanging_chain(300, 640, 760, swing), link=46, w=11)
    chain(d, hanging_chain(800, 640, 700, -swing * 0.8), link=46, w=11)
    # iron shackle ring at the chain ends
    for x0, sw in ((300, swing), (800, -swing * 0.8)):
        p = hanging_chain(x0, 640, 760 if x0 == 300 else 700, sw)[-1]
        d.ellipse([p[0] - 50, p[1] - 30, p[0] + 50, p[1] + 50], outline=IRON, width=14)
    u = 1.0 if calm else ease(t / 0.35)
    gy = lerp(500, 1000, u) + (0 if u < 1 else 8 * math.sin(t * 3))
    k = 0.0 if calm else max(0.0, 1 - t / 0.6)
    im = glow(im, (560, gy + 160), 300, (190, 110, 255), 0.55 + 0.1 * math.sin(t * 4))
    im = glow(im, (560, gy + 160), 180, GOLD, 0.35); d = ImageDraw.Draw(im)
    grapes(d, 560, gy, 1.25)
    sparkles(d, 560, gy + 160, 260, t, 18)
    if k > 0:  # impact flash
        d.ellipse([560 - 300 * (1 - k), gy + 160 - 300 * (1 - k), 560 + 300 * (1 - k), gy + 160 + 300 * (1 - k)], outline=(255, 240, 180), width=6)
    return im


def k_dry(t, dur):
    """Dry Makkah: hard sun, cracked ground, bare branch, an empty basket rocking."""
    im = background((246, 168, 86), (214, 120, 60)); d = ImageDraw.Draw(im)
    pr = 110 + 8 * math.sin(t * 5)
    im = glow(im, (800, 820), 300, (255, 240, 170), 0.8); d = ImageDraw.Draw(im)
    d.ellipse([800 - pr, 820 - pr, 800 + pr, 820 + pr], fill=(255, 238, 160))
    d.polygon([(0, 1180), (260, 1050), (520, 1140), (760, 1020), (W, 1120), (W, 1300), (0, 1300)], fill=(170, 100, 70))
    mud_houses(d, 1300)
    d.rectangle([0, 1300, W, H], fill=SAND)
    random.seed(4)
    for i in range(9):  # ground cracks
        x = random.randrange(60, W - 60); y = random.randrange(1340, 1640)
        pts = [(x, y)]
        for _ in range(4):
            x += random.randint(-50, 50); y += random.randint(10, 40); pts.append((x, y))
        d.line(pts, fill=(180, 130, 70), width=5)
    # bare branch, left
    d.line([150, 1560, 170, 1340, 120, 1220], fill=WOOD_D, width=16)
    d.line([165, 1380, 250, 1300], fill=WOOD_D, width=10); d.line([140, 1260, 70, 1200], fill=WOOD_D, width=8)
    # empty basket rocking
    a = math.radians(10 * math.sin(t * 3))
    cx, cy = 600, 1500
    def R(x, y):
        return (cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a))
    d.polygon([R(-150, -70), R(150, -70), R(110, 60), R(-110, 60)], fill=(196, 140, 70), outline=WHITE)
    for k in range(-2, 3):
        d.line([R(k * 50, -70), R(k * 38, 60)], fill=(150, 100, 40), width=5)
    d.line([R(-150, -70), R(150, -70)], fill=WHITE, width=8)
    # heat shimmer lines
    for i in range(4):
        y = 1000 + i * 60 + 15 * math.sin(t * 4 + i)
        d.arc([200 + i * 120, y, 360 + i * 120, y + 40], 200, 340, fill=(255, 230, 190), width=4)
    return im


def k_road(t, dur):
    """Map-style desert: a dotted path draws itself toward a small mud-house town; a padlock pops at the end."""
    im = background((232, 196, 140), (210, 160, 100)); d = ImageDraw.Draw(im)
    random.seed(8)
    for i in range(14):  # dunes
        x = random.randrange(0, W); y = random.randrange(780, 1700)
        d.arc([x - 140, y - 40, x + 140, y + 40], 200, 340, fill=(190, 140, 80), width=6)
    tx, ty = 760, 1000  # town
    for dx, w, h in [(-110, 90, 80), (-20, 110, 120), (90, 90, 90)]:
        d.rectangle([tx + dx, ty - h, tx + dx + w, ty], fill=(150, 100, 70), outline=WHITE, width=5)
    pts = [(200, 1650), (300, 1500), (240, 1360), (420, 1260), (520, 1120), (660, 1040), (tx, ty + 20)]
    u = ease(t / max(0.1, dur * 0.8))
    total = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))
    drawn, acc = total * u, 0.0
    for a, b in zip(pts, pts[1:]):
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        for k in range(int(seg / 34)):
            if acc + k * 34 > drawn: break
            v = k * 34 / seg
            x, y = a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v
            d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(170, 40, 40))
        acc += seg
    if t > dur * 0.55:  # padlock pops above the town
        p = min(1, (t - dur * 0.55) / 0.25)
        s = max(0.01, p) * (1 + 0.08 * math.sin(t * 8))
        px, py = tx, ty - 130
        d.arc([px - 40 * s, py - 90 * s, px + 40 * s, py], 180, 360, fill=IRON, width=max(2, int(14 * s)))
        d.rounded_rectangle([px - 60 * s, py - 30 * s, px + 60 * s, py + 80 * s], radius=int(16 * s), fill=(200, 170, 60), outline=WHITE, width=max(2, int(6 * s)))
    return im


def k_prison(t, dur):
    """Night: stone wall, a barred wooden door, a swinging padlock, a chain sliding on the floor."""
    im = background(NAVY, (8, 12, 40)); d = ImageDraw.Draw(im)
    for r in range(14):  # stone blocks
        y = 620 + r * 70
        off = 0 if r % 2 else 70
        for c in range(-1, 9):
            x = c * 140 + off
            d.rectangle([x, y, x + 136, y + 66], fill=(46, 54, 88), outline=(70, 80, 120), width=3)
    d.rectangle([0, 1600, W, H], fill=(30, 34, 60))
    dx0, dy0, dx1, dy1 = 330, 760, 750, 1600
    d.rectangle([dx0 - 20, dy0 - 20, dx1 + 20, dy1], fill=(20, 20, 30))
    d.rectangle([dx0, dy0, dx1, dy1], fill=WOOD, outline=WHITE, width=8)
    for k in range(1, 5):
        d.line([dx0 + k * (dx1 - dx0) / 5, dy0, dx0 + k * (dx1 - dx0) / 5, dy1], fill=WOOD_D, width=6)
    wx0, wy0, wx1, wy1 = 440, 860, 640, 1040  # barred window with moonlight
    d.rectangle([wx0, wy0, wx1, wy1], fill=(160, 180, 230))
    for k in range(1, 5):
        x = wx0 + k * (wx1 - wx0) / 5; d.line([x, wy0, x, wy1], fill=IRON_D, width=12)
    d.rectangle([wx0, wy0, wx1, wy1], outline=IRON, width=10)
    im = glow(im, (540, 950), 200, (150, 170, 255), 0.35); d = ImageDraw.Draw(im)
    # hasp + swinging padlock
    d.rectangle([660, 1180, 790, 1215], fill=IRON, outline=WHITE, width=4)
    a = math.radians(18 * math.sin(t * 3.2) * math.exp(-t * 0.3))
    px, py = 775 + 70 * math.sin(a), 1215 + 70 * math.cos(a)
    d.arc([px - 34, py - 70, px + 34, py], 180, 360, fill=IRON, width=12)
    d.rounded_rectangle([px - 50, py - 30, px + 50, py + 60], radius=14, fill=(200, 170, 60), outline=WHITE, width=5)
    d.ellipse([px - 9, py + 5, px + 9, py + 23], fill=(40, 30, 10))
    # chain sliding along the floor
    off = (t * 90) % 46
    chain(d, [(-60 + off, 1640), (W + 60, 1660)], link=46, w=10)
    return im


def k_window(t, dur):
    """Night house with one lit window; lamp flicker; stars."""
    im = background(NAVY, (12, 20, 60)); d = ImageDraw.Draw(im)
    random.seed(12)
    for i in range(120):
        x = random.randrange(W); y = random.randrange(0, 1000)
        a = 0.5 + 0.5 * math.sin(t * 3 + i)
        c = int(140 + 110 * a); star(d, x, y, random.choice([3, 4, 6]), (c, c, 255))
    d.ellipse([140, 260, 250, 370], fill=(240, 240, 220))
    d.rectangle([0, 1480, W, H], fill=(40, 34, 50))
    d.rectangle([210, 930, 870, 1480], fill=(120, 82, 60), outline=WHITE, width=8)
    d.polygon([(180, 940), (540, 760), (900, 940)], fill=(96, 62, 46), outline=WHITE)
    fl = 1 + 0.1 * math.sin(t * 19) + 0.06 * math.sin(t * 7)
    d.rounded_rectangle([450, 1040, 630, 1240], radius=60, fill=(255, int(200 * min(1, fl)), 90), outline=WHITE, width=6)
    d.line([540, 1040, 540, 1240], fill=WOOD_D, width=8)
    d.rectangle([290, 1290, 400, 1480], fill=WOOD_D, outline=WHITE, width=5)
    im = glow(im, (540, 1140), int(260 * fl), (255, 180, 70), 0.6)
    return im


def k_grapes(t, dur):
    """Close-up: a ring of chain around a glowing bunch; grapes vanish one by one (no hand shown)."""
    im = background(NAVY, (20, 26, 80)); d = ImageDraw.Draw(im)
    cx, cy = 540, 1180
    ring = [(cx + 380 * math.cos(2 * math.pi * k / 40 + t * 0.15), cy + 380 * math.sin(2 * math.pi * k / 40 + t * 0.15)) for k in range(41)]
    im = glow(im, (cx, cy), 340, (190, 110, 255), 0.6 + 0.1 * math.sin(t * 4))
    im = glow(im, (cx, cy), 200, GOLD, 0.35); d = ImageDraw.Draw(im)
    chain(d, ring, link=50, w=11)
    order = [27, 26, 25, 24, 22, 23, 20, 21, 18, 19]
    gone = order[:max(0, min(len(order), int((t - 0.8) / 0.9) + 1))] if t > 0.8 else []
    grapes(d, cx, cy - 240, 1.55, hidden=set(gone))
    sparkles(d, cx, cy, 330, t, 20, seed=9)
    return im


def k_rizq(t, dur):
    """Light rays from above fall onto the grapes; golden sparkles drift down."""
    im = background((40, 70, 170), BLUE_D); d = ImageDraw.Draw(im)
    rays = Image.new("L", (W, H), 0); rd = ImageDraw.Draw(rays)
    for k in range(7):
        a = (k - 3) * 0.11 + 0.03 * math.sin(t * 1.5 + k)
        x_top = 540 + (k - 3) * 40
        x_bot = 540 + math.tan(a) * 1100
        rd.polygon([(x_top - 20, 0), (x_top + 20, 0), (x_bot + 80, 1300), (x_bot - 80, 1300)], fill=90 + 30 * (k % 2))
    rays = rays.filter(ImageFilter.GaussianBlur(25))
    im = Image.composite(Image.new("RGB", (W, H), (255, 240, 190)), im, rays)
    im = glow(im, (540, 1300), 320, GOLD, 0.6); d = ImageDraw.Draw(im)
    grapes(d, 540, 1100, 1.3)
    random.seed(21)
    for i in range(40):
        x = random.randrange(80, W - 80); sp = random.uniform(80, 220)
        y = (random.uniform(0, 1700) + t * sp) % 1700
        star(d, x, y, random.choice([4, 6, 8]), (255, 225, 120))
    return im


def prayer_mat(d, cx, cy, w, h, col=(30, 120, 90)):
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=int(w * 0.05), fill=col, outline=WHITE, width=max(3, int(w / 60)))
    iw, ih = w * 0.78, h * 0.82
    d.rectangle([cx - iw / 2, cy - ih / 2, cx + iw / 2, cy + ih / 2], outline=(240, 210, 120), width=max(2, int(w / 90)))
    # arch (mihrab shape) at the top of the mat
    d.arc([cx - iw * 0.32, cy - ih / 2 + ih * 0.05, cx + iw * 0.32, cy - ih / 2 + ih * 0.55], 180, 360, fill=(240, 210, 120), width=max(2, int(w / 70)))
    d.line([cx - iw * 0.32, cy - ih / 2 + ih * 0.3, cx - iw * 0.32, cy + ih * 0.25], fill=(240, 210, 120), width=max(2, int(w / 70)))
    d.line([cx + iw * 0.32, cy - ih / 2 + ih * 0.3, cx + iw * 0.32, cy + ih * 0.25], fill=(240, 210, 120), width=max(2, int(w / 70)))
    for k in (-1, 1):  # fringe
        y = cy + k * h / 2
        for i in range(9):
            x = cx - w * 0.4 + i * w * 0.1
            d.line([x, y, x, y + k * h * 0.05], fill=WHITE, width=max(2, int(w / 120)))


from PIL import ImageFont
_F2 = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", 120)


def k_mat(t, dur):
    """An empty prayer mat, centred; a sun disc and diagonal rays land across it; a "2" pulses in rings."""
    im = background((60, 90, 190), BLUE_D); d = ImageDraw.Draw(im)
    d.rectangle([0, 1120, W, H], fill=(200, 170, 130))
    u = ease(t / max(dur, 0.1))
    rays = Image.new("L", (W, H), 0); rd = ImageDraw.Draw(rays)
    for k in range(5):
        x0 = 900 + k * 30
        rd.polygon([(x0, 760), (x0 + 30, 760), (360 + k * 90 + 60, 1480), (300 + k * 90, 1480)], fill=int((70 + 50 * u) * (1 if k % 2 else 0.7)))
    im = Image.composite(Image.new("RGB", (W, H), (255, 236, 180)), im, rays.filter(ImageFilter.GaussianBlur(22)))
    im = glow(im, (930, 760), 160, (255, 240, 190), 0.9); d = ImageDraw.Draw(im)
    d.ellipse([870, 700, 990, 820], fill=(255, 240, 190))
    cx, cy = 540, 1250
    prayer_mat(d, cx, cy, 280, 400)
    for ph in (0.0, 0.5):
        p_ = (t * 0.7 + ph) % 1.0; rr = 80 + 200 * p_
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(255, 230, 150), width=max(1, int(8 * (1 - p_))))
    s = 1 + 0.1 * math.sin(t * 5)
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", int(120 * s))
    d.text((cx, cy + 20), "2", font=f, fill=(255, 220, 90), anchor="mm", stroke_width=6, stroke_fill=(40, 30, 10))
    return im


def k_mats(t, dur):
    """Prayer mats appear one by one side by side along a diagonal row receding into the distance."""
    im = background((50, 80, 190), BLUE_D); d = ImageDraw.Draw(im)
    d.polygon([(0, 900), (W, 900), (W, H), (0, H)], fill=(196, 166, 126))
    im = glow(im, (880, 880), 260, (255, 236, 180), 0.8); d = ImageDraw.Draw(im)
    d.line([0, 900, W, 900], fill=WHITE, width=5)
    n = 8
    shown = min(n, 1 + int(t / max(0.1, dur * 0.75) * n))
    for i in reversed(range(shown)):
        k = i / (n - 1)
        x = lerp(250, 860, k); y = lerp(1480, 960, k); s = lerp(1.0, 0.3, k)
        pop = min(1, (t - i * dur * 0.75 / n) / 0.25) if i == shown - 1 else 1
        prayer_mat(d, x, y, 190 * s * max(0.05, pop), 300 * s * max(0.05, pop), (30 + 10 * (i % 3), 120 - 8 * (i % 2), 90))
    return im


def k_trapped(t, dur):
    """Full frame: the narrator sits in a small dark box; the lid opens and light pours in; he stands, arms open."""
    im = background(NAVY, (6, 10, 34)); d = ImageDraw.Draw(im)
    u = ease((t - dur * 0.3) / (dur * 0.3))
    bx0, by0, bx1, by1 = 250, 560, 830, 1260
    if u > 0:
        beam = Image.new("L", (W, H), 0); bd = ImageDraw.Draw(beam)
        bd.polygon([(bx0 + 60, 300), (bx1 - 60, 300), (bx1, by1), (bx0, by1)], fill=int(170 * u))
        im = Image.composite(Image.new("RGB", (W, H), (255, 236, 170)), im, beam.filter(ImageFilter.GaussianBlur(30)))
        im = glow(im, (540, 600), 340, GOLD, 0.6 * u)
        d = ImageDraw.Draw(im)
        random.seed(31)
        for i in range(30):
            x = random.randrange(bx0 + 40, bx1 - 40); y = 320 + (random.uniform(0, 920) + t * 160) % 920
            star(d, x, y, random.choice([4, 6]), (255, 230, 140))
    d.rectangle([bx0, by0, bx1, by1], outline=WHITE, width=12)
    a = 0.55 * u  # lid hinged at the top-left corner, opens upward a little (stays below y ~ 270)
    d.line([bx0, by0, bx0 + (bx1 - bx0) * math.cos(a), by0 - (bx1 - bx0) * math.sin(a)], fill=WHITE, width=12)
    if u < 0.5:  # seated: knees bent, feet on the box floor, hands on knees
        pose = {"torso": -90, "ul_l": 155, "ll_l": 15, "ul_r": 25, "ll_r": 165,
                "ua_l": 115, "la_l": 60, "ua_r": 65, "la_r": 120, "head_tilt": 20}
        stickman(d, 540, by1 - 20 - 90, 0.95, pose)
    else:  # standing, arms open wide and up, clear of the head
        hop = 12 * abs(math.sin(min(1.0, (u - 0.5) * 2) * math.pi))
        pose = {"torso": -90, "ul_l": 105, "ll_l": 95, "ul_r": 75, "ll_r": 85,
                "ua_l": -150, "la_l": -125, "ua_r": -30, "la_r": -55, "head_tilt": -15}
        stickman(d, 540, by1 - 20 - 255 - hop, 0.95, pose)
    return im


SCENES.update({
    "k1": _n(k_hook, "shock", 1150, 0.08),
    "k2": _n(k_dry, "think", 1150, 0.06),
    "k3b": _n(k_road, "nod", 1200, 0.06),
    "k4": _n(k_prison, "awe", 1180, 0.1),
    "k5": _n(k_window, "nod", 1120, 0.08),
    "k3a": _n(s_story_frame, "point", 1060, 0.05, 540, 1.6),
    "k5b": _n(k_window, "awe", 1140, 0.1, 540, 1.4),
    "k6": _n(k_grapes, "shock", 1180, 0.12),
    "k7": _n(k_rizq, "awe", 1150, 0.08),
    "k8": _n(k_mat, "nod", 1150, 0.06),
    "k9": _n(k_mats, "hands", 1200, 0.06),
    "k10": _n(lambda t, dur: k_hook(t, dur, calm=True), "hands", 1150, 0.1),
    "k11": k_trapped,
})
