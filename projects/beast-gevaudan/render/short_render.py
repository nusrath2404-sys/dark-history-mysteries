#!/usr/bin/env python3
"""Beast of Gevaudan — vertical Shorts renderer (1080x1920, 24 fps).

Two supporting Shorts cut from the locked EN VO (am_liam speed 0.73):
  --short 1   NOT A WOLF                 27.00 s  (source 0.00-27.00)
  --short 2   THE KING'S HUNTER WAS WRONG 30.60 s  (source 338.35-368.95)

Usage:
  python short_render.py --short 1 --stills 0.5 2.0 5.0 15.0 20.0 25.5
  python short_render.py --short 1 --shot 12.0
  python short_render.py --short 1 --full --workers 4
"""
import argparse, json, math, os, random, sys, time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import skia
from base_rig import (font, draw_text, text_w, P_fill, C, clamp01, lerp, sstep, eio, eob,
                      ein, win, pulse, poly, draw_torn_panel, draw_tape, path_fill, stroke,
                      curve_stroke, circle, ellipse, rect, rrect, star_path,
                      ELITE, PLAY_B, PLAY_XB, PLAY_R, PLAY_I, BANGERS, CAVEAT_B, CAVEAT_R)

W, H, FPS = 1080, 1920, 24
INKC = (18, 14, 12)
INK = (36, 29, 22)
BGD = (9, 10, 15)
BGD2 = (20, 18, 24)
BLOOD = (170, 30, 22)
BLOOD_LT = (220, 70, 50)
GOLD = (229, 176, 84)
GOLD_LT = (250, 216, 138)
CREAM = (246, 238, 220)
RUST = (176, 81, 47)
PAPER = (240, 230, 202)
PAPER_DK = (214, 198, 160)
MUTED = (168, 156, 138)

SHORT_DUR = {1: 27.00, 2: 24.1666667}   # short 2 = exactly 580 frames @ 24 fps

_SCEN = None


# ------------------------------------------------------------------ assets
def art(name):
    """Lazy-load an engraving. Keeps the encoded Skia image for the process."""
    S = _SCEN
    if S is None:
        raise RuntimeError("scenery not set")
    if name not in S["art"]:
        p = os.path.join(HERE, "art", name + ".jpg")
        img = None
        try:
            data = skia.Data.MakeFromFileName(p)
        except Exception:
            data = None
        if data is None:
            with open(p, "rb") as f:
                data = skia.Data.MakeFromBytes(f.read())
        img = skia.Image.MakeFromEncoded(data)
        if img is None:
            raise RuntimeError("could not decode " + p)
        S["art"][name] = img
    return S["art"][name]


# ------------------------------------------------------------------ primitives
def out_text(cv, text, fname, size, x, y, fill, outline=INKC, ow=8, align="center", a=255, shadow=0):
    f = font(fname, size)
    w = f.measureText(text)
    if align == "center":
        x -= w / 2
    elif align == "right":
        x -= w
    if shadow:
        cv.drawString(text, x + shadow, y + shadow, f, P_fill((0, 0, 0), int(a * 0.55)))
    if ow:
        p = skia.Paint(AntiAlias=True, Color=C(outline, a))
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(ow)
        p.setStrokeJoin(skia.Paint.kRound_Join)
        cv.drawString(text, x, y, f, p)
    cv.drawString(text, x, y, f, P_fill(fill, a))
    return w


def tracked(cv, text, fname, size, x, y, rgb, a=255, track=6.0, outline=None, ow=0, align="center"):
    f = font(fname, size)
    widths = [f.measureText(ch) for ch in text]
    total = sum(widths) + track * max(0, len(text) - 1)
    if align == "center":
        x -= total / 2
    elif align == "right":
        x -= total
    for ch, wd in zip(text, widths):
        if outline and ow:
            p = skia.Paint(AntiAlias=True, Color=C(outline, a))
            p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(ow)
            p.setStrokeJoin(skia.Paint.kRound_Join)
            cv.drawString(ch, x, y, f, p)
        cv.drawString(ch, x, y, f, P_fill(rgb, a))
        x += wd + track
    return total


def draw_bg(cv, t, warm=0.0, red=0.0, seed=11):
    sh = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, H)],
                                        [C(BGD), C(BGD2)], None, skia.TileMode.kClamp)
    cv.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), skia.Paint(Shader=sh))
    # static paper-grain specks (fixed seed so the background does not boil)
    rng = random.Random(seed)
    for _ in range(140):
        x = rng.uniform(0, W); y = rng.uniform(0, H)
        s = rng.uniform(1.5, 4.0)
        cv.drawRect(skia.Rect.MakeXYWH(x, y, s, s), P_fill((190, 172, 140), rng.randint(5, 16)))
    if warm > 0:
        g = skia.GradientShader.MakeRadial(skia.Point(540, 760), 900,
                                           [C((250, 190, 90), int(70 * warm)), C((250, 190, 90), 0)], None, skia.TileMode.kClamp)
        cv.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), skia.Paint(Shader=g))
    if red > 0:
        g = skia.GradientShader.MakeRadial(skia.Point(540, 620), 1000,
                                           [C((190, 30, 20), int(150 * red)), C((120, 10, 10), 0)], None, skia.TileMode.kClamp)
        cv.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), skia.Paint(Shader=g))


