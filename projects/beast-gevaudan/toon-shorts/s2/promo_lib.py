#!/usr/bin/env python3
"""Rubber-Hose Toon vertical 1080x1920 kit (self-contained).

Builds on `base_rig.py` (helpers, palette, fonts, study, monk, devil) and `toon.py`
(rubber-hose `person()`, saints, frescos, crowd, props, tags, speech bubbles) in this
same folder, then adds the vertical stage: enhanced red-imp rig `draw_imp()`,
channel header bug, edge shades, rays, sparkles, dizzy rings, impact stars, speed
trails, caption cards, speech bubbles, vertical backgrounds (navy rays, church wall,
police station, dance hall), and gag props (plaque, bucket, turkey, paint tube, gavel,
truncheon, rubber stamp, screen shake, spring squash).
Every drawing function is deterministic f(t).
"""
import math, os, random, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import skia
import base_rig as BR
from base_rig import *  # noqa: F401,F403
import toon as TN
from toon import (person, out_text, draw_tracked, draw_text, font, simple_tag, glow_ellipse,
                  star4, draw_saint, draw_fresco_panel, draw_brush, draw_palette)

W, H, FPS = 1080, 1920, 24
FLOOR = 1372.0
CX = 540.0

DEVIL_HOT = (232, 96, 62)

# palette (base_rig)
NAVY = (22, 28, 48)
NAVY_DK = (8, 10, 20)
RUSTC = RUST
GOLD_D = (150, 110, 44)


def seg(t, a, b):
    return clamp01((t - a) / (b - a)) if b > a else (1.0 if t >= b else 0.0)


def lerp_col(c1, c2, p):
    p = clamp01(p)
    return (c1[0] + (c2[0] - c1[0]) * p, c1[1] + (c2[1] - c1[1]) * p, c1[2] + (c2[2] - c1[2]) * p)


def qbez(p0, p1, p2, s):
    u = 1.0 - s
    return (u * u * p0[0] + 2 * u * s * p1[0] + s * s * p2[0],
            u * u * p0[1] + 2 * u * s * p1[1] + s * s * p2[1])


