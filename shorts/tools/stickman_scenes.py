"""Animated stickman scenes on brand blue for option-A Shorts.

Each scene is a function (t, dur) -> PIL RGB image of size W x H, t = seconds since the scene started.
The stickman is ALWAYS a faceless modern narrator; never a prophet, companion or angel.
"""
import math, random
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920
BLUE = (0x1E, 0x4F, 0xD8)
BLUE_D = (0x12, 0x2F, 0x8A)
NAVY = (0x0B, 0x16, 0x3F)
WHITE = (255, 255, 255)
GOLD = (255, 200, 40)
GOLD_D = (205, 140, 20)
SAND = (232, 190, 120)
LW = 16  # stickman line width

def ease(u):
    u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)

def lerp(a, b, u):
    return a + (b - a) * u

_bg_cache = {}
def background(top=BLUE, bottom=BLUE_D):
    key = (top, bottom)
    if key not in _bg_cache:
        im = Image.new("RGB", (W, H))
        d = ImageDraw.Draw(im)
        for y in range(H):
            u = y / H
            d.line([(0, y), (W, y)], fill=tuple(int(lerp(top[i], bottom[i], u)) for i in range(3)))
        # soft vignette
        v = Image.new("L", (W, H), 0); vd = ImageDraw.Draw(v)
        vd.ellipse([-300, -200, W + 300, H + 200], fill=255)
        v = v.filter(ImageFilter.GaussianBlur(220))
        im = Image.composite(im, Image.new("RGB", (W, H), tuple(int(c * 0.55) for c in bottom)), v)
        _bg_cache[key] = im
    return _bg_cache[key].copy()

def glow(im, xy, r, color, strength=1.0):
    g = Image.new("L", (W, H), 0); gd = ImageDraw.Draw(g)
    x, y = xy
    gd.ellipse([x - r, y - r, x + r, y + r], fill=int(200 * strength))
    g = g.filter(ImageFilter.GaussianBlur(r / 2))
    return Image.composite(Image.new("RGB", (W, H), color), im, g)

# ---------------- stickman
def stickman(d, x, y, s=1.0, pose=None, col=WHITE, lw=LW):
    """x,y = hip point. pose: dict of angles in degrees (0 = right, 90 = down)."""
    p = {"torso": -90, "head_tilt": 0, "ua_l": 110, "la_l": 100, "ua_r": 70, "la_r": 80,
         "ul_l": 105, "ll_l": 95, "ul_r": 75, "ll_r": 85}
    if pose: p.update(pose)
    L = {"torso": 230 * s, "ua": 115 * s, "la": 105 * s, "ul": 135 * s, "ll": 130 * s, "head": 58 * s}
    def seg(a, ang, ln):
        r = math.radians(ang); return (a[0] + ln * math.cos(r), a[1] + ln * math.sin(r))
    hip = (x, y)
    neck = seg(hip, p["torso"], L["torso"])
    shoulder = seg(hip, p["torso"], L["torso"] * 0.82)
    head_c = seg(neck, p["torso"] + p["head_tilt"], L["head"] + 6 * s)
    w = max(4, int(lw * s))
    d.line([hip, neck], fill=col, width=w, joint="curve")
    for side in ("l", "r"):
        e = seg(shoulder, p["ua_" + side], L["ua"]); h = seg(e, p["la_" + side], L["la"])
        d.line([shoulder, e, h], fill=col, width=w, joint="curve")
        k = seg(hip, p["ul_" + side], L["ul"]); f = seg(k, p["ll_" + side], L["ll"])
        d.line([hip, k, f], fill=col, width=w, joint="curve")
    r = L["head"]
    d.ellipse([head_c[0] - r, head_c[1] - r, head_c[0] + r, head_c[1] + r], outline=col, width=w)  # faceless
    hands = {}
    for side in ("l", "r"):
        e = seg(shoulder, p["ua_" + side], L["ua"]); hands[side] = seg(e, p["la_" + side], L["la"])
    return {"head": head_c, "hand_l": hands["l"], "hand_r": hands["r"], "neck": neck}