def vignette(cv, strength=150):
    sh = skia.GradientShader.MakeRadial(skia.Point(W / 2, H / 2), H * 0.70,
                                        [C((3, 4, 8), 0), C((3, 4, 8), int(strength * 0.8))], None, skia.TileMode.kClamp)
    cv.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), skia.Paint(Shader=sh))


def draw_photo(cv, name, cx, cy, w, h, rot=0.0, zoom=1.0, pan=(0.0, 0.0), focus=(0.5, 0.5),
               dim=0.0, alpha=255, seed=3, border=GOLD, warm=0.0, red=0.0, frame=True):
    """Engraving inside a torn-frame panel, clipped, cover-fit with Ken Burns zoom/pan."""
    if alpha <= 0:
        return
    img = art(name)
    iw, ih = img.width(), img.height()
    cv.save()
    cv.translate(cx, cy)
    cv.rotate(rot)
    if frame:
        draw_torn_panel(cv, 0, 0, w + 44, h + 44, 0.0, seed, 1.0, (26, 21, 18), (12, 10, 10),
                        alpha, True, 6.0, border, 4.0, speckle=False)
    clip = skia.Path()
    clip.addRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h))
    cv.save()
    cv.clipPath(clip, skia.ClipOp.kIntersect, True)
    sc = max(w / iw, h / ih) * zoom
    dw, dh = iw * sc, ih * sc
    # destination top-left relative to the panel centre so the focus point sits at the centre
    dx = -focus[0] * dw + pan[0]
    dy = -focus[1] * dh + pan[1]
    samp = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
    cv.drawImageRect(img, skia.Rect.MakeXYWH(0, 0, iw, ih),
                     skia.Rect.MakeXYWH(dx, dy, dw, dh), samp, None)
    if warm > 0:
        cv.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), P_fill((250, 196, 110), int(255 * warm)))
    if red > 0:
        cv.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), P_fill((150, 20, 14), int(255 * red)))
    if dim > 0:
        cv.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), P_fill((8, 7, 9), int(255 * dim)))
    # inner ink border
    p = P_fill(INKC, alpha); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(10)
    cv.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), p)
    cv.restore()
    cv.restore()


def ribbon(cv, lines, cx, cy, w, h, rot, seed, t, t0, t1=1e9,
           fill=(28, 22, 30), fill2=(12, 10, 15), outline=GOLD, appear=0.22, over=2.0,
           exit_t=0.16, alpha_mul=1.0, shadow=True, tape=True):
    """Dark torn-paper ribbon with 1-3 lines [(text, fname, size, rgb, dy[, ow])]."""
    if t < t0 or t > t1 + exit_t:
        return 0.0
    p = clamp01((t - t0) / appear)
    q = clamp01((t - t1) / exit_t) if t1 < 1e8 else 0.0
    s = eob(p, over) * (1.0 - 0.05 * eio(q))
    al = int(255 * alpha_mul * (1.0 - eio(q)))
    if al <= 0 or s <= 0.01:
        return 0.0
    wob = math.sin((t - t0) * 16.0) * 2.0 * math.exp(-(t - t0) * 7.0) if p >= 1 else 0.0
    r = rot + wob
    draw_torn_panel(cv, cx, cy, w, h, r, seed, s, fill, fill2, al, shadow, 6.5, outline, 4.5, speckle=False)
    if tape:
        draw_tape(cv, cx + w * 0.36 * s, cy - h * 0.46 * s, 15, 108 * s, 30 * s, int(130 * al / 255))
        draw_tape(cv, cx - w * 0.37 * s, cy + h * 0.44 * s, -13, 100 * s, 28 * s, int(110 * al / 255))
    cv.save(); cv.translate(cx, cy); cv.rotate(r); cv.scale(s, s)
    for spec in lines:
        text, fname, size, rgb, dy = spec[:5]
        ow = spec[5] if len(spec) > 5 else (8 if fname == BANGERS else 5)
        out_text(cv, text, fname, size, 0, dy, rgb, INKC, ow, "center", al)
    cv.restore()
    return p


def tag(cv, text, cx, cy, t, t0, t1=1e9, size=44, fname=ELITE, rot=-1.5, seed=5,
        fill=PAPER, fill2=PAPER_DK, fg=INKC, outline=INKC, appear=0.2, pad_x=30, pad_y=16, alpha=255):
    if t < t0 or t > t1 + 0.14:
        return
    p = clamp01((t - t0) / appear)
    q = clamp01((t - t1) / 0.14) if t1 < 1e8 else 0.0
    s = (0.6 + 0.4 * eob(p, 1.9)) * (1.0 - 0.06 * eio(q))
    al = int(alpha * (1.0 - eio(q)))
    if al <= 0:
        return
    tw = text_w(text, fname, size)
    w = tw + 2 * pad_x; h = size * 1.26 + 2 * pad_y
    draw_torn_panel(cv, cx, cy, w, h, rot, seed, s, fill, fill2, al, True, 5.0, outline, 3.5)
    cv.save(); cv.translate(cx, cy); cv.rotate(rot); cv.scale(s, s)
    draw_text(cv, text, fname, size, 0, size * 0.34, fg, al, "center")
    cv.restore()