# ============================================================ THE IMP (enhanced rig, from toon_rig)
def draw_imp(cv, x, y, sc, t, look=(-.5, .1), pose='rest', flip=1, bob=True, wing=True,
             brows=0.0, eyes='open', mouth='grin', wink=False, head_tilt=None, body_lean=0.0,
             sweat=False, steam=0.0, squash=1.0, tail_wag=7.0, wing_flap=14.0, dizzy=False,
             blink_seed=0.0, shock=False, blush=False, tint_hot=0.0):
    """Red devil at feet (x, y), local height ~ 450 px. Same design as dhm-devils-bible-cartoon.

    pose: rest | wave | crossed | point | open | rub | shrug | cheer | thumbs | flail | slump | hips
    eyes: open | wide | happy | shut | squint | dizzy
    mouth: grin | cackle | flat | pout | smirk | oh | tongue | sad
    brows: -1 (angry V) .. 0 neutral .. +1 (raised)
    """
    if sc <= 0.02:
        return
    by = (math.sin(t * 2.4) * 5 if bob else 0.0)
    body_c = lerp_col(DEVIL_R, DEVIL_HOT, clamp01(tint_hot))
    body_sh = lerp_col(DEVIL_SH, (182, 64, 40), clamp01(tint_hot))
    cv.save()
    cv.translate(x, y + by)
    cv.scale(sc * flip * (1.0 / math.sqrt(max(0.05, squash))), sc * squash)
    cv.rotate(body_lean)

    # ---- tail
    wag = math.sin(t * tail_wag) * 16
    tail = skia.Path(); tail.moveTo(-52, -64); tail.quadTo(120, -30 + wag, 128, -96 + wag)
    p = P_fill(body_c); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(13); p.setStrokeCap(skia.Paint.kRound_Cap)
    cv.drawPath(tail, p)
    tip = skia.Path(); tip.moveTo(128, -118 + wag); tip.lineTo(104, -84 + wag); tip.lineTo(146, -78 + wag); tip.close()
    path_fill(cv, tip, body_c, 255, INKC, 4)

    # ---- wings
    if wing:
        flap = math.sin(t * 14) * wing_flap
        for sgn in (-1, 1):
            wg = skia.Path(); wg.moveTo(44 * sgn, -190)
            wg.quadTo(150 * sgn, -236 + flap, 176 * sgn, -168 + flap)
            wg.quadTo(120 * sgn, -150 + flap, 128 * sgn, -104 + flap)
            wg.quadTo(84 * sgn, -128, 52 * sgn, -120); wg.close()
            path_fill(cv, wg, body_sh, 255, INKC, 5)

    # ---- body
    body = skia.Path(); body.moveTo(-72, 0); body.quadTo(-88, -150, -40, -216)
    body.quadTo(0, -252, 40, -216); body.quadTo(88, -150, 72, 0); body.close()
    path_fill(cv, body, body_c, 255, INKC, 6)
    belly = skia.Path(); belly.addOval(skia.Rect.MakeXYWH(-42, -150, 84, 138))
    path_fill(cv, belly, BELLY, 255, INKC, 4)

    # ---- arms
    def arm(sgn, hx, hy, sleeve=21, claws=True, bend=-1, thumb=False):
        shx, shy = 58 * sgn, -196
        ex, ey = eclipse(shx, shy, hx, hy, 74, 74, bend=bend)
        curve_stroke(cv, (shx, shy), (ex, ey), (hx, hy), body_c, sleeve)
        if claws:
            base_ang = math.atan2(hy - ey, hx - ex)
            if thumb:
                # close the hand into a fist and stick the thumb out
                circle(cv, hx, hy, 27, body_c, 255, INKC, 5)
                tx_ = hx + math.cos(base_ang - 0.9) * 34
                ty_ = hy + math.sin(base_ang - 0.9) * 34 - 10
                curve_stroke(cv, (hx, hy), ((hx + tx_) / 2, hy - 18), (tx_, ty_), INKC, 19)
                curve_stroke(cv, (hx, hy), ((hx + tx_) / 2, hy - 18), (tx_, ty_), body_c, 11)
            else:
                for fi in (-1, 0, 1):
                    fa = base_ang + fi * .55
                    x2, y2 = hx + math.cos(fa) * 30, hy + math.sin(fa) * 30 - 4
                    curve_stroke(cv, (hx, hy), ((hx + x2) / 2, hy - 10), (x2, y2), INKC, 15)
                    curve_stroke(cv, (hx, hy), ((hx + x2) / 2, hy - 10), (x2, y2), body_c, 8)

    def pose_arms():
        if pose == 'crossed':
            arm(-1, 58, -150, bend=1); arm(1, -58, -150, bend=-1)
        elif pose == 'shrug':
            sw = math.sin(t * 9) * 6
            arm(-1, -182, -258 + sw, bend=1); arm(1, 182, -258 + sw, bend=-1)
        elif pose == 'open':
            sw = math.sin(t * 8) * 6
            arm(-1, -176, -205 + sw, bend=1); arm(1, 176, -205 - sw, bend=-1)
        elif pose == 'rub':
            sw = math.sin(t * 16) * 9
            arm(-1, -34 + sw, -140, bend=1); arm(1, 34 - sw, -140, bend=-1)
        elif pose == 'point':
            arm(-1, -122, -128, bend=1); arm(1, 152, -86 + math.sin(t * 8) * 6, bend=-1)
        elif pose == 'wave':
            arm(-1, -122, -128, bend=1)
            arm(1, 132, -268 + math.sin(t * 10) * 22, bend=-1)
        elif pose == 'cheer':
            sw = abs(math.sin(t * 9)) * 12
            arm(-1, -142, -300 - sw, bend=-1); arm(1, 142, -300 - sw, bend=1)
        elif pose == 'thumbs':
            arm(-1, -122, -128, bend=1); arm(1, 150, -214 + math.sin(t * 8) * 5, bend=-1, thumb=True)
        elif pose == 'flail':
            sw = math.sin(t * 30) * 26
            arm(-1, -168, -286 + sw, bend=1); arm(1, 168, -286 - sw, bend=-1)
        elif pose == 'slump':
            arm(-1, -118, -60, bend=1); arm(1, 118, -60, bend=-1)
        elif pose == 'hips':
            arm(-1, -86, -132, bend=1); arm(1, 86, -132, bend=-1)
        elif pose == 'clap':
            sep = 14 + 82 * abs(math.sin(math.pi * (t - 37.56) / 0.20))
            arm(-1, sep, -158, bend=1); arm(1, -sep, -158, bend=-1)
        else:
            arm(-1, -122, -128, bend=1); arm(1, 122, -128, bend=-1)
    pose_arms()

    # ---- head
    cv.save()
    cv.translate(0, -262)
    cv.rotate((math.sin(t * 3.1) * 4) if head_tilt is None else head_tilt)
    for sgn in (-1, 1):
        horn = skia.Path(); horn.moveTo(34 * sgn, -44); horn.quadTo(84 * sgn, -78, 92 * sgn, -28)
        horn.quadTo(64 * sgn, -52, 40 * sgn, -34); horn.close()
        path_fill(cv, horn, (240, 230, 204), 255, INKC, 4)
    for sgn in (-1, 1):
        ear = skia.Path(); ear.moveTo(58 * sgn, -6); ear.lineTo(102 * sgn, -26); ear.lineTo(64 * sgn, 16); ear.close()
        path_fill(cv, ear, body_c, 255, INKC, 4)
    face = skia.Path(); face.addOval(skia.Rect.MakeXYWH(-62, -56, 124, 122))
    path_fill(cv, face, body_c, 255, INKC, 6)
    muz = skia.Path(); muz.addOval(skia.Rect.MakeXYWH(-40, 8, 80, 54))
    path_fill(cv, muz, BELLY, 255, None)
    if blush:
        circle(cv, -44, 22, 11, (236, 120, 110), 150, None)
        circle(cv, 44, 22, 11, (236, 120, 110), 150, None)

    # brows
    for sgn in (-1, 1):
        if brows >= 0:
            y0 = -24 - 9 * brows; y1 = -27 - 11 * brows
        else:
            k = -brows
            y0 = -25 - 5 * k; y1 = -25 + 13 * k
        if pose == 'shrug' and brows >= -0.1:
            y0 = -36; y1 = -38
        stroke(cv, [(sgn * 42, y0), (sgn * 10, y1)], INKC, 6)

    # eyes
    blink = ((t * 0.31 + blink_seed) % 1.0) > 0.955
    for sgn in (-1, 1):
        ex_, ey_ = sgn * 26, -12
        closed = wink and sgn < 0
        if eyes == 'happy':
            ec = skia.Path(); ec.moveTo(ex_ - 16, ey_ + 5); ec.quadTo(ex_, ey_ - 15, ex_ + 16, ey_ + 5)
            pp = P_fill(INKC); pp.setStyle(skia.Paint.kStroke_Style); pp.setStrokeWidth(6); pp.setStrokeCap(skia.Paint.kRound_Cap); cv.drawPath(ec, pp)
        elif closed or eyes == 'shut' or (eyes == 'open' and blink):
            ec = skia.Path(); ec.moveTo(ex_ - 15, ey_); ec.quadTo(ex_, ey_ + 10, ex_ + 15, ey_)
            pp = P_fill(INKC); pp.setStyle(skia.Paint.kStroke_Style); pp.setStrokeWidth(5); pp.setStrokeCap(skia.Paint.kRound_Cap); cv.drawPath(ec, pp)
        elif eyes == 'dizzy':
            stroke(cv, [(ex_ - 11, ey_ - 11), (ex_ + 11, ey_ + 11)], INKC, 6)
            stroke(cv, [(ex_ - 11, ey_ + 11), (ex_ + 11, ey_ - 11)], INKC, 6)
        elif eyes == 'squint':
            ellipse(cv, ex_, ey_ + 2, 16, 9, (250, 248, 242), 255, INKC, 4)
            circle(cv, ex_ + look[0] * 8, ey_ + 2, 5.5, INKC, 255, None)
            stroke(cv, [(ex_ - 19, ey_ - 6), (ex_ + 19, ey_ - 2 + 4 * (1 if sgn < 0 else -1) * 0)], INKC, 5)
        else:
            rx, ry = (21, 25) if eyes == 'wide' else (16, 19)
            pr = 5 if eyes == 'wide' else 6.5
            ellipse(cv, ex_, ey_, rx, ry, (250, 248, 242), 255, INKC, 4)
            px_, py_ = ex_ + look[0] * 10, ey_ + look[1] * 10
            circle(cv, px_, py_, pr, INKC, 255, None)
            circle(cv, px_ + 2, py_ - 2, 2.1, (255, 255, 255), 255, None)
    if shock or eyes == 'wide':
        for sgn in (-1, 1):
            stroke(cv, [(sgn * 78, -64), (sgn * 94, -84)], INKC, 6)
            stroke(cv, [(sgn * 86, -44), (sgn * 110, -50)], INKC, 6)
    # nose dots
    circle(cv, -8, 16, 5, body_sh, 255, None); circle(cv, 10, 16, 5, body_sh, 255, None)

    # mouth
    my = 26
    if mouth == 'cackle':
        cw = 50 + 4 * math.sin(t * 16)
        g = skia.Path(); g.moveTo(-cw, my - 2); g.quadTo(0, my + 26, cw, my - 2)
        g.quadTo(cw * .82, my + 62, 0, my + 64); g.quadTo(-cw * .82, my + 62, -cw, my - 2); g.close()
        path_fill(cv, g, (118, 28, 32), 255, INKC, 5)
        tt = skia.Path(); tt.addOval(skia.Rect.MakeXYWH(-24, my + 32 + 3 * math.sin(t * 18), 48, 28))
        path_fill(cv, tt, (228, 108, 118), 255, INKC, 3)
        for k in range(-3, 4):
            rrect(cv, k * 13 - 6, my + 2, 12, 13, 4, (250, 246, 238), 255, INKC, 3)
    elif mouth == 'flat':
        stroke(cv, [(-22, my + 18), (22, my + 18)], INKC, 5)
    elif mouth == 'pout':
        curve_stroke(cv, (-22, my + 26), (0, my + 10), (22, my + 26), INKC, 6)
        stroke(cv, [(-11, my + 32), (-9, my + 40)], (250, 246, 238), 4)
        stroke(cv, [(11, my + 32), (13, my + 40)], (250, 246, 238), 4)
    elif mouth == 'sad':
        curve_stroke(cv, (-26, my + 30), (0, my + 6), (26, my + 30), INKC, 6)
    elif mouth == 'smirk':
        curve_stroke(cv, (-32, my + 18), (6, my + 42), (40, my + 4), INKC, 6)
        stroke(cv, [(16, my + 22), (20, my + 34)], (250, 246, 238), 4)
        circle(cv, 38, my + 2, 5, body_sh, 255, None)
    elif mouth == 'oh':
        ellipse(cv, 0, my + 20, 15, 19, (112, 28, 32), 255, INKC, 4)
    else:
        grin_w = 46 + 6 * math.sin(t * 5.2)
        if mouth == 'tongue':
            grin_w = 44
        grin = skia.Path(); grin.moveTo(-grin_w, my - 2); grin.quadTo(0, my + 40, grin_w, my - 2); grin.quadTo(0, my + 14, -grin_w, my - 2); grin.close()
        path_fill(cv, grin, (250, 246, 238), 255, INKC, 4)
        for k in (-2, -1, 0, 1):
            stroke(cv, [(k * 20, my + 4), (k * 20 + (6 if k % 2 else -4), my + 22)], INKC, 3.5)
        ellipse(cv, 14, my + 26, 12, 6, (220, 120, 120), 200, None)
        if mouth == 'tongue':
            tg = skia.Path(); tg.moveTo(-16, my + 22); tg.quadTo(-14, my + 66 + 4 * math.sin(t * 14), 4, my + 60); tg.quadTo(18, my + 54, 12, my + 22); tg.close()
            path_fill(cv, tg, (232, 110, 122), 255, INKC, 4)
            stroke(cv, [(0, my + 28), (2, my + 52)], (186, 70, 84), 3)
    cv.restore()  # head

    # ---- steam from the ears (angry / foiled)
    if steam > 0.02:
        for sgn in (-1, 1):
            for k in range(2):
                ph = ((t * 1.9) + k * .5 + (0.0 if sgn < 0 else .25)) % 1.0
                px = sgn * (92 + 26 * ph + 6 * math.sin(ph * 12))
                py = -262 - 8 - 58 * ph
                rr = (13 + 9 * ph) * (0.8 + 0.2 * math.sin(ph * 20))
                circle(cv, px, py, rr, (244, 240, 232), int(220 * steam * (1 - ph)), (150, 140, 128), 3)

    if sweat:
        for k in range(2):
            ph = (t * 1.6 + k * .5) % 1.0
            sx_, sy_ = 84 + 22 * k, -300 - 20 * k + 40 * ph
            path_fill(cv, poly([(sx_, sy_ - 13), (sx_ + 9, sy_ + 4), (sx_, sy_ + 10), (sx_ - 9, sy_ + 4)]), (150, 200, 232), int(240 * (1 - ph * .4)), INKC, 3)
    cv.restore()