def coin(d, x, y, r=26, tilt=1.0):
    rx = max(4, r * abs(tilt))
    d.ellipse([x - rx, y - r, x + rx, y + r], fill=GOLD, outline=GOLD_D, width=4)
    if rx > 12:
        d.ellipse([x - rx * 0.55, y - r * 0.55, x + rx * 0.55, y + r * 0.55], outline=GOLD_D, width=3)

def pouch(d, x, y, s=1.0, fill_u=1.0, col=(150, 95, 50)):
    """pouch bottom-centre at x,y; fill_u = how full (coins peeking)."""
    w, h = 190 * s, 210 * s
    d.ellipse([x - w / 2, y - h, x + w / 2, y], fill=col, outline=WHITE, width=8)
    d.polygon([(x - w * 0.28, y - h * 0.95), (x + w * 0.28, y - h * 0.95), (x + w * 0.18, y - h * 1.15), (x - w * 0.18, y - h * 1.15)], fill=col, outline=WHITE)
    d.line([x - w * 0.3, y - h * 0.97, x + w * 0.3, y - h * 0.97], fill=WHITE, width=8)
    n = int(round(7 * fill_u))
    for i in range(n):
        cx = x - w * 0.25 + (i % 4) * w * 0.17; cy = y - h * 1.1 - (i // 4) * 26 * s
        coin(d, cx, cy, 20 * s)

def ground(d, y=1500, col=(255, 255, 255)):
    d.line([60, y, W - 60, y], fill=col, width=8)

def star(d, x, y, r, col):
    d.line([x - r, y, x + r, y], fill=col, width=3); d.line([x, y - r, x, y + r], fill=col, width=3)
    d.ellipse([x - r * 0.35, y - r * 0.35, x + r * 0.35, y + r * 0.35], fill=col)

# ---------------- scenes
def s_hook(t, dur):
    """Stickman turns his bag upside down; coins pour and pile up."""
    im = background(); d = ImageDraw.Draw(im)
    ground(d)
    u = ease(t / 0.4)
    hx, hy = 540, 700 - 20 * math.sin(t * 3)
    # pouch tipped upside down, coins pouring out (no figure)
    d.ellipse([hx - 110, hy - 40, hx + 110, hy + 160], fill=(150, 95, 50), outline=WHITE, width=10)
    d.polygon([(hx - 50, hy + 150), (hx + 50, hy + 150), (hx + 35, hy + 200), (hx - 35, hy + 200)], fill=(150, 95, 50), outline=WHITE)
    random.seed(3)
    pile = 0
    for i in range(90):
        t0 = -0.6 + i * 0.022
        if t < t0: continue
        ft = t - t0
        x0 = hx + random.uniform(-40, 40); vy = random.uniform(80, 200); vx = random.uniform(-160, 160)
        y = hy + 100 + vy * ft + 0.5 * 2600 * ft * ft
        x = x0 + vx * ft
        land = 1470 - min(pile, 24) * 6
        if y >= land:
            y = land; x = x0 + vx * math.sqrt(2 * (land - hy - 100) / 2600 + 1e-6) * 0.6
            pile += 1
        coin(d, x, y, 24, math.cos(ft * 14 + i))
    return glow(im, (hx, hy + 200), 260, GOLD, 0.35)

def s_story_frame(t, dur):
    """Storybook frame with desert town at dawn; stickman narrator points at it."""
    im = background(); d = ImageDraw.Draw(im)
    fx0, fy0, fx1, fy1 = 120, 760, 960, 1360
    sun_y = lerp(1250, 1120, ease(t / dur))
    d.rounded_rectangle([fx0, fy0, fx1, fy1], radius=30, fill=(255, 170, 90))
    sky = Image.new("RGB", (fx1 - fx0, fy1 - fy0)); sd = ImageDraw.Draw(sky)
    for y in range(fy1 - fy0):
        u = y / (fy1 - fy0); sd.line([(0, y), (fx1 - fx0, y)], fill=(int(lerp(255, 255, u)), int(lerp(140, 205, u)), int(lerp(90, 140, u))))
    im.paste(sky, (fx0, fy0)); d = ImageDraw.Draw(im)
    d.ellipse([540 - 70, sun_y - 70, 540 + 70, sun_y + 70], fill=(255, 235, 150))
    # mud houses + palms silhouettes
    for i, (x, w, h) in enumerate([(160, 160, 150), (330, 200, 210), (540, 150, 130), (690, 180, 190), (850, 110, 140)]):
        d.rectangle([x, fy1 - h, x + w, fy1], fill=(150, 90, 50))
        d.rectangle([x + w * 0.4, fy1 - h * 0.45, x + w * 0.6, fy1], fill=(95, 55, 30))
    for px in (300, 640, 900):
        d.line([px, fy1, px + 15, fy1 - 260], fill=(70, 45, 25), width=14)
        for a in range(0, 360, 60):
            r = math.radians(a + math.sin(t * 2 + px) * 6)
            d.line([px + 15, fy1 - 260, px + 15 + 110 * math.cos(r), fy1 - 260 + 45 * math.sin(r) - 10], fill=(40, 90, 40), width=12)
    d.rounded_rectangle([fx0, fy0, fx1, fy1], radius=30, outline=WHITE, width=12)
    ground(d, 1700)
    return im

def s_two_pouches(t, dur, half_focus=False):
    """Table with two pouches: left one full, right one fills to half while stickman watches."""
    im = background(); d = ImageDraw.Draw(im)
    z = 1.0 if not half_focus else 1.35
    cx = 540
    def X(x): return cx + (x - cx) * z
    def Y(y): return 1150 + (y - 1150) * z
    d.rectangle([X(300), Y(1250), X(1020), Y(1290)], fill=(120, 75, 40), outline=WHITE, width=8)
    d.line([X(370), Y(1290), X(370), Y(1560)], fill=WHITE, width=10); d.line([X(950), Y(1290), X(950), Y(1560)], fill=WHITE, width=10)
    pouch(d, X(480), Y(1250), z, 1.0)
    fill_u = min(0.5, t / dur * 0.9) if not half_focus else 0.5
    pouch(d, X(820), Y(1250), z, fill_u * 2 * 0.5)
    if not half_focus:
        ground(d, 1560)
        # falling coins into right pouch
        k = int(t * 3)
        for i in range(k):
            ft = t - i / 3
            if ft < 0.5:
                coin(d, 820, 600 + ft * 1200, 22, math.cos(ft * 20))
    else:
        from PIL import ImageFont
        f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", 170)
        d.text((X(820), Y(700)), "½", fill=GOLD, font=f, anchor="mm", stroke_width=8, stroke_fill=NAVY)
        r = 90 + 6 * math.sin(t * 8)
        d.ellipse([X(820) - r * 1.6, Y(1250) - 330 * z, X(820) + r * 1.6, Y(1250) + 20], outline=GOLD, width=10)
    return im

def s_all_pile(t, dur):
    """A mountain of wealth rises; stickman jumps back, arms up."""
    im = background(); d = ImageDraw.Draw(im)
    ground(d, 1560)
    u = ease(t / (dur * 0.75))
    top = lerp(1560, 760, u)
    # pile as stacked layers
    random.seed(9)
    for row in range(40):
        y = 1560 - row * 22
        if y < top: break
        half = (1560 - y) / (1560 - 760 + 1)
        width = 420 * (1 - half) + 60
        for j in range(int(width / 30)):
            coin(d, 560 - width + j * 60 + random.uniform(-8, 8), y, 26, random.choice([1, 0.6, 0.3]))
    for (sx, sy) in [(330, 1450), (780, 1430), (450, 1300), (680, 1250)]:
        if sy > top:
            d.ellipse([sx - 90, sy - 120, sx + 90, sy + 40], fill=(170, 140, 100), outline=WHITE, width=8)
    jump = abs(math.sin(min(t, 0.6) * math.pi / 0.6)) * 60
    return glow(im, (560, top + 150), 300, GOLD, 0.5 * u)

def s_lamp(t, dur, close=False):
    """Night room, stickman sits by a flickering oil lamp."""
    im = background(NAVY, (5, 10, 30)); d = ImageDraw.Draw(im)
    z = 1.0 if not close else 1.6
    def P(x, y): return (540 + (x - 540) * z, 1200 + (y - 1200) * z)
    # arch window with moon
    x0, y0 = P(640, 640); x1, y1 = P(900, 1000)
    d.rounded_rectangle([x0, y0, x1, y1], radius=int(120 * z), fill=(20, 35, 80), outline=WHITE, width=8)
    mx, my = P(800, 740); d.ellipse([mx - 40 * z, my - 40 * z, mx + 40 * z, my + 40 * z], fill=(235, 235, 210))
    fx, fy = P(470, 1440)
    d.line([P(80, 1500), P(1000, 1500)], fill=(180, 160, 120), width=int(8 * z))
    d.ellipse([fx - 80 * z, fy - 20 * z, fx + 80 * z, fy + 40 * z], fill=(170, 90, 45), outline=WHITE, width=6)
    fl = 1 + 0.12 * math.sin(t * 23) + 0.08 * math.sin(t * 9)
    d.polygon([(fx - 18 * z, fy - 20 * z), (fx + 18 * z, fy - 20 * z), (fx, fy - 20 * z - 70 * z * fl)], fill=(255, 210, 80))
    im = glow(im, (fx, fy - 60 * z), int(330 * fl * z), (255, 170, 60), 0.7)
    d = ImageDraw.Draw(im)
    return im

def s_book(t, dur):
    """Open book with turning page; stickman reads."""
    im = background(); d = ImageDraw.Draw(im)
    bx, by = 540, 1180
    d.polygon([(bx - 380, by - 240), (bx, by - 200), (bx, by + 220), (bx - 380, by + 180)], fill=(250, 244, 230), outline=WHITE)
    d.polygon([(bx + 380, by - 240), (bx, by - 200), (bx, by + 220), (bx + 380, by + 180)], fill=(250, 244, 230), outline=WHITE)
    for i in range(7):  # text lines (abstract, no letters)
        d.line([bx - 330, by - 150 + i * 45, bx - 60, by - 120 + i * 45], fill=(190, 180, 160), width=8)
        d.line([bx + 60, by - 120 + i * 45, bx + 330, by - 150 + i * 45], fill=(190, 180, 160), width=8)
    u = (t % 1.6) / 1.6
    px = bx + 380 * math.cos(u * math.pi)
    d.polygon([(bx, by - 200), (px, by - 240 + 40 * math.sin(u * math.pi)), (px, by + 180 - 40 * math.sin(u * math.pi)), (bx, by + 220)], fill=(255, 252, 245), outline=(200, 190, 170))
    d.rectangle([bx - 400, by + 200, bx + 400, by + 240], fill=(120, 60, 40), outline=WHITE, width=6)
    return im

def s_cave(t, dur, close=False):
    """Night mountain with a cave mouth; footprints appear toward it."""
    im = background(NAVY, (8, 12, 40)); d = ImageDraw.Draw(im)
    random.seed(5)
    for i in range(140):
        x = random.randrange(W); y = random.randrange(0, 900)
        a = 0.5 + 0.5 * math.sin(t * 3 + i)
        c = int(150 + 100 * a); star(d, x, y, random.choice([3, 4, 6]), (c, c, 255))
    d.ellipse([780, 180, 900, 300], fill=(240, 240, 220))
    z = 1.0 if not close else 1.7
    def P(x, y): return (540 + (x - 540) * z, 1300 + (y - 1300) * z)
    d.polygon([P(-200, 1700), P(250, 700), P(520, 900), P(760, 620), P(1300, 1700)], fill=(60, 55, 80), outline=WHITE)
    cx, cy = P(560, 1180)
    d.ellipse([cx - 150 * z, cy - 170 * z, cx + 150 * z, cy + 120 * z], fill=(5, 5, 12), outline=WHITE, width=8)
    d.rectangle([P(-200, 1420)[0], P(0, 1420)[1], W + 200, H], fill=(214, 186, 140))
    # footprints leading toward cave
    n = int(min(12, t / max(dur, 0.1) * 14)) if not close else 12
    for i in range(n):
        fx = lerp(180, 520, i / 11) + (25 if i % 2 else -25)
        fy = lerp(1820, 1330, i / 11)
        x, y = P(fx, fy); rr = 22 * z * (1 - i / 22)
        d.ellipse([x - rr * 0.6, y - rr, x + rr * 0.6, y + rr], fill=(150, 120, 80))
    if close:
        # "danger" pulse at the entrance
        pr = 160 * z + 25 * math.sin(t * 9)
        d.ellipse([cx - pr, cy - pr, cx + pr, cy + pr], outline=(255, 90, 70), width=8)
    return im

def s_sky(t, dur):
    """Stickman looks up at a twinkling night sky."""
    im = background(NAVY, (10, 20, 60)); d = ImageDraw.Draw(im)
    random.seed(11)
    for i in range(260):
        x = random.randrange(W); y = random.randrange(0, 1450)
        a = 0.5 + 0.5 * math.sin(t * 4 + i * 1.7)
        c = int(120 + 135 * a); r = random.choice([2, 3, 4, 6, 8])
        star(d, x, y, r, (c, c, min(255, c + 20)))
    # shooting star
    st = (t % 3.0)
    if st < 0.6:
        x = 900 - st * 900; y = 200 + st * 300
        d.line([x, y, x + 140, y - 47], fill=WHITE, width=5)
    d.polygon([(0, 1500), (300, 1380), (600, 1460), (900, 1360), (W, 1420), (W, H), (0, H)], fill=(15, 20, 45))
    return glow(im, (700, 500), 300, (120, 140, 255), 0.25)

def s_road(t, dur):
    """Two lines of footprints side by side on a road to sunrise; narrator walks."""
    im = background((255, 150, 90), (255, 215, 150)); d = ImageDraw.Draw(im)
    u = ease(t / dur)
    sy = lerp(1000, 880, u)
    im = glow(im, (540, sy), 260, (255, 240, 180), 0.9); d = ImageDraw.Draw(im)
    d.ellipse([460, sy - 80, 620, sy + 80], fill=(255, 245, 200))
    d.polygon([(0, 1050), (300, 960), (560, 1020), (820, 940), (W, 1000), (W, 1100), (0, 1100)], fill=(190, 110, 80))
    d.rectangle([0, 1080, W, H], fill=(232, 190, 120))
    d.polygon([(470, 1080), (610, 1080), (1000, H), (80, H)], fill=(215, 170, 100))
    shown = int(4 + 10 * min(1, t / max(0.1, dur * 0.8)))
    for i in range(shown):
        k = i / 13; y = lerp(1880, 1120, k); s = lerp(1.0, 0.3, k)
        for side in (-1, 1):
            x = 540 + side * lerp(150, 40, k) + (12 if i % 2 else -12) * s
            d.ellipse([x - 18 * s, y - 30 * s, x + 18 * s, y + 30 * s], fill=(160, 115, 60))
    return im

def s_charity(t, dur):
    """Stickman drops a coin into a charity box; heart pulses."""
    im = background(); d = ImageDraw.Draw(im)
    ground(d, 1200)
    u = ease(min(1, t / 0.8))
    sm = stickman(d, 400, 940, 1.0, {"ua_r": lerp(60, -5, u), "la_r": lerp(80, 5, u), "ua_l": 115, "la_l": 105})
    bx, by = 700, 960
    d.rectangle([bx - 130, by, bx + 130, by + 240], fill=(255, 255, 255), outline=WHITE)
    d.rectangle([bx - 130, by, bx + 130, by + 240], outline=BLUE_D, width=8)
    d.line([bx - 50, by + 4, bx + 50, by + 4], fill=BLUE_D, width=12)
    pulse = 1 + 0.12 * math.sin(t * 7) if t > 1.4 else 1
    hx, hy, hs = bx, by + 130, 55 * pulse
    d.polygon([(hx, hy + hs), (hx - hs * 1.1, hy - hs * 0.1), (hx - hs * 0.6, hy - hs * 0.8), (hx, hy - hs * 0.35), (hx + hs * 0.6, hy - hs * 0.8), (hx + hs * 1.1, hy - hs * 0.1)], fill=(235, 60, 80))
    # coin falls from hand into slot
    hxr, hyr = sm["hand_r"]
    if t < 0.8:
        coin(d, hxr + 15, hyr, 28)
    elif t < 1.4:
        ft = (t - 0.8) / 0.6
        coin(d, lerp(hxr + 15, bx, ft), lerp(hyr, by - 10, ft * ft), 28, math.cos(ft * 12))
    im = glow(im, (hx, hy), int(200 * pulse), (255, 120, 140), 0.35 if t > 1.4 else 0)
    return im

SCENES = {
    "hook": s_hook, "story": s_story_frame, "pouches": s_two_pouches,
    "half": lambda t, dur: s_two_pouches(t, dur, half_focus=True),
    "pile": s_all_pile, "lamp": s_lamp, "lamp_close": lambda t, dur: s_lamp(t, dur, close=True),
    "book": s_book, "cave": s_cave, "cave_close": lambda t, dur: s_cave(t, dur, close=True),
    "sky": s_sky, "road": s_road, "charity": s_charity,
}


# ---------------- narrator layout: story in a framed panel, faceless narrator reacts outside it
PANEL = (60, 100, 1020, 900)   # x0, y0, x1, y1 on the final frame
NARR_POSES = {
    "shock":   {"ua_l": -130, "la_l": -110, "ua_r": -50, "la_r": -70},
    "think":   {"ua_l": 110, "la_l": 100, "ua_r": -120, "la_r": 160, "head_tilt": 8},
    "point":   {"ua_l": 110, "la_l": 100, "ua_r": -40, "la_r": -55},
    "hands":   {"ua_l": 150, "la_l": 175, "ua_r": 30, "la_r": 5},
    "awe":     {"ua_l": 140, "la_l": 120, "ua_r": 40, "la_r": 60, "head_tilt": -20},
    "nod":     {"ua_l": 105, "la_l": 95, "ua_r": 75, "la_r": 85},
}

def narrated(scene_fn, t, dur, pose="point", focus_y=1180, push=0.08, focus_x=540, base_z=1.0):
    full = scene_fn(t, dur)
    x0, y0, x1, y1 = PANEL
    pw, ph = x1 - x0, y1 - y0
    z = base_z + push * ease(t / max(dur, 0.1))
    cw = W / z; ch = cw * ph / pw
    cy = min(max(focus_y, ch / 2), H - ch / 2)
    cx = min(max(focus_x, cw / 2), W - cw / 2)
    crop = full.resize((pw, ph), Image.LANCZOS, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    im = background(); d = ImageDraw.Draw(im)
    # drop shadow + panel
    sh = Image.new("L", (W, H), 0); ImageDraw.Draw(sh).rounded_rectangle([x0 + 14, y0 + 20, x1 + 14, y1 + 20], radius=36, fill=140)
    im = Image.composite(Image.new("RGB", (W, H), (5, 12, 50)), im, sh.filter(ImageFilter.GaussianBlur(18)))
    mask = Image.new("L", (pw, ph), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, pw, ph], radius=36, fill=255)
    im.paste(crop, (x0, y0), mask)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x0, y0, x1, y1], radius=36, outline=WHITE, width=10)
    # narrator, bottom-left, gentle idle bob
    bob = 6 * math.sin(t * 3)
    p = dict(NARR_POSES.get(pose, NARR_POSES["point"]))
    if pose == "shock": bob -= 18 * abs(math.sin(min(t, 0.5) * math.pi / 0.5))
    if pose == "nod": p["head_tilt"] = 10 * math.sin(t * 4)
    stickman(d, 175, 1150 + bob, 0.62, p)
    d.line([60, 1320, 330, 1320], fill=WHITE, width=6)
    return im

def _n(fn, pose, focus_y=1180, push=0.08, focus_x=540, base_z=1.0):
    return lambda t, dur: narrated(fn, t, dur, pose, focus_y, push, focus_x, base_z)

SCENES.update({
    "n_hook": _n(s_hook, "shock", 1050),
    "n_story": _n(s_story_frame, "point", 1060, 0.05, 540, 1.3),
    "n_pouches": _n(s_two_pouches, "think", 1150),
    "n_half": _n(SCENES["half"], "think", 1100, 0.1, 820),
    "n_pile": _n(s_all_pile, "shock", 1180),
    "n_lamp": _n(s_lamp, "hands", 1150),
    "n_lamp_close": _n(SCENES["lamp_close"], "hands", 1480, 0.08, 470, 1.25),
    "n_book": _n(s_book, "nod", 1150),
    "n_cave": _n(s_cave, "awe", 1150),
    "n_cave_close": _n(SCENES["cave_close"], "shock", 1250, 0.2),
    "n_sky": _n(s_sky, "awe", 900, 0.1),
    "n_road": _n(s_road, "nod", 1300, 0.2),
})