def stamp(cv, text, cx, cy, t, t0, rot=-9.0, size=150, col=BLOOD_LT, appear=0.16):
    """Slamming outlined red stamp text."""
    if t < t0:
        return
    p = clamp01((t - t0) / appear)
    s = 1.0 + 0.9 * (1.0 - eob(p, 2.4))
    al = int(255 * clamp01((t - t0) / 0.08))
    cv.save(); cv.translate(cx, cy); cv.rotate(rot); cv.scale(s, s)
    f = font(BANGERS, size)
    tw = f.measureText(text) + 70
    th = size * 1.05 + 40
    pth = skia.Path()
    pth.addRoundRect(skia.Rect.MakeXYWH(-tw / 2, -th / 2, tw, th), 26, 26)
    pnt = P_fill(col, al); pnt.setStyle(skia.Paint.kStroke_Style); pnt.setStrokeWidth(12)
    cv.drawPath(pth, pnt)
    pnt2 = P_fill(col, al); pnt2.setStyle(skia.Paint.kStroke_Style); pnt2.setStrokeWidth(5)
    cv.save(); cv.scale(0.94, 0.90); cv.drawPath(pth, pnt2); cv.restore()
    out_text(cv, text, BANGERS, size, 0, size * 0.34, col, INKC, 10, "center", al)
    cv.restore()


def crown(cv, cx, cy, s=1.0, col=GOLD, t=0.0, t0=0.0):
    if t < t0:
        return
    p = clamp01((t - t0) / 0.2)
    sc = 0.5 + 0.5 * eob(p, 2.2)
    cv.save(); cv.translate(cx, cy); cv.rotate(-10 + 3 * math.sin(t * 2.0)); cv.scale(s * sc, s * sc)
    pts = [(-120, 70), (-132, -52), (-60, 6), (0, -86), (60, 6), (132, -52), (120, 70)]
    path = poly(pts)
    path_fill(cv, path, col, 255, INKC, 8)
    cv.drawRect(skia.Rect.MakeXYWH(-120, 72, 240, 34), P_fill(col, 255))
    p2 = P_fill(INKC, 255); p2.setStyle(skia.Paint.kStroke_Style); p2.setStrokeWidth(8)
    cv.drawRect(skia.Rect.MakeXYWH(-120, 72, 240, 34), p2)
    for gx, gy in ((-132, -58), (0, -94), (132, -58)):
        circle(cv, gx, gy, 15, BLOOD_LT, 255, INKC, 6)
    circle(cv, -60, 34, 9, BLOOD, 255, INKC, 4)
    circle(cv, 0, 20, 10, BLOOD, 255, INKC, 4)
    circle(cv, 60, 34, 9, BLOOD, 255, INKC, 4)
    cv.restore()


def sun(cv, cx, cy, r, t, col=GOLD_LT):
    cv.save(); cv.translate(cx, cy)
    for i in range(12):
        a = i * math.pi / 6 + t * 0.6
        p0 = (math.cos(a) * (r + 14), math.sin(a) * (r + 14))
        p1 = (math.cos(a) * (r + 46), math.sin(a) * (r + 46))
        stroke(cv, [p0, p1], col, 10, 235)
    circle(cv, 0, 0, r, col, 255, INKC, 7)
    circle(cv, 0, 0, r * 0.55, (255, 236, 170), 160)
    cv.restore()


def qmark(cv, cx, cy, size, t, t0, col=GOLD_LT, rot=-10.0, wob=1.0):
    if t < t0:
        return
    p = clamp01((t - t0) / 0.22)
    s = 0.4 + 0.6 * eob(p, 2.6)
    y = cy + 16 * math.sin((t - t0) * 3.0 + wob * 2.0)
    cv.save(); cv.translate(cx, y); cv.rotate(rot + 6 * math.sin((t - t0) * 2.2 + wob)); cv.scale(s, s)
    out_text(cv, "?", BANGERS, size, 0, size * 0.34, col, INKC, 12, "center")
    cv.restore()


def tally(cv, cx, cy, n_total, t, t0, per=0.09, col=CREAM, wd=11, h=92, gap=30, grp=5, group_gap=46):
    """Tally marks appearing one by one."""
    shown = 0
    if t >= t0:
        shown = min(n_total, int((t - t0) / per) + 1)
    x = cx - ((min(n_total, 20)) * gap + 3 * group_gap) / 2.0 + gap / 2
    for i in range(shown):
        gi, wi = divmod(i, grp)
        gx = x + gi * (grp * gap + group_gap) + wi * gap
        pop = clamp01((t - t0 - i * per) / 0.08)
        hh = h * (0.5 + 0.5 * eob(pop, 2.0))
        stroke(cv, [(gx, cy - hh / 2), (gx, cy + hh / 2)], col, wd, 255)
        if wi == grp - 1:
            stroke(cv, [(gx - gap * 0.9, cy + h / 2 - 8), (gx + gap * 0.35, cy - h / 2 + 8)], col, wd, 255)


# ------------------------------------------------------------------ captions
def prep_cues(cues, dur):
    out = []
    for c in cues:
        out.append(dict(c, _from=max(0.0, c["start"] - 0.06),
                        _until=min(dur, c["end"] + 0.30)))
    for i in range(len(out) - 1):
        out[i]["_until"] = min(out[i]["_until"], out[i + 1]["_from"])
    # leave the final frame caption-free so the loop seam matches frame 0
    out[-1]["_until"] = min(dur - 2.0 / FPS, out[-1]["_until"])
    return out