# ============================================================ generic vertical helpers
def header_bug(cv, t):
    draw_tracked(cv, "DARK HISTORY MYSTERIES", ELITE, 25, 540, 86, GOLD_LT, 185, 5.0, "center")


def edge_shades(cv, up=170, down=260):
    sh = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, up)], [C((4, 5, 9), 150), C((4, 5, 9), 0)])
    cv.drawRect(skia.Rect.MakeXYWH(0, 0, W, up), skia.Paint(Shader=sh))
    sh = skia.GradientShader.MakeLinear([skia.Point(0, H - down), skia.Point(0, H)], [C((4, 5, 9), 0), C((4, 5, 9), down)])
    cv.drawRect(skia.Rect.MakeXYWH(0, H - down, W, down), skia.Paint(Shader=sh))


def rays(cv, cx, cy, t, n=24, col=GOLD_LT, a=24, spread=2.2, spd=0.10):
    cv.save(); cv.translate(cx, cy)
    for i in range(n):
        ang = i * 2 * math.pi / n + t * spd
        w = 0.06
        pth = skia.Path(); pth.moveTo(0, 0)
        pth.lineTo(math.cos(ang - w) * spread * 1000, math.sin(ang - w) * spread * 1000)
        pth.lineTo(math.cos(ang + w) * spread * 1000, math.sin(ang + w) * spread * 1000)
        pth.close()
        cv.drawPath(pth, P_fill(col, a))
    cv.restore()


