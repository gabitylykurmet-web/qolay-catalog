#!/usr/bin/env python3
"""Render an option-A YouTube Short: still images + Ken Burns motion + word-timed subtitles + text cards.

Usage: render_short.py <spec.json> <workdir> <out.mp4>
spec.json holds: images {key: file}, shots [{img, start, end, from:[cx,cy,zoom], to:[cx,cy,zoom], flash?}],
cards [{start, end, lines:[...], kind:"quote"|"source"|"name"|"pop"}], duration, audio,
and words.json (ElevenLabs Scribe words) in the workdir.
"""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
INTER = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
AMIRI = "/usr/share/fonts/opentype/fonts-hosny-amiri/Amiri-Bold.ttf"
SAFE_L, SAFE_R = 70, 890          # keep the right 15% clear of text
SUB_BASE = 1430                       # subtitle baseline (<= 1440)

spec_path, wd, out = sys.argv[1:4]
spec = json.load(open(spec_path))
os.chdir(wd)
dur = spec["duration"]

# ---- images: cover-fit into a 9:16 canvas with headroom for zoom
src = {}
for k, f in spec.get("images", {}).items():
    im = Image.open(f).convert("RGB")
    th = 2880                          # scale to a fixed height; landscape images keep full width for panning
    s = max(th / im.height, 1620 / im.width)
    src[k] = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)

def ease(u):
    return u * u * (3 - 2 * u)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stickman_scenes
import importlib
for _m in spec.get("scene_modules", []):
    importlib.import_module(_m)  # adds extra scenes to stickman_scenes.SCENES

def shot_frame(sh, t):
    if "scene" in sh:
        return stickman_scenes.SCENES[sh["scene"]](max(0.0, t - sh["start"]), sh["end"] - sh["start"])
    u = ease(min(1, max(0, (t - sh["start"]) / max(0.01, sh["end"] - sh["start"]))))
    a, b = sh["from"], sh["to"]
    cx = a[0] + (b[0] - a[0]) * u; cy = a[1] + (b[1] - a[1]) * u; z = a[2] + (b[2] - a[2]) * u
    im = src[sh["img"]]
    ch = im.height / z; cw = ch * 9 / 16
    if cw > im.width: cw = im.width; ch = cw * 16 / 9
    x0 = min(max(cx * im.width - cw / 2, 0), im.width - cw)
    y0 = min(max(cy * im.height - ch / 2, 0), im.height - ch)
    fr = im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
    return fr

# ---- subtitles from words.json, chunked to <= 4 words, broken at punctuation
words = [w for w in json.load(open("words.json"))["words"] if w.get("type") == "word" and w["text"] not in ("—", "-")]
# the subtitle shows "the Prophet ﷺ", so drop a spoken "peace be upon him" right after "Prophet"
_clean = []
for w in words:
    _clean.append(w)
    tail = [re.sub(r"[^a-z]", "", x["text"].lower()) for x in _clean[-5:]]
    if len(tail) == 5 and tail[0] == "prophet" and tail[1:] == ["peace", "be", "upon", "him"]:
        del _clean[-4:]
        _clean[-1]["text"] = _clean[-1]["text"].rstrip(",") + "."
words = _clean
chunks, cur = [], []
for w in words:
    cur.append(w)
    if len(cur) >= 4 or re.search(r'[.,?!:…"]$', w["text"]):
        chunks.append(cur); cur = []
if cur: chunks.append(cur)
for i, c in enumerate(chunks):
    c_end = chunks[i + 1][0]["start"] if i + 1 < len(chunks) else c[-1]["end"] + 0.6
    for w in c: w["chunk_end"] = c_end

f_sub = ImageFont.truetype(INTER, 66)
f_saw = ImageFont.truetype(AMIRI, 74)

def tokens_for(chunk, k):
    """Display tokens; add ﷺ after 'Prophet' unless spoken salawat follows."""
    out = []
    for j, w in enumerate(chunk):
        txt = w["text"].replace('"', "").replace("…", "…")
        m = re.match(r"(?i)(prophet)([.,?!:;]*)$", txt)
        if m:
            out.append((m.group(1), j)); out.append(("ﷺ", j))
        else:
            out.append((txt, j))
    return out

word_index = {id(w): i for i, w in enumerate(words)}