def wrap_caption(text, fname, size, max_w):
    words = text.split()
    rows, cur = [], []
    for w in words:
        if cur and text_w(" ".join(cur + [w]), fname, size) > max_w:
            rows.append(cur); cur = [w]
        else:
            cur.append(w)
    if cur:
        rows.append(cur)
    return rows


def draw_captions(cv, t, cues):
    active = None
    for ln in cues:
        if ln["_from"] <= t < ln["_until"]:
            active = ln
            break
    if active is None:
        return
    text = active["text"]
    fname = ELITE
    size = 56
    max_w = 920
    rows = wrap_caption(text, fname, size, max_w)
    n = len(rows)
    p = clamp01((t - active["_from"]) / 0.14)
    s = 0.88 + 0.12 * eob(p, 1.9)
    row_h = size * 1.18
    max_rw = max(text_w(" ".join(r), fname, size) for r in rows)
    pad_x, pad_y = 44, 24
    w = min(1016, max_rw + 2 * pad_x)
    h = row_h * n + 2 * pad_y
    cy = 1405 + (1 - eio(p)) * 18
    age = t - active["_from"]
    rot = -0.6 + math.sin(age * 15) * 1.2 * math.exp(-age * 8) if p >= 1 else -0.6
    seed = 41 + (int(active["start"] * 7) % 5)
    draw_torn_panel(cv, 540, cy, w, h, rot, seed, s, (246, 238, 216), (224, 208, 172), 255,
                    True, 4.5, INKC, 4.5)
    words_all = text.split()
    total_chars = max(1, sum(len(wd) + 1 for wd in words_all))
    prog = total_chars * clamp01((t - active["start"]) / max(0.2, active["end"] - active["start"]))
    cv.save(); cv.translate(540, cy); cv.rotate(rot); cv.scale(s, s)
    y0 = -(n - 1) * row_h / 2 + size * 0.33
    ci = 0
    for ri, row in enumerate(rows):
        row_text = " ".join(row)
        rw = text_w(row_text, fname, size)
        x = -rw / 2
        for word in row:
            ww = text_w(word, fname, size)
            frac = clamp01((prog - ci) / max(1, len(word)))
            if frac >= 1.0:
                col = INK
            elif frac > 0.0:
                m = lerp_col(MUTED, INK, frac)
                col = m
            else:
                col = MUTED
            act = -3.0 * math.sin(frac * math.pi) if 0.0 < frac < 1.0 else 0.0
            draw_text(cv, word, fname, size, x, y0 + ri * row_h + act, col, 255, "left")
            x += ww + text_w(" ", fname, size)
            ci += len(word) + 1
    cv.restore()


def lerp_col(c1, c2, p):
    p = clamp01(p)
    return (c1[0] + (c2[0] - c1[0]) * p, c1[1] + (c2[1] - c1[1]) * p, c1[2] + (c2[2] - c1[2]) * p)


def draw_wordmark(cv, t):
    # constant from frame 0 so the loop seam (last frame -> frame 0) matches
    tracked(cv, "DARK HISTORY MYSTERIES", ELITE, 30, 540, 232, GOLD_LT, 205, 7.0, INKC, 5, "center")


def dip(cv, t, cuts, width=0.11, sliver=True):
    for c in cuts:
        d = abs(t - c) / (width * 0.5)
        if d < 1.0:
            a = int(255 * (1.0 - d) ** 1.4)
            cv.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), P_fill((5, 5, 8), a))
            if sliver:
                cv.drawRect(skia.Rect.MakeXYWH(0, 610, W, 250), P_fill(GOLD_LT, int(a * 0.14)))


def shake_off(t, hits):
    dx = dy = 0.0
    for th, amp in hits:
        dt = t - th
        if 0.0 <= dt < 0.30:
            e = math.exp(-dt * 13.0)
            dx += amp * e * math.sin(dt * 58.0)
            dy += amp * 0.6 * e * math.cos(dt * 47.0)
    return dx, dy


# ------------------------------------------------------------------ SHORT 1
# Cuts follow the real speech runs in vo/short1_vo.wav (am_liam speed 0.73):
#   0.25-4.42 cue 1 | 4.46-7.82 cue 2 | 8.48-9.80 cue 3 | 10.08-11.22 cue 4
#   11.42-13.28 cue 5 | 13.79-17.31 cue 6 | 17.88-20.93 cue 7
#   21.14-24.06 cue 8 | 24.10-26.72 cue 9
S1_CUTS = [4.45, 8.45, 10.10, 11.40, 13.70, 17.80, 24.10]
# no hit at t=0: a hit at t=0 would offset frame 0 by dy=amp*0.6 and break the loop seam
S1_HITS = [(4.45, 10.0), (8.45, 16.0), (10.10, 14.0),
           (11.40, 8.0), (13.70, 10.0), (17.80, 8.0)]
S1_LOOP = 24.10          # hook card returns here; 24.10 -> 27.00 matches 0.00 -> 2.90