def sparkle_field(cv, t, n=22, y0=0, y1=H, seed=7, col=GOLD_LT, a0=150):
    rng = random.Random(seed)
    for k in range(n):
        px = rng.uniform(30, W - 30)
        py = y0 + (rng.uniform(0, y1 - y0) + t * (10 + (k % 4) * 6)) % max(1, (y1 - y0))
        tw = 0.5 + 0.5 * math.sin(t * (2.2 + (k % 3) * 0.7) + k * 1.7)
        star4(cv, px, py, 7 + (k % 3) * 4, col if k % 3 else CREAM, int(a0 * (0.35 + 0.65 * tw)), k * 0.6 + t * 0.3)


def dizzy_ring(cv, cx, cy, t, r=84, n=4, a=255, col=GOLD_LT, s=1.0):
    for k in range(n):
        aa = t * 6.5 + k * 2 * math.pi / n
        sx = cx + math.cos(aa) * r * s
        sy = cy + math.sin(aa) * r * 0.30 * s
        depth = 0.75 + 0.25 * math.sin(aa)
        star4(cv, sx, sy, (15 + 4 * depth) * s, col if k % 2 == 0 else CREAM, int(a * depth), rot=aa * 1.4)


def impact_star(cv, cx, cy, t, t0, r=170, col=GOLD_LT, dur=0.32, n=14, seed=0, outline=INKC):
    p = (t - t0) / dur
    if p < 0 or p > 1:
        return
    sc = eob(clamp01(p * 2.4), 2.6) if p < 0.42 else 1.0
    al = int(255 * (1 - clamp01((p - 0.55) / 0.45)))
    pts = []
    for i in range(n * 2):
        rr = (r if i % 2 == 0 else r * 0.48) * (0.86 + 0.14 * (((i * 7 + seed) % 5) / 5.0))
        a = i * math.pi / n + 0.16
        pts.append((cx + math.cos(a) * rr * sc, cy + math.sin(a) * rr * sc))
    path_fill(cv, poly(pts), col, al, outline, 7)
    circle(cv, cx, cy, r * 0.30 * sc, CREAM, al, None)