def draw_subs(fr, t):
    if any(cd.get("hide_subs") and cd["start"] <= t < cd["end"] for cd in spec["cards"]):
        return
    for c in chunks:
        if c[0]["start"] - 0.05 <= t < c[0]["chunk_end"]:
            k = word_index[id(c[0])]
            toks = tokens_for(c, k)
            d = ImageDraw.Draw(fr)
            sp = 18
            widths = [(d.textlength(tx, font=f_saw if tx.startswith("ﷺ") else f_sub)) for tx, _ in toks]
            total = sum(widths) + sp * (len(toks) - 1)
            scale = min(1, (SAFE_R - SAFE_L - 60) / total)
            x = SAFE_L + ((SAFE_R - SAFE_L) - total * scale) / 2
            pill = Image.new("RGBA", (W, H), (0, 0, 0, 0)); pd = ImageDraw.Draw(pill)
            pd.rounded_rectangle([x - 28, SUB_BASE - 92 * scale, x + total * scale + 28, SUB_BASE + 22], radius=26, fill=(8, 14, 40, 150))
            fr.paste(pill, (0, 0), pill); d = ImageDraw.Draw(fr)
            for (tx, j), wdt in zip(toks, widths):
                active = c[j]["start"] <= t
                col = (255, 214, 64) if active and t < c[j]["end"] + 0.15 else ((255, 255, 255) if active else (225, 225, 225))
                font = f_saw if tx.startswith("ﷺ") else f_sub
                if scale < 1:
                    font = ImageFont.truetype(AMIRI if tx.startswith("ﷺ") else INTER, int((74 if tx.startswith("ﷺ") else 66) * scale))
                y = SUB_BASE - (95 if tx.startswith("ﷺ") else 70) * scale
                d.text((x, y), tx, font=font, fill=col, stroke_width=7, stroke_fill=(0, 0, 0))
                x += (wdt + sp) * scale
            return

# ---- cards
f_card = {"quote": ImageFont.truetype(SERIF, 58), "source": ImageFont.truetype(INTER, 44),
          "name": ImageFont.truetype(INTER, 78), "pop": ImageFont.truetype(INTER, 64)}
f_card_small = ImageFont.truetype(INTER, 40)

def wrap(d, text, font, maxw):
    out, line = [], ""
    for wd_ in text.split(" "):
        test = (line + " " + wd_).strip()
        if d.textlength(test, font=font) <= maxw: line = test
        else: out.append(line); line = wd_
    if line: out.append(line)
    return out

def draw_cards(fr, t):
    for cd in spec["cards"]:
        if not (cd["start"] <= t < cd["end"]): continue
        a = min(1, (t - cd["start"]) / 0.25, (cd["end"] - t) / 0.25)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        kind = cd["kind"]; font = f_card[kind]
        L0 = cd.get("x0", SAFE_L)
        maxw = SAFE_R - L0 - 60
        lines = []
        for ln in cd["lines"]:
            lines += [(x, font if not ln.startswith("~") else f_card_small) for x in wrap(d, ln.lstrip("~"), font if not ln.startswith("~") else f_card_small, maxw)]
        lh = [int(fn.size * 1.3) for _, fn in lines]
        bh = sum(lh) + 60
        y0 = cd.get("y", {"source": 980, "name": 380, "pop": 560, "quote": 520}[kind])
        if kind != "pop":
            d.rounded_rectangle([L0, y0, SAFE_R, y0 + bh], radius=28,
                                fill=(10, 14, 30, int(245 * a)), outline=(30, 79, 216, int(255 * a)) if kind != "source" else None, width=5)
        y = y0 + 30
        for (tx, fn), h_ in zip(lines, lh):
            tx = tx.replace("\u00a0", " "); tw = d.textlength(tx, font=fn)
            col = (255, 214, 64, int(255 * a)) if kind == "pop" else (255, 255, 255, int(255 * a))
            d.text((L0 + (SAFE_R - L0 - tw) / 2, y), tx, font=fn, fill=col,
                   stroke_width=6 if kind == "pop" else 0, stroke_fill=(0, 0, 0, int(255 * a)))
            y += h_
        fr.paste(layer, (0, 0), layer)

# ---- render
n = int(round(dur * FPS))
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                       "-r", str(FPS), "-i", "-", "-i", spec["audio"],
                       "-filter_complex", f"[1:a]apad,atrim=0:{dur},loudnorm=I=-14:TP=-1.5:LRA=11[a]",
                       "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                       "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                       "-movflags", "+faststart", "-shortest", out], stdin=subprocess.PIPE)
shots = spec["shots"]
for i in range(n):
    t = i / FPS
    sh = next((s for s in shots if s["start"] <= t < s["end"]), shots[-1])
    fr = shot_frame(sh, t)
    # short crossfade from previous shot
    prev = [s for s in shots if s["end"] <= t + 1e-6 and s["end"] > t - 0.25 and s is not sh]
    if prev and not sh.get("cut"):
        p = prev[-1]; u = (t - p["end"]) / 0.25
        fr = Image.blend(shot_frame(p, p["end"] - 0.001), fr, min(1, max(0, u)))
    if sh.get("flash") and t - sh["start"] < 0.18:
        fr = Image.blend(fr, Image.new("RGB", (W, H), (255, 255, 255)), 0.45 * (1 - (t - sh["start"]) / 0.18))
    # fade in/out
    draw_cards(fr, t)
    draw_subs(fr, t)
    ff.stdin.write(fr.tobytes())
ff.stdin.close(); ff.wait()
print("done", out, ff.returncode)