def hook1(cv, t, dur=4.45):
    """Hook card — periodic in `dur` so the loop end matches frame 0."""
    ph = 2.0 * math.pi * (t % dur) / dur
    draw_bg(cv, t, red=0.55)
    draw_photo(cv, "bete", 540, 795, 950, 730, rot=-1.2 + 0.8 * math.sin(ph),
               zoom=1.07 + 0.035 * math.cos(ph), focus=(0.30, 0.40), seed=3)
    ribbon(cv, [("NOT A WOLF", BANGERS, 152, GOLD_LT, 54)], 540, 356, 960, 168,
           -1.6 + 0.8 * math.sin(ph), seed=6, t=t, t0=-1.0,
           fill=(30, 16, 18), fill2=(14, 8, 10), outline=BLOOD_LT)
    tag(cv, "1764 · FRANCE", 540, 1222, t + 1, 0.0, size=46, fname=ELITE, rot=1.2, seed=9,
        fill=(26, 20, 26), fill2=(12, 10, 14), fg=GOLD_LT, outline=GOLD)


def draw_short1(cv, t):
    if t < 4.45:
        hook1(cv, t)
    elif t < 8.45:
        p = (t - 4.45) / 4.00
        draw_bg(cv, t, red=0.18)
        draw_photo(cv, "hyenne", 540, 760, 950, 690, rot=1.2, zoom=1.03 + 0.06 * p,
                   focus=(0.52, 0.42), seed=4)
        qmark(cv, 250, 480, 190, t, 4.58, GOLD_LT, -12, 0.0)
        qmark(cv, 845, 560, 150, t, 4.76, BLOOD_LT, 10, 1.0)
        qmark(cv, 790, 400, 120, t, 4.96, CREAM, 16, 2.0)
        ribbon(cv, [("NOBODY COULD IDENTIFY IT", BANGERS, 64, GOLD_LT, 24)], 540, 1196, 930, 110,
               1.0, seed=12, t=t, t0=4.62)
    elif t < 10.10:
        p = (t - 8.45) / 1.65
        draw_bg(cv, t, red=0.42)
        draw_photo(cv, "monster", 540, 760, 980, 760, rot=-1.0, zoom=1.06 + 0.05 * p,
                   focus=(0.42, 0.36), seed=5, red=0.10)
        ribbon(cv, [("IT KILLED", BANGERS, 86, CREAM, -8), ("SHEPHERDS.", BANGERS, 112, BLOOD_LT, 70)],
               540, 360, 900, 236, -1.4, seed=7, t=t, t0=8.50,
               fill=(26, 14, 14), fill2=(12, 8, 8), outline=BLOOD_LT)
    elif t < 11.40:
        p = (t - 10.10) / 1.30
        draw_bg(cv, t, red=0.5)
        draw_photo(cv, "monster", 540, 760, 980, 760, rot=1.1, zoom=1.10 + 0.05 * p,
                   focus=(0.56, 0.52), seed=5, red=0.22)
        ribbon(cv, [("IT KILLED", BANGERS, 86, CREAM, -8), ("CHILDREN.", BANGERS, 118, BLOOD_LT, 70)],
               540, 360, 900, 236, 1.4, seed=8, t=t, t0=10.16,
               fill=(26, 14, 14), fill2=(12, 8, 8), outline=BLOOD_LT)
    elif t < 13.70:
        p = (t - 11.40) / 2.30
        draw_bg(cv, t, warm=0.55)
        draw_photo(cv, "attaque", 540, 765, 980, 720, rot=0.9, zoom=1.04 + 0.05 * p,
                   focus=(0.5, 0.42), seed=6, warm=0.08)
        sun(cv, 152, 470, 58, t)
        ribbon(cv, [("IN BROAD DAYLIGHT.", BANGERS, 66, CREAM, 24)], 540, 1206, 920, 112,
               -1.1, seed=13, t=t, t0=11.48, outline=GOLD)
    elif t < 17.80:
        p = (t - 13.70) / 4.10
        draw_bg(cv, t, red=0.35)
        draw_photo(cv, "bete", 540, 790, 980, 760, rot=-0.8, zoom=1.05 + 0.05 * p,
                   focus=(0.36, 0.36), seed=3, dim=0.62)
        ribbon(cv, [("BY THE TIME IT WAS OVER", ELITE, 42, CREAM, 18)], 540, 352, 890, 104,
               -1.0, seed=14, t=t, t0=13.78, outline=GOLD)
        n = int(100 * clamp01((t - 13.95) / 1.45))
        cv.save(); cv.translate(540, 720)
        bump = 1.0 + 0.05 * pulse(t, 13.95 + 1.45, 0.22)
        cv.scale(bump, bump)
        out_text(cv, "%d+" % n, BANGERS, 280, 0, 84, GOLD_LT, INKC, 18, "center", 255, shadow=10)
        out_text(cv, "TIMES", BANGERS, 96, 0, 196, CREAM, INKC, 12, "center")
        cv.restore()
        tag(cv, "1764 – 1767", 540, 1050, t, 15.95, size=46, fname=ELITE, rot=-1.2, seed=17,
            fill=(26, 20, 26), fill2=(12, 10, 14), fg=GOLD_LT, outline=GOLD)
    elif t < S1_LOOP:
        p = (t - 17.80) / (S1_LOOP - 17.80)
        draw_bg(cv, t, red=0.4)
        draw_photo(cv, "estampe", 540, 770, 980, 780, rot=0.8, zoom=1.03 + 0.06 * p,
                   focus=(0.48, 0.42), seed=7, dim=0.50)
        p1 = clamp01((t - 17.90) / 0.24)
        s1 = 0.6 + 0.4 * eob(p1, 2.2)
        cv.save(); cv.translate(540, 600); cv.scale(s1, s1)
        tracked(cv, "THE TRUE STORY OF", ELITE, 44, 0, 12, GOLD_LT, 255, 7.0, INKC, 6, "center")
        cv.restore()
        p2 = clamp01((t - 18.12) / 0.24)
        s2 = 0.55 + 0.45 * eob(p2, 2.2)
        cv.save(); cv.translate(540, 800); cv.scale(s2, s2)
        out_text(cv, "BEAST OF", BANGERS, 186, 0, 62, CREAM, INKC, 18, "center", 255, shadow=10)
        cv.restore()
        p3 = clamp01((t - 18.40) / 0.24)
        s3 = 0.55 + 0.45 * eob(p3, 2.2)
        cv.save(); cv.translate(540, 985); cv.scale(s3, s3)
        out_text(cv, "GÉVAUDAN", BANGERS, 212, 0, 72, GOLD_LT, INKC, 18, "center", 255, shadow=10)
        cv.restore()
        if t >= 18.66:
            a = clamp01((t - 18.66) / 0.3)
            stroke(cv, [(270, 1082), (810, 1082)], BLOOD_LT, 10, int(255 * a))
            stroke(cv, [(320, 1102), (760, 1102)], GOLD, 5, int(220 * a))
        tag(cv, "1764 – 1767", 540, 1190, t, 19.10, size=48, fname=ELITE, rot=1.2, seed=19,
            fill=(26, 20, 26), fill2=(12, 10, 14), fg=GOLD_LT, outline=GOLD)
    else:
        # one periodic cycle from S1_LOOP to the last frame: at the last frame the
        # phase reaches 2*pi, which is identical to frame 0's phase 0 (exact loop seam)
        hook1(cv, t - S1_LOOP, dur=SHORT_DUR[1] - 1.0 / FPS - S1_LOOP)