def speed_trail(cv, x, y, dx, dy, n=5, spread=46, rgb=(232, 236, 244), a=170, wd=6, ln=1.0):
    """speed streaks behind a mover at (x, y); (dx,dy) = unit travel direction"""
    px, py = -dy, dx
    for i in range(n):
        off = (i - (n - 1) / 2) * spread / max(1, n - 1)
        L = (90 + (i % 3) * 46) * ln
        curve_stroke(cv, (x + px * off, y + py * off),
                     (x - dx * L * 0.5 + px * off * 1.1, y - dy * L * 0.5 + py * off * 1.1),
                     (x - dx * L + px * off, y - dy * L + py * off), rgb, wd, a)


def bubble(cv, cx, cy, text, t, t0, t1, tail=(0, 90), size=58, fname=PLAY_XB, fill=(252, 246, 230),
           fg=INKC, rot=-4.0, pad_x=38, pad_y=24, ow=6.0):
    """Comic speech balloon with a tail pointing to `tail` (relative to centre)."""
    if t < t0 or t > t1:
        return
    p = clamp01((t - t0) / 0.18)
    q = clamp01((t1 - t) / 0.12)
    s = (0.45 + 0.55 * eob(p, 2.4)) * (0.9 + 0.1 * eio(q))
    al = int(255 * min(1.0, q * 3.0))
    f = font(fname, size)
    tw = f.measureText(text)
    w = tw + 2 * pad_x
    h = size * 1.12 + 2 * pad_y
    cv.save(); cv.translate(cx, cy); cv.rotate(rot); cv.scale(s, s)
    tx, ty = tail
    # tail pointing toward speaker
    tpx = max(-w * .34, min(w * .34, tx * 0.28))
    tp = skia.Path(); tp.moveTo(tpx - 30, h / 2 - 10); tp.lineTo(tx, ty); tp.lineTo(tpx + 24, h / 2 - 12); tp.close()
    path_fill(cv, tp, fill, al, INKC, ow)
    r = min(52.0, h / 2.0)
    rrect(cv, -w / 2, -h / 2, w, h, r, fill, al, INKC, ow)
    rrect(cv, -w / 2 + 5, -h / 2 + 5, w - 10, h - 10, max(8, r - 4), fill, al, None)
    draw_text(cv, text, fname, size, 0, size * 0.34, fg, al, "center")
    cv.restore()


# ============================================================ captions (silent-film intertitles)
def _parse_markup(line):
    words = []
    for tok in line.split():
        hi = tok.startswith("*") or tok.endswith("*")
        words.append((tok.replace("*", ""), hi))
    return words


def caption_layout(cab):
    size = cab.get("size", 58)
    f_b = font(PLAY_B, size)
    f_x = font(PLAY_XB, size)
    rows = []
    maxw = 0.0
    for ln in cab["lines"]:
        words = _parse_markup(ln)
        row = []
        x = 0.0
        sp = f_b.measureText(" ")
        for i, (wd, hi) in enumerate(words):
            ww = (f_x if hi else f_b).measureText(wd)
            row.append((wd, hi, ww, x))
            x += ww + (sp if i < len(words) - 1 else 0)
        rows.append((row, x))
        maxw = max(maxw, x)
    return rows, maxw, size


def draw_captions(cv, t, caps):
    active = None
    for cab in caps:
        if cab["t0"] <= t < cab["t1"]:
            active = cab
            break
    if active is None:
        return
    rows, maxw, size = caption_layout(active)
    p = clamp01((t - active["t0"]) / 0.16)
    q = clamp01((active["t1"] - t) / 0.12)
    s = (0.80 + 0.20 * eob(p, 1.9)) * (0.92 + 0.08 * eio(q))
    al = int(255 * min(1.0, q * 3.0))
    row_h = size * 1.16
    n = len(rows)
    pad_x, pad_y = 52, 30
    w = min(1000.0, maxw + 2 * pad_x)
    h = row_h * n + 2 * pad_y
    cx = 540.0
    cy = 1628.0 + (1 - eio(p)) * 18
    age = t - active["t0"]
    rot = -1.1 + math.sin(age * 17) * 1.8 * math.exp(-age * 9) if p >= 1 else -1.1
    seed = 31 + (int(active["t0"] * 7) % 5)
    # shadow then cream intertitle card
    draw_torn_panel(cv, cx + 8, cy + 12, w, h, rot, seed=seed, scale=s, fill=(244, 234, 208),
                    fill2=(222, 206, 170), alpha=al, shadow=False, amp=5.5, outline=INKC, ow=5.0)
    draw_torn_panel(cv, cx, cy, w, h, rot, seed=seed, scale=s, fill=(244, 234, 208),
                    fill2=(222, 206, 170), alpha=al, shadow=False, amp=5.5, outline=INKC, ow=5.5)
    if al > 200:
        draw_tape(cv, cx - w * .40 * s, cy - h * .46 * s, -17, 116 * s, 30 * s, 160)
    cv.save(); cv.translate(cx, cy); cv.rotate(rot); cv.scale(s, s)
    y0 = -(n - 1) * row_h / 2 + size * 0.36
    f_b = font(PLAY_B, size)
    f_x = font(PLAY_XB, size)
    for ri, (row, rw) in enumerate(rows):
        x = -rw / 2.0
        y = y0 + ri * row_h
        for (wd, hi, ww, wx) in row:
            if hi:
                cv.drawString(wd, x + wx, y, f_x, P_fill(RUST, al))
            else:
                cv.drawString(wd, x + wx, y, f_b, P_fill(INK, al))
    cv.restore()