# ------------------------------------------------------------------ SHORT 2
# Real speech runs in vo/short2_vo.wav (source 340.88-365.08, 24.20 s):
#   0.09-4.08 Survivors ... body. | 4.18-5.99 They identified it as the beast.
#   6.55-9.78 The wolf was taken to the King, stuffed, and displayed at court.
#   10.43-11.87 Antoine was celebrated. | 12.08-13.53 Poems were written about him.
#   14.02-17.20 The people of Gevaudan believed the nightmare was over.
#   17.50-18.12 It was not. | 18.64-20.05 The attacks continued.
#   20.95-24.08 Almost two years later, the killings were still going on.
S2_CUTS = [4.10, 6.48, 10.35, 14.00, 17.45, 20.20]
# no hit at t=0 (loop seam: frame 0 must equal the crossfaded last frame)
S2_HITS = [(4.10, 8.0), (6.48, 10.0), (10.35, 8.0), (14.00, 6.0),
           (17.45, 16.0), (18.02, 12.0), (18.64, 8.0), (20.20, 10.0)]
S2_XFADE = 0.32


def thook2(cv, t):
    """Short 2 hook card. Also used (at t=0) for the loop crossfade."""
    draw_bg(cv, t, red=0.35)
    draw_photo(cv, "monster", 540, 805, 960, 730, rot=-1.0 + 0.5 * math.sin(t * 1.4),
               zoom=1.04 + 0.02 * math.sin(t * 1.1), focus=(0.45, 0.38), seed=21)
    draw_torn_panel(cv, 540, 372, 940, 252, -1.2 + 0.5 * math.sin(t * 1.4), 22, 1.0,
                    (30, 16, 18), (14, 8, 10), 255, True, 6.5, BLOOD_LT, 4.5, speckle=False)
    cv.save(); cv.translate(540, 372); cv.rotate(-1.2 + 0.5 * math.sin(t * 1.4))
    out_text(cv, "THE KING'S HUNTER", BANGERS, 88, 0, -8, CREAM, INKC, 12, "center")
    out_text(cv, "WAS WRONG", BANGERS, 122, 0, 96, BLOOD_LT, INKC, 14, "center")
    cv.restore()
    # tag constant from frame 0 so loop seam matches
    tag(cv, "1765 · FRANCE", 540, 1228, t + 1, 0.0, size=46, fname=ELITE, rot=1.2, seed=23,
        fill=(26, 20, 26), fill2=(12, 10, 14), fg=GOLD_LT, outline=GOLD)