# ============================================================ vertical backdrops
def bg_navy_rays(cv, t, ray_a=26, cy=900):
    grad_rect(cv, 0, 0, W, H, (28, 36, 62), (8, 10, 20))
    glow_ellipse(cv, CX, cy, 640, 640, (255, 200, 120), 36)
    rays(cv, CX, cy, t, 24, GOLD_LT, ray_a)
    glow_ellipse(cv, CX, cy, 340, 340, (255, 214, 150), 26)


def bg_church_v(cv, t, warm=0.0):
    grad_rect(cv, 0, 0, W, H, (60, 74, 102), (30, 38, 62))
    glow_ellipse(cv, 540, 760, 620, 560, (255, 206, 140), 42)
    # brick courses
    rng = random.Random(5)
    for r in range(0, 16):
        y = r * 84 + 30
        stroke(cv, [(0, y), (W, y)], MORTAR, 3, 120)
        off = 0 if r % 2 == 0 else 78
        for c in range(-1, 9):
            x = c * 156 + off
            stroke(cv, [(x, y), (x, y + 84)], MORTAR, 3, 100)
    # blue shadow down the sides
    for (x0, x1) in ((0, 260), (W - 260, W)):
        pass
    # stone plinth
    grad_rect(cv, 0, 980, W, 392, (58, 66, 86), (34, 40, 58))
    stroke(cv, [(0, 980), (W, 980)], (150, 140, 118), 7, 235)
    stroke(cv, [(0, 996), (W, 996)], (24, 28, 42), 5, 220)
    # floor
    grad_rect(cv, 0, FLOOR - 34, W, H - FLOOR + 34, (54, 58, 76), (16, 18, 30))
    stroke(cv, [(0, FLOOR - 34), (W, FLOOR - 34)], (132, 124, 108), 6, 230)


def plaster_band(cv, x, y, w, h, t, seed=4):
    """The fake fresco band the saints slap into."""
    rrect(cv, x + 10, y + 12, w, h, 12, (8, 10, 16), 130, None)
    rrect(cv, x, y, w, h, 12, (196, 184, 158), 255, (150, 118, 74), 10)
    rrect(cv, x + 12, y + 12, w - 24, h - 24, 6, (176, 166, 142), 255, (96, 76, 52), 4)
    rng = random.Random(seed)
    for k in range(26):
        px = x + 20 + rng.uniform(0, w - 60)
        py = y + 20 + rng.uniform(0, h - 60)
        ellipse(cv, px, py, rng.uniform(18, 46), rng.uniform(10, 26), (160, 150, 128), rng.randint(40, 90), None)
    # cracked gold frame corner flourishes
    for sx in (x, x + w):
        circle(cv, sx, y, 9, GOLD, 255, INKC, 3)
        circle(cv, sx, y + h, 9, GOLD, 255, INKC, 3)


def bg_police_v(cv, t):
    grad_rect(cv, 0, 0, W, H, (50, 60, 88), (22, 27, 46))
    rng = random.Random(11)
    for r in range(0, 18):
        y = r * 82 + 20
        stroke(cv, [(0, y), (W, y)], (26, 32, 50), 3, 140)
        off = 0 if r % 2 == 0 else 88
        for c in range(-1, 8):
            x = c * 176 + off
            stroke(cv, [(x, y), (x, y + 82)], (26, 32, 50), 3, 120)
    glow_ellipse(cv, 540, 640, 560, 480, (255, 206, 140), 30)
    # floor
    grad_rect(cv, 0, FLOOR - 30, W, H - FLOOR + 30, (56, 50, 54), (18, 16, 26))
    stroke(cv, [(0, FLOOR - 30), (W, FLOOR - 30)], (140, 126, 108), 6, 230)