def draw_short2(cv, t):
    if t < 4.10:
        thook2(cv, t)
    elif t < 6.48:
        p = (t - 4.10) / 2.38
        draw_bg(cv, t, red=0.2)
        draw_photo(cv, "hyenne", 540, 775, 950, 700, rot=1.2, zoom=1.04 + 0.05 * p,
                   focus=(0.52, 0.44), seed=24)
        ribbon(cv, [("IDENTIFIED AS THE BEAST", BANGERS, 70, GOLD_LT, 26)], 540, 1210, 930, 116,
               -1.0, seed=25, t=t, t0=4.20)
    elif t < 10.35:
        p = (t - 6.48) / 3.87
        draw_bg(cv, t, warm=0.35)
        draw_photo(cv, "bete", 540, 790, 970, 720, rot=0.9, zoom=1.04 + 0.05 * p,
                   focus=(0.5, 0.46), seed=26)
        crown(cv, 168, 470, s=0.78, col=GOLD, t=t, t0=6.55)
        ribbon(cv, [("TAKEN TO THE KING", BANGERS, 82, GOLD_LT, 30)], 540, 364, 900, 128,
               1.2, seed=27, t=t, t0=6.58, outline=GOLD)
        tag(cv, "STUFFED · DISPLAYED AT COURT", 540, 1210, t, 8.55, size=40, fname=ELITE,
            rot=-1.0, seed=28, fill=(26, 20, 26), fill2=(12, 10, 14), fg=GOLD_LT, outline=GOLD)
    elif t < 14.00:
        p = (t - 10.35) / 3.65
        draw_bg(cv, t, warm=0.5)
        draw_photo(cv, "bete", 540, 790, 980, 760, rot=-0.8, zoom=1.05 + 0.05 * p,
                   focus=(0.38, 0.4), seed=29, dim=0.62)
        # gold medal
        pp = clamp01((t - 10.42) / 0.25)
        ms = 0.5 + 0.5 * eob(pp, 2.2)
        cv.save(); cv.translate(540, 745); cv.rotate(-6 + 3 * math.sin(t * 1.6)); cv.scale(ms, ms)
        circle(cv, 0, 0, 190, GOLD, 255, INKC, 10)
        circle(cv, 0, 0, 162, PAPER, 255, INKC, 6)
        circle(cv, 0, 0, 146, PAPER, 255, RUST, 4)
        path_fill(cv, star_path(0, -84, 26, 11, 5, -math.pi / 2), BLOOD, 255, INKC, 5)
        out_text(cv, "ANTOINE", BANGERS, 86, 0, 30, INK, INKC, 0, "center")
        out_text(cv, "CELEBRATED", BANGERS, 54, 0, 92, RUST, INKC, 0, "center")
        cv.restore()
        ribbon(cv, [("ANTOINE WAS CELEBRATED", BANGERS, 70, CREAM, 26)], 540, 364, 930, 118,
               -1.2, seed=30, t=t, t0=10.45)
        tag(cv, "POEMS WERE WRITTEN ABOUT HIM", 540, 1180, t, 12.05, size=40, fname=ELITE,
            rot=1.0, seed=31, fill=(26, 20, 26), fill2=(12, 10, 14), fg=GOLD_LT, outline=GOLD)
    elif t < 17.45:
        p = (t - 14.00) / 3.45
        draw_bg(cv, t, warm=0.85)
        draw_photo(cv, "hyenne", 540, 800, 950, 720, rot=-0.8, zoom=1.04 + 0.05 * p,
                   focus=(0.5, 0.44), seed=32, warm=0.10)
        ribbon(cv, [("THE NIGHTMARE", BANGERS, 88, CREAM, -6), ("WAS OVER", BANGERS, 118, GOLD_LT, 74)],
               540, 372, 920, 246, 1.2, seed=33, t=t, t0=14.08, outline=GOLD)
    elif t < 20.20:
        p = (t - 17.45) / 2.75
        draw_bg(cv, t, red=0.85)
        draw_photo(cv, "attaque", 540, 800, 980, 750, rot=-0.6, zoom=1.06 + 0.04 * p,
                   focus=(0.5, 0.46), seed=34, dim=0.66, red=0.12)
        p1 = clamp01((t - 17.50) / 0.16)
        s1 = 1.0 + 0.8 * (1.0 - eob(p1, 2.4))
        cv.save(); cv.translate(540, 720); cv.scale(s1, s1)
        out_text(cv, "IT WAS NOT.", BANGERS, 178, 0, 60, CREAM, INKC, 18, "center", 255, shadow=10)
        cv.restore()
        stamp(cv, "WRONG", 695, 995, t, 18.02, rot=-11.0, size=150)
        ribbon(cv, [("THE ATTACKS CONTINUED.", BANGERS, 68, CREAM, 24)], 540, 1208, 900, 114,
               1.0, seed=35, t=t, t0=18.66, fill=(26, 14, 14), fill2=(12, 8, 8), outline=BLOOD_LT)
    else:
        tend = SHORT_DUR[2] - 1.0 / FPS
        p = (t - 20.20) / max(0.1, tend - 20.20)
        draw_bg(cv, t, red=0.45)
        draw_photo(cv, "estampe", 540, 780, 960, 750, rot=-0.8, zoom=1.04 + 0.05 * p,
                   focus=(0.46, 0.42), seed=36, dim=0.15)
        ribbon(cv, [("ALMOST TWO YEARS LATER", BANGERS, 76, CREAM, 28)], 540, 356, 930, 122,
               -1.1, seed=37, t=t, t0=20.98, outline=BLOOD_LT)
        tag(cv, "THE KILLINGS WERE STILL GOING ON", 540, 1195, t, 22.05, size=40, fname=ELITE,
            rot=1.0, seed=38, fill=(26, 20, 26), fill2=(12, 10, 14), fg=GOLD_LT, outline=GOLD)