def bg_dancehall_v(cv, t):
    grad_rect(cv, 0, 0, W, H, (40, 24, 46), (12, 8, 20))
    # back curtains (maroon) with vertical folds
    for side in (-1, 1):
        x0 = 0 if side < 0 else W - 230
        for k in range(3):
            xx = x0 + k * 76
            grad_rect(cv, xx, 0, 76, 1120, (104, 34, 44) if side < 0 else (104, 34, 44), (58, 16, 26), 255, True)
            stroke(cv, [(xx, 0), (xx, 1120)], (40, 10, 18), 4, 180)
    # valance swag across the top
    sw = skia.Path(); sw.moveTo(0, 0); sw.lineTo(W, 0); sw.lineTo(W, 150)
    for k in range(6):
        x1 = W - k * 180; x0 = x1 - 180
        sw.quadTo((x0 + x1) / 2, 196, x0, 150)
    sw.close(); path_fill(cv, sw, (118, 36, 46), 255, (40, 10, 18), 5)
    # gold fringe dots along the swag
    for k in range(6):
        xr = k * 180 + 90
        circle(cv, xr, 152, 7, GOLD, 230, None)
    glow_ellipse(cv, 540, 660, 420, 380, (255, 196, 120), 26)
    # chequered dance floor in perspective
    hy = 1000.0
    rows = 9
    ys = [hy + (FLOOR - hy) * (i / rows) ** 1.35 for i in range(rows + 1)]
    for r in range(rows):
        y0, y1 = ys[r], ys[r + 1]
        persp0 = 0.42 + 0.58 * (r / rows); persp1 = 0.42 + 0.58 * ((r + 1) / rows)
        ncol = 8
        for c in range(ncol):
            u0 = (c - ncol / 2) / (ncol / 2); u1 = (c + 1 - ncol / 2) / (ncol / 2)
            xa0 = CX + u0 * 560 * persp0; xa1 = CX + u1 * 560 * persp0
            xb0 = CX + u0 * 560 * persp1; xb1 = CX + u1 * 560 * persp1
            col = (226, 214, 190) if (c + r) % 2 == 0 else (54, 40, 62)
            path_fill(cv, poly([(xa0, y0), (xa1, y0), (xb1, y1), (xb0, y1)]), col, 255, (24, 18, 32), 3)


# ============================================================ gag props
def draw_plaque(cv, cx, cy, w, h, rot, sc, big, big_size, big_col, sub, seed=51,
                fill=(26, 20, 34), fill2=(10, 9, 16), border=GOLD):
    if sc <= 0.01:
        return
    draw_torn_panel(cv, cx, cy, w, h, rot, seed, sc, fill, fill2, 255, True, 6.0, border, 7.0, speckle=False)
    cv.save(); cv.translate(cx, cy); cv.rotate(rot); cv.scale(sc, sc)
    out_text(cv, big, PLAY_XB, big_size, 0, 26, big_col, INKC, 12, "center")
    draw_tracked(cv, sub, ELITE, 30, 0, h / 2 - 42, CREAM, 235, 3.6, "center")
    cv.restore()


def draw_bucket(cv, x, y, s=1.0, rot=0.0, a=255, dent=0.0):
    """Galvanised paint bucket, origin at its base centre (bottom of bucket)."""
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    body = poly([(-86, 0), (86, 0), (112, -150), (-112, -150)])
    path_fill(cv, body, (150, 160, 174), a, INKC, 6)
    path_fill(cv, poly([(-52, -6), (-24, -6), (-40, -144), (-72, -144)]), (206, 214, 222), int(a * .75), None)
    ellipse(cv, 0, -150, 112, 26, (184, 192, 204), a, INKC, 6)
    ellipse(cv, 0, -150, 82, 15, (108, 116, 130), a, INKC, 4)
    # white paint drip over the rim
    if dent > 0:
        pth = skia.Path(); pth.moveTo(36, -166); pth.quadTo(52, -120, 44, -96 + dent * 40)
        pth.quadTo(30, -104, 26, -162); pth.close()
        path_fill(cv, pth, (236, 232, 218), a, None)
    # handle
    hp = skia.Path(); hp.moveTo(-104, -18); hp.quadTo(0, 54, 104, -18)
    p = P_fill(INKC, a); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(7); p.setStrokeCap(skia.Paint.kRound_Cap)
    cv.drawPath(hp, p)
    cv.restore()


def draw_turkey(cv, x, y, s=1.0, t=0.0, flip=1, run=0.0, gobble=0.0, a=255):
    """Toon turkey, origin at feet. flip=1 faces right."""
    cv.save(); cv.translate(x, y); cv.scale(s * flip, s)
    bob = math.sin((run if run else t) * 18) * 6 * (1.0 if run else 0.3)
    cv.translate(0, bob)
    # legs
    for k, ph in ((-1, 0.0), (1, 1.6)):
        sw = math.sin(run * 20 + ph) * 26 if run else 0
        curve_stroke(cv, (k * 20, -70), (k * 26 + sw * .5, -34), (k * 22 + sw, 0), INKC, 8)
        curve_stroke(cv, (k * 22 + sw, 0), (k * 22 + sw + 18, 2), (k * 22 + sw + 26, 0), INKC, 6)
    # fan tail
    for i, ang in enumerate((-50, -28, -6, 16, 38)):
        cv.save(); cv.translate(-48, -118); cv.rotate(ang + 8 * math.sin(t * 14 + i))
        path_fill(cv, poly([(0, 0), (36, -140), (112, -122), (70, -14)]), (150, 86, 44) if i % 2 == 0 else (176, 104, 52), a, INKC, 5)
        ellipse(cv, 72, -88, 12, 30, (226, 160, 88), int(a * .8), None)
        cv.restore()
    # body
    ellipse(cv, 0, -110, 86, 70, (128, 76, 46), a, INKC, 6)
    ellipse(cv, 6, -100, 60, 46, (154, 94, 56), a, None)
    # wing
    ellipse(cv, 6, -106, 46, 34, (112, 66, 40), a, INKC, 5)
    # neck & head
    curve_stroke(cv, (52, -128), (92, -196), (100, -246), INKC, 26)
    curve_stroke(cv, (52, -128), (92, -196), (100, -246), (168, 104, 60), 20)
    circle(cv, 102, -252, 34, (168, 104, 60), a, INKC, 6)
    # snood, beak, wattle
    path_fill(cv, poly([(132, -262), (176, -252), (132, -238)]), (232, 170, 60), a, INKC, 5)
    ellipse(cv, 150, -222 + 4 * math.sin(t * 30), 10, 18, (200, 50, 44), a, INKC, 4)
    curve_stroke(cv, (112, -278), (124, -296), (102, -302), (200, 50, 44), 9)
    # eye
    ellipse(cv, 112, -264, 11, 13, (250, 248, 240), a, INKC, 4)
    circle(cv, 115, -264, 5.2, INKC, a, None)
    stroke(cv, [(98, -286), (128, -278)], INKC, 6)   # angry gobble brow
    # gobble wobble (wattle stretch)
    if gobble > 0:
        ellipse(cv, 152, -212, 12, 20 + 16 * gobble, (210, 54, 46), a, INKC, 4)
    cv.restore()


def draw_tube(cv, x, y, s=1.0, rot=0.0, label="LEAD", a=255):
    """Toon paint tube, origin at centre, pointing right."""
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    body = poly([(-90, -34), (64, -42), (70, 42), (-90, 34)])
    path_fill(cv, body, (196, 62, 46), a, INKC, 6)
    path_fill(cv, poly([(-78, -20), (54, -28), (56, -8), (-78, -8)]), (240, 226, 190), a, INKC, 3)
    draw_tracked(cv, label, PLAY_XB, 22, -12, 4, INKC, a, 1.5, "center")
    # crimped end + cap
    rrect(cv, -116, -26, 30, 52, 4, (150, 158, 170), a, INKC, 5)
    rrect(cv, 58, -30, 34, 60, 8, (232, 192, 90), a, INKC, 5)
    # white blob at the nozzle
    ellipse(cv, 100, 0, 24, 20, (244, 240, 228), a, INKC, 4)
    cv.restore()


def draw_gavel(cv, x, y, ang=0.0, s=1.0, a=255):
    """Gavel with head centre at (x, y)."""
    cv.save(); cv.translate(x, y); cv.rotate(ang); cv.scale(s, s)
    rrect(cv, -18, -6, 190, 14, 6, (150, 104, 58), a, INKC, 5)       # handle
    rrect(cv, -78, -34, 92, 68, 16, (124, 78, 44), a, INKC, 6)      # head
    rrect(cv, -78, -34, 20, 68, 9, (196, 150, 92), a, INKC, 5)
    rrect(cv, -8, -34, 22, 68, 9, (196, 150, 92), a, INKC, 5)
    cv.restore()


def draw_truncheon(cv, x, y, ang=0.0, s=1.0, a=255, spin_blur=0.0):
    cv.save(); cv.translate(x, y); cv.rotate(ang); cv.scale(s, s)
    if spin_blur > 0.02:
        cv.drawOval(skia.Rect.MakeXYWH(-140, -26, 280, 52), P_fill((232, 222, 198), int(70 * spin_blur)))
        cv.drawOval(skia.Rect.MakeXYWH(-120, -14, 240, 28), P_fill((244, 236, 214), int(60 * spin_blur)))
    rrect(cv, -22, -9, 140, 18, 8, (92, 60, 38), a, INKC, 5)         # handle
    rrect(cv, 96, -20, 110, 40, 16, (150, 100, 56), a, INKC, 6)      # club head
    rrect(cv, 116, -20, 14, 40, 4, (204, 160, 96), a, None)
    cv.restore()


def draw_stamp_fx(cv, x, y, s=1.0, text="FAKE!", col=(196, 52, 44), rot=-12.0, a=255, fsize=64,
                  bw=336, bh=132, fname=None):
    """Rubber-stamp ring + text, centred."""
    if a <= 0 or s <= 0.01:
        return
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    hw, hh = bw / 2.0, bh / 2.0
    p1 = skia.Paint(AntiAlias=True, Color=C(col, a)); p1.setStyle(skia.Paint.kStroke_Style); p1.setStrokeWidth(8)
    cv.drawRoundRect(skia.Rect.MakeXYWH(-hw, -hh, bw, bh), 20, 20, p1)
    p2 = skia.Paint(AntiAlias=True, Color=C(col, int(a * .75))); p2.setStyle(skia.Paint.kStroke_Style); p2.setStrokeWidth(3)
    cv.drawRoundRect(skia.Rect.MakeXYWH(-hw + 14, -hh + 14, bw - 28, bh - 28), 14, 14, p2)
    draw_text(cv, text, fname or BANGERS, fsize, 0, fsize * 0.36, col, a, "center")
    cv.restore()


def shake_offset(t, shakes):
    dx = dy = 0.0
    for (t0, amp) in shakes:
        dt = t - t0
        if 0 <= dt < 0.45:
            e = amp * math.exp(-dt * 11.0)
            dx += e * math.sin(dt * 74.0 + 1.3)
            dy += e * math.cos(dt * 61.0 + 0.4) * 0.9
    return dx, dy


def spring_squash(t, t0, amp=0.35, freq=16.0, dec=6.5):
    """damped springy squash value: 1 - amp*cos(...)*exp(...)"""
    dt = t - t0
    if dt < 0:
        return 1.0
    return 1.0 - amp * math.cos(dt * freq) * math.exp(-dt * dec)