# ------------------------------------------------------------------ frame paint
def paint(cv, short, t):
    S = _SCEN
    cuts = S1_CUTS if short == 1 else S2_CUTS
    hits = S1_HITS if short == 1 else S2_HITS
    dx, dy = shake_off(t, hits)
    cv.save()
    cv.translate(dx, dy)
    if short == 1:
        draw_short1(cv, t)
    else:
        draw_short2(cv, t)
    cv.restore()
    if short == 2:
        # loop seam: crossfade the last 0.32 s into the hook card at t=0
        tend = SHORT_DUR[2] - 1.0 / FPS
        f = clamp01((t - (tend - S2_XFADE)) / S2_XFADE)
        if f > 0.0:
            tmp = skia.Surface(W, H)
            thook2(tmp.getCanvas(), 0.0)
            pnt = skia.Paint()
            pnt.setAlphaf(eio(f))
            cv.drawImageRect(tmp.makeImageSnapshot(), skia.Rect.MakeXYWH(0, 0, W, H),
                             skia.Rect.MakeXYWH(0, 0, W, H), skia.SamplingOptions(), pnt)
    vignette(cv, 150)
    dip(cv, t, cuts, 0.10)
    draw_wordmark(cv, t)
    draw_captions(cv, t, S["cues"])


def render_frame(short, fi):
    t = fi / FPS
    surface = skia.Surface(W, H)
    cv = surface.getCanvas()
    paint(cv, short, t)
    return surface.makeImageSnapshot()


def _init(short):
    global _SCEN
    with open(os.path.join(HERE, "vo", "cues_short%d.json" % short), encoding="utf-8") as f:
        cj = json.load(f)
    _SCEN = {"short": short, "cues": prep_cues(cj["cues"], SHORT_DUR[short]), "art": {},
             "pid": os.getpid()}


def _worker(args):
    short, idxs = args
    if _SCEN is None or _SCEN.get("short") != short or _SCEN.get("pid") != os.getpid():
        _init(short)
    fdir = os.path.join(HERE, "frames", "short%d" % short)
    n = 0
    for fi in idxs:
        render_frame(short, fi).save(os.path.join(fdir, "f%04d.png" % fi), skia.kPNG)
        n += 1
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--short", type=int, choices=[1, 2], required=True)
    ap.add_argument("--stills", nargs="*", type=float)
    ap.add_argument("--shot", type=float)
    ap.add_argument("--range", nargs=2, type=int)
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--scale", type=float, default=0.5)
    a = ap.parse_args()
    _init(a.short)
    dur = SHORT_DUR[a.short]
    nframes = int(round(dur * FPS))
    if a.stills is not None:
        od = os.path.join(HERE, "stills"); os.makedirs(od, exist_ok=True)
        for t in a.stills:
            if t >= dur:
                continue
            img = render_frame(a.short, int(round(t * FPS)))
            w, h = int(W * a.scale), int(H * a.scale)
            surf = skia.Surface(w, h); cv = surf.getCanvas()
            cv.drawImageRect(img, skia.Rect.MakeXYWH(0, 0, W, H),
                             skia.Rect.MakeXYWH(0, 0, w, h),
                             skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), None)
            p = os.path.join(od, "s%d_%06.2f.png" % (a.short, t))
            surf.makeImageSnapshot().save(p, skia.kPNG)
            print("still", p, flush=True)
        return
    if a.shot is not None:
        od = os.path.join(HERE, "stills"); os.makedirs(od, exist_ok=True)
        p = os.path.join(od, "full%d_%06.2f.png" % (a.short, a.shot))
        render_frame(a.short, int(round(a.shot * FPS))).save(p, skia.kPNG)
        print("shot", p, flush=True)
        return
    fdir = os.path.join(HERE, "frames", "short%d" % a.short)
    os.makedirs(fdir, exist_ok=True)
    if a.range:
        idxs = list(range(a.range[0], min(a.range[1], nframes)))
    elif a.full:
        idxs = [fi for fi in range(nframes)
                if not (os.path.exists(os.path.join(fdir, "f%04d.png" % fi))
                        and os.path.getsize(os.path.join(fdir, "f%04d.png" % fi)) > 20000)]
    else:
        ap.error("one of --stills/--shot/--range/--full required")
    if not idxs:
        print("nothing to render (%d frames exist)" % nframes)
        return
    t0 = time.time()
    nw = max(1, min(a.workers, len(idxs)))
    chunk = max(1, min(24, (len(idxs) + nw * 4 - 1) // (nw * 4)))
    tasks = [(a.short, idxs[i:i + chunk]) for i in range(0, len(idxs), chunk)]
    done = 0
    if nw == 1:
        for tk in tasks:
            done += _worker(tk)
            print("frames %d/%d  %.1fs" % (done, len(idxs), time.time() - t0), flush=True)
    else:
        with Pool(nw) as pool:
            for n in pool.imap_unordered(_worker, tasks):
                done += n
                print("frames %d/%d  %.1fs" % (done, len(idxs), time.time() - t0), flush=True)
    print("DONE %d frames in %.1fs" % (done, time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
