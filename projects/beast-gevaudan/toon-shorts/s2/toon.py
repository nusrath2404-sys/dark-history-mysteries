#!/usr/bin/env python3
"""Landscape 1920x1080 toon kit for 'The Miracle That Was Three Years Old' (DHM sample).

Rubber-hose people, gothic fresco props, church / fire / police / courtroom stages,
and the channel's red devil (from base_rig). Everything is deterministic f(t).
"""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import skia
from base_rig import *  # noqa
import base_rig as _R
_R.W, _R.H = 1920, 1080

W, H, FPS = 1920, 1080, 24
FLOOR = 930
CX = 960

# palette extensions
NAVY = (24, 32, 52); NAVY_DK = (14, 20, 36); NAVY_LT = (42, 58, 86)
GOTH_BLUE = (43, 74, 112); GOTH_BLUE_DK = (28, 50, 82)
PLASTER = (206, 194, 168); PLASTER_DK = (172, 156, 128); PLASTER_LT = (232, 222, 198)
HALO = (232, 178, 74); HALO_LT = (250, 218, 130)
SAINT_RED = (146, 58, 44); SAINT_GREEN = (58, 108, 84); SAINT_GOLD = (196, 144, 52)
SAINT_PURPLE = (98, 60, 112); SAINT_TEAL = (40, 104, 110)
SMOKE = (78, 80, 96)


# ============================================================ text / panels
def out_text(cv, text, fname, size, x, y, fill, outline=INKC, ow=7, align="center", a=255):
    f = font(fname, size)
    w = f.measureText(text)
    if align == "center":
        x -= w / 2
    elif align == "right":
        x -= w
    p = skia.Paint(AntiAlias=True, Color=C(outline, a)); p.setStyle(skia.Paint.kStroke_Style)
    p.setStrokeWidth(ow); p.setStrokeJoin(skia.Paint.kRound_Join)
    cv.drawString(text, x, y, f, p)
    cv.drawString(text, x, y, f, P_fill(fill, a))
    return w


def panel_text(cv, lines, cx, cy, w, h, rot=0.0, seed=1, scale=1.0, alpha=255,
               fill=PAGE, fill2=PAGE_DK, line_specs=None, tape=True, amp=6.0, outline=INKC, ow=4.5):
    """Torn paper panel with centred text lines: list of (text, fname, size, rgb, dy[, track])."""
    if scale <= 0.01 or alpha <= 0:
        return
    draw_torn_panel(cv, cx, cy, w, h, rot, seed, scale, fill, fill2, alpha, True, amp, outline, ow)
    if tape:
        draw_tape(cv, cx + w * .36 * scale, cy - h * .44 * scale, 16, 118 * scale, 30 * scale, int(150 * alpha / 255))
        draw_tape(cv, cx - w * .38 * scale, cy + h * .42 * scale, -14, 110 * scale, 28 * scale, int(120 * alpha / 255))
    cv.save(); cv.translate(cx, cy); cv.rotate(rot); cv.scale(scale, scale)
    for spec in (line_specs if line_specs is not None else lines):
        text, fname, size, rgb, dy = spec[:5]
        track = spec[5] if len(spec) > 5 else 0.0
        if fname == BANGERS:
            out_text(cv, text, BANGERS, size, 0, dy, rgb, INKC, 9, "center", alpha)
        elif track:
            draw_tracked(cv, text, fname, size, 0, dy, rgb, alpha, track, "center")
        else:
            draw_text(cv, text, fname, size, 0, dy, rgb, alpha, "center")
    cv.restore()


def timed_panel_text(cv, lines, cx, cy, w, h, rot, seed, t, t0, t1, **kw):
    if t < t0 or t > t1:
        return
    p = clamp01((t - t0) / 0.24)
    q = clamp01((t1 - t) / 0.16)
    s = (0.6 + 0.4 * eob(p, 2.0)) * (0.88 + 0.12 * eio(q))
    al = int(255 * min(1.0, q * 3.0))
    panel_text(cv, lines, cx, cy - 20 * eio(q), w, h, rot, seed, s, al, **kw)


def simple_tag(cv, text, cx, cy, size=44, rot=0.0, t=0.0, t0=0.0, t1=1e9, fg=None, fill=PAGE, fill2=PAGE_DK,
               fname=None, seed=1, pad_x=34, pad_y=16, fsize_mul=1.0):
    if t < t0 or t > t1:
        return
    p = clamp01((t - t0) / 0.22); q = clamp01((t1 - t) / 0.15)
    s = (0.6 + 0.4 * eob(p, 1.9)) * (0.9 + 0.1 * eio(q)); al = int(255 * min(1, q * 3))
    fname = fname or ELITE; fg = fg or INKC
    tw = text_w(text, fname, size) * fsize_mul
    w = tw + 2 * pad_x; h = size * 1.3 + 2 * pad_y
    panel_text(cv, [(text, fname, size, fg, size * 0.34)], cx, cy, w, h, rot, seed, s, al, fill, fill2,
               tape=False)
    # note: panel_text multiplies alpha itself; pass alpha kw is consumed by panel_text


# ============================================================ primitives
def noodle(cv, p0, pc, p1, col, wd, out=INKC, ow=5, a=255):
    curve_stroke(cv, p0, pc, p1, out, wd + 2 * ow, a)
    curve_stroke(cv, p0, pc, p1, col, wd, a)


def glow_ellipse(cv, cx, cy, rx, ry, rgb, a):
    for k in range(7):
        f = 1.0 - k * 0.11
        ellipse(cv, cx, cy, rx * f, ry * f, rgb, int(a * (0.10 + 0.05 * k)), None)


def star4(cv, cx, cy, r, rgb, a=255, rot=0.0, outline=None):
    path_fill(cv, star_path(cx, cy, r, r * .4, 4, rot), rgb, a, outline, 3)


def line_art_flourish(cv, x, y, w, rgb, a=255, wd=3):
    stroke(cv, [(x - w / 2, y), (x - w * .35, y), (x - w * .30, y - 10), (x - w * .25, y), (x + w * .25, y),
                (x + w * .30, y - 10), (x + w * .35, y), (x + w / 2, y)], rgb, wd, a)


# ============================================================ gothic fresco kit
def gothic_arch(cx, cy, w, h):
    p = skia.Path()
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    sh = y0 + h * 0.24
    p.moveTo(x0, y1); p.lineTo(x0, sh)
    p.quadTo(x0 + w * .02, y0 + h * .10, cx, y0)
    p.quadTo(x1 - w * .02, y0 + h * .10, x1, sh)
    p.lineTo(x1, y1); p.close()
    return p


def draw_saint(cv, x, y, s, t, robe=SAINT_RED, robe2=(0, 0, 0), halo=True, beard=False, book=True,
               staff=False, tall_hat=False, halo_a=255, a=255, index=0, sway=1.0, eyes_closed=False, fake=False):
    """Gothic wall saint. (x,y) = feet centre; local height ~ 330*s."""
    if a <= 0 or s <= 0.01:
        return
    sw = math.sin(t * 0.9 + index * 1.3) * 2.0 * sway
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    # halo
    if halo:
        glow(cv, 0, -302, 88, HALO, int(70 * a / 255))
        circle(cv, 0, -302, 64, HALO, int(halo_a * a / 255), (118, 78, 28), 5)
        circle(cv, 0, -302, 54, HALO_LT, int(180 * a / 255), None)
        for k in range(12):
            ang = k * math.pi / 6
            pp = P_fill((150, 98, 30), int(120 * halo_a * a / 255)); pp.setStyle(skia.Paint.kStroke_Style); pp.setStrokeWidth(3)
            cv.drawLine(math.cos(ang) * 42, -302 + math.sin(ang) * 42, math.cos(ang) * 52, -302 + math.sin(ang) * 52, pp)
    # robe body
    robe2 = robe2 if any(robe2) else tuple(max(0, c * .72) for c in robe)
    body = skia.Path()
    body.moveTo(-52 + sw, -238); body.quadTo(-74, -130, -86, -8 + sw * .4)
    body.quadTo(0, 8, 86, -8 - sw * .4); body.quadTo(74, -130, 52 + sw, -238)
    body.quadTo(0, -258, -52 + sw, -238); body.close()
    path_fill(cv, body, robe, a, (60, 38, 24), 6)
    # inner mantle / folds
    mant = skia.Path(); mant.moveTo(-46, -236); mant.quadTo(0, -222, 46, -236)
    mant.quadTo(38, -130, 30, -12); mant.quadTo(0, -4, -30, -12); mant.quadTo(-38, -130, -46, -236); mant.close()
    path_fill(cv, mant, robe2, int(a * .85), None)
    for k in (-1, 0, 1):
        curve_stroke(cv, (k * 22, -160), (k * 26 + sw, -90), (k * 24, -22), (52, 32, 22), 3, int(a * .55))
    # hem band
    curve_stroke(cv, (-84, -20), (0, -8), (84, -20), GOLD, 9, a)
    # stole / gold stripe
    stroke(cv, [(-14, -230), (-14, -24)], GOLD, 11, a)
    stroke(cv, [(14, -230), (14, -24)], GOLD, 11, a)
    for k in range(4):
        circle(cv, 0, -190 + k * 44, 5, (86, 44, 22), int(a * .8), None)
    # sleeves & hands (praying or holding book)
    curve_stroke(cv, (-56, -216), (-88, -156), (-24, -150), robe, 38, a)
    curve_stroke(cv, (56, -216), (88, -156), (24, -150), robe, 38, a)
    curve_stroke(cv, (-56, -216), (-88, -156), (-24, -150), (60, 38, 24), 3)
    curve_stroke(cv, (56, -216), (88, -156), (24, -150), (60, 38, 24), 3)
    ellipse(cv, 0, -144, 26, 16, SKIN, a, (60, 38, 24), 4)
    if book:
        rr = (128, 48, 42) if robe != SAINT_RED else (46, 86, 120)
        rect(cv, -38, -142, 76, 54, rr, a, (60, 38, 24), 5)
        rect(cv, -30, -134, 60, 38, PAGE, a, (60, 38, 24), 3)
        stroke(cv, [(0, -132), (0, -98)], (132, 104, 70), 4, a)
        for k in range(3):
            circle(cv, 22, -124 + k * 8, 2.5, GOLD, a)
    if staff:
        stroke(cv, [(92, -8), (92, -246)], (110, 72, 40), 10, a)
        curve_stroke(cv, (92, -246), (92, -276), (116, -270), (110, 72, 40), 9, a)
        curve_stroke(cv, (116, -270), (134, -264), (118, -248), (110, 72, 40), 9, a)
    # head
    ellipse(cv, 0 + sw * .6, -276, 36, 42, SKIN, a, (60, 38, 24), 5)
    # hair / hood
    hair = skia.Path(); hair.moveTo(-36, -286); hair.quadTo(-34, -324, 0, -322); hair.quadTo(34, -324, 36, -286)
    hair.quadTo(20, -310, 0, -300); hair.quadTo(-20, -310, -36, -286); hair.close()
    path_fill(cv, hair, (94, 60, 36), a, (60, 38, 24), 4)
    if tall_hat:
        path_fill(cv, poly([(-32, -312), (0, -374), (32, -312)]), GOLD, a, (60, 38, 24), 4)
    if beard:
        bd = skia.Path(); bd.moveTo(-26, -264); bd.quadTo(-24, -222, 0, -206); bd.quadTo(24, -222, 26, -264)
        bd.quadTo(0, -252, -26, -264); bd.close()
        path_fill(cv, bd, (232, 224, 208), a, (60, 38, 24), 4)
    # face
    for sgn in (-1, 1):
        if eyes_closed:
            stroke(cv, [(sgn * 18 - 7, -280), (sgn * 18 + 7, -280)], (60, 38, 24), 3, a)
        else:
            ellipse(cv, sgn * 15, -282, 7, 9, (250, 246, 232), a, (60, 38, 24), 2.5)
            circle(cv, sgn * 15 + (1 if fake else 0), -281, 3.2, (60, 38, 24), a, None)
        stroke(cv, [(sgn * 15 - 8, -295), (sgn * 15 + 8, -297)], (60, 38, 24), 3, a)
    stroke(cv, [(-10, -264), (0, -258), (10, -264)], (110, 52, 38), 3.5, a)
    # tiny highlight so new paint looks glossy
    if fake:
        curve_stroke(cv, (-70, -90), (-62, -78), (-52, -76), (255, 244, 206), 5, int(a * .55))
        curve_stroke(cv, (62, -48), (72, -42), (78, -44), (255, 244, 206), 4, int(a * .4))
    cv.restore()


def draw_fresco_panel(cv, cx, cy, w, h, t, mode="glory", frame_col=(150, 118, 74), frame_ow=10, sway=1.0):
    """A pointed gothic fresco field with 3 saints (mode: glory|fake|dull|bare)."""
    outer = gothic_arch(cx, cy, w + 46, h + 40)
    path_fill(cv, outer, (92, 82, 72), 255, INKC, 7)
    path_fill(cv, gothic_arch(cx, cy, w + 20, h + 16), frame_col, 255, (74, 54, 34), 6)
    inner = gothic_arch(cx, cy, w, h)
    if mode == "bare":
        sh = skia.GradientShader.MakeLinear([skia.Point(0, cy - h / 2), skia.Point(0, cy + h / 2)],
                                            [C(PLASTER_LT), C(PLASTER_DK)], None, skia.TileMode.kClamp)
        cv.drawPath(inner, skia.Paint(AntiAlias=True, Shader=sh))
        cv.save(); cv.clipPath(inner, skia.ClipOp.kIntersect, True)
        rng = random.Random(11)
        for i in range(26):
            px = cx + rng.uniform(-w / 2, w / 2); py = cy + rng.uniform(-h / 2, h / 2)
            ww = rng.uniform(40, 150); hh = rng.uniform(20, 70)
            r = rng.uniform(-30, 30)
            cv.save(); cv.translate(px, py); cv.rotate(r)
            rrect(cv, -ww / 2, -hh / 2, ww, hh, 10, (196, 180, 152), 130, (150, 132, 108), 2.5)
            cv.restore()
        # ghostly chalk outlines of the old saints
        for k, ox in enumerate((-w * .28, 0, w * .28)):
            cv.save(); cv.translate(cx + ox, cy + h / 2 - 34)
            pp = P_fill((126, 110, 88), 90); pp.setStyle(skia.Paint.kStroke_Style); pp.setStrokeWidth(3)
            pp.setPathEffect(skia.DashPathEffect.Make([12, 9], 0))
            ppath = skia.Path(); ppath.moveTo(-42, 0); ppath.lineTo(-28, -190); ppath.lineTo(28, -190); ppath.lineTo(42, 0); ppath.close()
            cv.drawPath(ppath, pp)
            cv.drawCircle(0, -216, 30, pp)
            cv.restore()
        cv.restore()
        # wall scars/cracks
        stroke(cv, [(cx - w * .22, cy - h * .30), (cx - w * .10, cy - h * .12), (cx - w * .16, cy + h * .05)], (130, 116, 92), 4, 170)
        stroke(cv, [(cx + w * .26, cy - h * .05), (cx + w * .16, cy + h * .12), (cx + w * .22, cy + h * .28)], (130, 116, 92), 3.5, 160)
        return inner
    # painted field
    if mode == "dull":
        top, bot = (108, 112, 110), (74, 80, 82)
    else:
        top, bot = (54, 92, 128), (31, 60, 92)
    sh = skia.GradientShader.MakeLinear([skia.Point(0, cy - h / 2), skia.Point(0, cy + h / 2)], [C(top), C(bot)], None, skia.TileMode.kClamp)
    cv.drawPath(inner, skia.Paint(AntiAlias=True, Shader=sh))
    cv.save(); cv.clipPath(inner, skia.ClipOp.kIntersect, True)
    # gold star field
    rng = random.Random(7)
    sa = 150 if mode != "dull" else 60
    for i in range(34):
        sx = cx + rng.uniform(-w * .46, w * .46); sy = cy + rng.uniform(-h * .44, h * .42)
        star4(cv, sx, sy, rng.uniform(4, 9), HALO_LT, sa, 0.2)
    # decorative gold borders inside arch
    cv.drawPath(gothic_arch(cx, cy, w - 24, h - 22), _stroke_paint(GOLD, 5, 190))
    # floor strip
    rect(cv, cx - w / 2, cy + h / 2 - 46, w, 60, (62, 78, 84), 230, None)
    stroke(cv, [(cx - w / 2, cy + h / 2 - 46), (cx + w / 2, cy + h / 2 - 46)], GOLD, 4, 170)
    # three saints
    robes = [(SAINT_RED, (98, 38, 32)), (SAINT_GREEN, (34, 74, 58)), (SAINT_PURPLE, (70, 40, 86))]
    base_y = cy + h / 2 - 36
    ss = h / 420.0
    for k, ox in enumerate((-w * .285, 0, w * .285)):
        dim = 1.0 if mode != "dull" else 0.72
        draw_saint(cv, cx + ox, base_y, ss * (1.02 if k == 1 else 0.94), t,
                   robe=tuple(int(c * dim) for c in robes[k][0]), robe2=tuple(int(c * dim) for c in robes[k][1]),
                   beard=(k != 1), book=(k != 1), staff=(k == 1), halo_a=(220 if mode != "dull" else 140),
                   index=k, sway=sway, fake=(mode == "fake"))
    # painted gold ornament at arch top
    star4(cv, cx, cy - h / 2 + h * .16, 24, HALO_LT, 230, .0, (110, 76, 28))
    cv.restore()
    path_stroke(cv, inner, (70, 48, 30), 6, 255)
    return inner


def _stroke_paint(rgb, wd, a=255):
    p = P_fill(rgb, a); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(wd); p.setStrokeJoin(skia.Paint.kRound_Join); return p


def path_stroke(cv, path, rgb, wd, a=255):
    cv.drawPath(path, _stroke_paint(rgb, wd, a))


def draw_plaster_cover(cv, cx, cy, w, h, p, t):
    """Scorched whitewash covering the fresco; p = fraction still covered from the left (0..1)."""
    if p <= 0.01:
        return
    arch = gothic_arch(cx, cy, w, h)
    cv.save(); cv.clipPath(arch, skia.ClipOp.kIntersect, True)
    x_edge = cx - w / 2 + w * p
    edge = skia.Path()
    edge.moveTo(cx - w / 2 - 10, cy - h / 2 - 10)
    n = 14
    for i in range(n + 1):
        yy = cy - h / 2 + h * i / n
        xx = x_edge + 24 * math.sin(i * 1.7 + t * 0.8) + 16 * math.sin(i * 3.1)
        edge.lineTo(xx, yy)
    edge.lineTo(cx - w / 2 - 10, cy + h / 2 + 10); edge.close()
    sh = skia.GradientShader.MakeLinear([skia.Point(0, cy - h / 2), skia.Point(0, cy + h / 2)],
                                        [C((226, 216, 196)), C((188, 174, 150))], None, skia.TileMode.kClamp)
    cv.drawPath(edge, skia.Paint(AntiAlias=True, Shader=sh))
    # soot & cracks
    rng = random.Random(5)
    for i in range(18):
        px = cx - w / 2 + rng.uniform(0, max(10, w * p)); py = cy + rng.uniform(-h * .45, h * .45)
        ellipse(cv, px, py, rng.uniform(18, 60), rng.uniform(10, 30), (70, 62, 56), rng.randint(25, 70), None)
    for i in range(7):
        px = cx - w / 2 + rng.uniform(0, max(10, w * p)); py = cy + rng.uniform(-h * .38, h * .36)
        stroke(cv, [(px, py), (px + 26, py + 38), (px + 8, py + 86)], (126, 114, 96), 4, 150)
    # glowing peeled edge
    glow_col = (255, 190, 90)
    stroke(cv, [(x_edge + 24 * math.sin(i * 1.7 + t * 0.8) + 16 * math.sin(i * 3.1),
                 cy - h / 2 + h * i / n) for i in range(n + 1)], glow_col, 16, 90)
    stroke(cv, [(x_edge + 24 * math.sin(i * 1.7 + t * 0.8) + 16 * math.sin(i * 3.1),
                 cy - h / 2 + h * i / n) for i in range(n + 1)], (255, 232, 180), 6, 220)
    cv.restore()


# ============================================================ flames / smoke / stage
def flame_shape(cv, x, y, s, t, seed=0.0, cols=((214, 64, 34), (242, 136, 40), (255, 220, 120)), a=255):
    """Stylised cartoon flame rooted at (x,y), height ~ 150*s."""
    for layer, (col, k) in enumerate(zip(cols, (1.0, .72, .44))):
        w = 60 * s * k
        h = 160 * s * k * (1 + 0.14 * math.sin(t * 9 + seed + layer))
        wob = math.sin(t * 7.0 + seed * 1.7 + layer) * 16 * s * k
        wob2 = math.cos(t * 5.3 + seed * 2.1 + layer) * 12 * s * k
        p = skia.Path()
        p.moveTo(x - w, y)
        p.quadTo(x - w * 1.25, y - h * .42, x - w * .25 + wob, y - h * .68)
        p.quadTo(x - w * .55 + wob2, y - h * .88, x + wob2, y - h)
        p.quadTo(x + w * .42 + wob, y - h * .80, x + w * .24 + wob, y - h * .60)
        p.quadTo(x + w * 1.15, y - h * .36, x + w, y)
        p.quadTo(x, y + 14 * s, x - w, y); p.close()
        path_fill(cv, p, col, a, (116, 34, 22) if layer == 0 else None, 4 * s)


def smoke_puffs(cv, t, x0, y0, n=8, spread=260, rise=240, s=1.0, seed=0, col=(70, 70, 84), a=110):
    rng = random.Random(seed)
    for i in range(n):
        ph = (t * 0.10 + rng.random()) % 1.0
        px = x0 + (rng.random() - .5) * spread * (1 + ph * 0.8)
        py = y0 - ph * rise
        rr = (34 + 60 * rng.random()) * s * (0.6 + ph * 1.2)
        circle(cv, px, py, rr, col, int(a * (1 - ph) * 0.8), None)


def draw_plane(cv, x, y, s, t, flip=1, col=(18, 20, 30)):
    cv.save(); cv.translate(x, y); cv.scale(s * flip, s)
    body = skia.Path(); body.moveTo(-90, 0); body.quadTo(-60, -16, 70, -8); body.quadTo(110, -2, 120, 6)
    body.quadTo(60, 8, -60, 12); body.close(); path_fill(cv, body, col, 255, None)
    path_fill(cv, poly([(-24, -6), (18, -6), (2, -52), (-14, -52)]), col, 255, None)
    path_fill(cv, poly([(-30, 6), (22, 6), (0, 46), (-16, 46)]), col, 255, None)
    path_fill(cv, poly([(54, -4), (78, -34), (86, -32), (72, -4)]), col, 255, None)
    path_fill(cv, poly([(58, 4), (80, 26), (86, 24), (72, 4)]), col, 255, None)
    cv.restore()


def draw_bomb(cv, x, y, s, rot=0.0, col=(26, 28, 38)):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    body = skia.Path(); body.moveTo(0, -42); body.quadTo(22, -10, 16, 26); body.quadTo(0, 44, -16, 26); body.quadTo(-22, -10, 0, -42); body.close()
    path_fill(cv, body, col, 255, None)
    path_fill(cv, poly([(-12, 26), (-26, 46), (-14, 42), (-6, 48), (0, 34)]), col, 255, None)
    path_fill(cv, poly([(12, 26), (26, 46), (14, 42), (6, 48), (0, 34)]), col, 255, None)
    cv.restore()


def fireworks(cv, x, y, t, t0, col=GOLD_LT, r=160, n=16):
    p = (t - t0) / 1.1
    if p <= 0 or p >= 1:
        return
    for i in range(n):
        ang = i * 2 * math.pi / n + 0.2
        rr = r * (0.3 + 0.7 * eob(p, 1.5))
        px = x + math.cos(ang) * rr; py = y + math.sin(ang) * rr + 60 * p * p
        circle(cv, px, py, 6 * (1 - p) + 2, col, int(255 * (1 - p)), None)


def draw_crowd(cv, t, base_y, x0, x1, n, s=0.62, seed=0, excite=0.0, flip_mix=True, kinds=None):
    rng = random.Random(seed)
    kinds = kinds or ["town_a", "town_b", "town_c", "town_d"]
    items = []
    for i in range(n):
        fx = x0 + (x1 - x0) * (i + 0.5) / n + rng.uniform(-20, 20)
        dy = rng.uniform(-14, 18)
        items.append((fx, dy, kinds[i % len(kinds)], rng.uniform(0, 6.28), rng.choice([-1, 1]) if flip_mix else 1, rng.uniform(.92, 1.08)))
    for fx, dy, kind, ph, flip, sc in items:
        bob = abs(math.sin(t * (3.2 + excite * 4) + ph)) * (10 + 30 * excite) + math.sin(t * 1.4 + ph) * 3
        # simple head-and-shoulders townsperson (lots of them)
        cv.save(); cv.translate(fx, base_y + dy); cv.scale(s * sc * flip, s * sc)
        pal = _KIND_PAL[kind]
        body = skia.Path(); body.moveTo(-96, 80); body.quadTo(-84, -10 - bob, 0, -18 - bob); body.quadTo(84, -10 - bob, 96, 80); body.close()
        path_fill(cv, body, pal["coat"], 255, INKC, 6)
        # collar
        path_fill(cv, poly([(-24, -16 - bob), (0, 14 - bob), (24, -16 - bob)]), pal.get("shirt", CREAM), 255, INKC, 4)
        # head
        hy = -86 - bob
        ellipse(cv, 0, hy, 58, 62, pal["skin"], 255, INKC, 6)
        # hair / hat
        _hat(cv, 0, hy, pal.get("hat", "none"), pal.get("hat_col", (60, 50, 44)), pal.get("hat_col2", (40, 34, 30)), 1.0)
        # face
        for sgn in (-1, 1):
            ellipse(cv, sgn * 22, hy - 4, 11, 13, (250, 246, 232), 255, INKC, 3)
            circle(cv, sgn * 22 + 2, hy - 3, 5, INKC, 255, None)
        ellipse(cv, 4, hy + 18, 17, 13, tuple(max(0, c - 12) for c in pal["skin"]), 255, INKC, 4)
        cv.restore()


def _hat(cv, hx, hy, kind, c1, c2, s, a=255):
    if kind == "beret":
        cv.save(); cv.translate(hx, hy); cv.rotate(-8); ellipse(cv, 0, -46 * s, 72 * s, 24 * s, c1, a, INKC, 5); stroke(cv, [(8 * s, -68 * s), (14 * s, -80 * s)], INKC, 5, a); cv.restore()
    elif kind in ("bowler", "homburg", "cap"):
        ellipse(cv, hx, hy - 46 * s, 76 * s, 16 * s, c2, a, INKC, 5)
        rrect(cv, hx - 48 * s, hy - 98 * s, 96 * s, 56 * s, 22 * s, c1, a, INKC, 5)
        rect(cv, hx - 48 * s, hy - 62 * s, 96 * s, 12 * s, c2, a, None)
    elif kind == "police":
        rrect(cv, hx - 52 * s, hy - 104 * s, 104 * s, 54 * s, 20 * s, c1, a, INKC, 5)
        rect(cv, hx - 52 * s, hy - 66 * s, 104 * s, 14 * s, c2, a, None)
        ellipse(cv, hx, hy - 48 * s, 62 * s, 13 * s, c2, a, INKC, 5)
        star4(cv, hx, hy - 80 * s, 13 * s, GOLD_LT, a, 0, INKC)
    elif kind == "zucchetto":
        cv.save(); cv.translate(hx, hy); ellipse(cv, 0, -48 * s, 44 * s, 15 * s, c1, a, INKC, 5); cv.restore()
    elif kind == "wig":
        for dx, dy, r in ((-54, -26, 32), (54, -26, 32), (-46, 12, 28), (46, 12, 28), (0, -58, 34)):
            circle(cv, hx + dx * s, hy + dy * s, r * s, (240, 236, 224), a, INKC, 5)
    elif kind == "press":
        ellipse(cv, hx, hy - 44 * s, 72 * s, 14 * s, c1, a, INKC, 5)
        rrect(cv, hx - 46 * s, hy - 92 * s, 92 * s, 52 * s, 16 * s, c1, a, INKC, 5)
        rect(cv, hx + 10 * s, hy - 78 * s, 28 * s, 20 * s, (238, 228, 200), a, INKC, 3)
    elif kind == "homburg":
        ellipse(cv, hx, hy - 44 * s, 82 * s, 15 * s, c2, a, INKC, 5)
        rrect(cv, hx - 46 * s, hy - 98 * s, 92 * s, 58 * s, 16 * s, c1, a, INKC, 5)
        rect(cv, hx - 46 * s, hy - 60 * s, 92 * s, 12 * s, c2, a, None)


# ============================================================ the rubber-hose person
_KIND_PAL = {
    "malskat": dict(skin=SKIN, hair=(84, 58, 42), coat=(64, 112, 92), coat2=(44, 84, 68), shirt=(238, 228, 204), tie=None,
                    trousers=(74, 66, 58), shoes=(58, 40, 30), hat="beret", hat_col=(40, 36, 46), hat_col2=(28, 24, 32)),
    "fey": dict(skin=(230, 188, 140), hair=(74, 68, 66), coat=(58, 62, 82), coat2=(38, 42, 60), shirt=(238, 232, 214), tie=(146, 48, 42),
                trousers=(48, 50, 64), shoes=(34, 28, 26), hat="bowler", hat_col=(46, 42, 48), hat_col2=(30, 28, 32)),
    "adenauer": dict(skin=(236, 196, 152), hair=(234, 230, 220), coat=(46, 48, 60), coat2=(28, 30, 40), shirt=(244, 240, 228), tie=(104, 78, 52),
                     trousers=(40, 42, 52), shoes=(30, 24, 22), hat="homburg", hat_col=(40, 40, 48), hat_col2=(24, 24, 30)),
    "officer": dict(skin=(234, 192, 144), hair=(92, 68, 48), coat=(46, 74, 116), coat2=(30, 52, 88), shirt=(206, 220, 232), tie=(32, 36, 48),
                    trousers=(40, 58, 92), shoes=(26, 22, 20), hat="police", hat_col=(44, 70, 112), hat_col2=(24, 40, 72)),
    "lawyer": dict(skin=(230, 188, 140), hair=(60, 52, 48), coat=(50, 50, 58), coat2=(32, 32, 40), shirt=(240, 234, 218), tie=(120, 44, 40),
                   trousers=(44, 44, 52), shoes=(28, 24, 22), hat="none", hat_col=(40, 40, 48), hat_col2=(24, 24, 30)),
    "judge": dict(skin=(234, 192, 144), hair=(232, 228, 218), coat=(44, 40, 48), coat2=(28, 24, 32), shirt=(238, 232, 220), tie=(212, 196, 160),
                  trousers=(34, 30, 38), shoes=(24, 20, 18), hat="wig", hat_col=(240, 236, 224), hat_col2=(210, 204, 190)),
    "church": dict(skin=(234, 192, 144), hair=(190, 186, 178), coat=(104, 52, 104), coat2=(76, 34, 78), shirt=(240, 236, 224), tie=(224, 196, 110),
                   trousers=(46, 38, 56), shoes=(30, 24, 24), hat="zucchetto", hat_col=(158, 46, 54), hat_col2=(112, 32, 38)),
    "town_a": dict(skin=(236, 196, 150), hair=(90, 66, 46), coat=(116, 84, 60), coat2=(88, 60, 42), shirt=(236, 228, 206), tie=(86, 66, 48),
                   trousers=(70, 60, 48), shoes=(40, 30, 24), hat="bowler", hat_col=(86, 64, 46), hat_col2=(58, 42, 30)),
    "town_b": dict(skin=(242, 204, 160), hair=(60, 48, 40), coat=(66, 96, 86), coat2=(46, 72, 64), shirt=(236, 228, 206), tie=(70, 50, 40),
                   trousers=(60, 54, 46), shoes=(40, 30, 24), hat="cap", hat_col=(72, 86, 74), hat_col2=(44, 56, 48)),
    "town_c": dict(skin=(226, 184, 140), hair=(110, 78, 52), coat=(112, 60, 56), coat2=(84, 42, 40), shirt=(238, 230, 210), tie=(60, 46, 38),
                   trousers=(64, 56, 48), shoes=(40, 30, 24), hat="homburg", hat_col=(70, 56, 48), hat_col2=(44, 34, 28)),
    "town_d": dict(skin=(240, 198, 152), hair=(70, 54, 42), coat=(86, 78, 106), coat2=(62, 54, 82), shirt=(236, 228, 206), tie=(96, 66, 46),
                   trousers=(56, 50, 48), shoes=(40, 30, 24), hat="beret", hat_col=(66, 56, 72), hat_col2=(44, 38, 50)),
    "reporter": dict(skin=(234, 194, 146), hair=(74, 58, 44), coat=(108, 86, 60), coat2=(82, 62, 42), shirt=(232, 224, 204), tie=(110, 50, 42),
                     trousers=(66, 56, 46), shoes=(40, 30, 24), hat="press", hat_col=(92, 72, 50), hat_col2=(62, 46, 32)),
}
_KIND_PAL["town_a"]["hat"] = "bowler"
_KIND_PAL["marie"] = dict(skin=(240, 200, 156), hair=(86, 56, 38), coat=(152, 76, 62), coat2=(112, 52, 44),
                          shirt=(238, 228, 206), tie=None, trousers=(112, 74, 58), shoes=(52, 36, 28),
                          hat="none", hat_col=(86, 56, 38), hat_col2=(60, 38, 26))



def _arm(cv, sx, sy, hx, hy, col, bend=1.0, sleeve=26, glove=True, out=INKC, flip=1):
    mx, my = (sx + hx) / 2, (sy + hy) / 2
    dx, dy = hx - sx, hy - sy
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    ex, ey = mx + nx * 26 * bend, my + ny * 26 * bend
    curve_stroke(cv, (sx, sy), (ex, ey), (hx, hy), out, sleeve + 11)
    curve_stroke(cv, (sx, sy), (ex, ey), (hx, hy), col, sleeve)
    if glove:
        circle(cv, hx, hy, 25, (250, 246, 236), 255, out, 5)
        # two finger notches
        dx2, dy2 = dx / L, dy / L
        px, py = -dy2, dx2
        for k in (-1, 1):
            curve_stroke(cv, (hx + dx2 * 6 + px * k * 12, hy + dy2 * 6 + py * k * 12),
                         (hx + dx2 * 20 + px * k * 12, hy + dy2 * 20 + py * k * 12),
                         (hx + dx2 * 24 + px * k * 14, hy + dy2 * 24 + py * k * 14), out, 3.5)
    return ex, ey


def person(cv, x, y, s, t, kind="malskat", flip=1, hl=None, hr=None, look=(0.0, 0.0), mouth="smile", brows=0.0,
           blink=False, lean=0.0, bob=1.0, shadow=True, alpha=255, squash=1.0, head_tilt=0.0, dust=False, sweat=False,
           legs=True, sleeve=26+0j if False else 26, hide_body=False, phase=0.0):
    """Rubber-hose person at floor point (x,y), height ~ 590*s.
    hl/hr: hand targets in local coords; None = relaxed at sides. look: pupils (-1..1)."""
    pal = _KIND_PAL.get(kind)
    if pal is None:
        pal = _KIND_PAL["town_a"]
    if kind not in _KIND_PAL:
        pass
    by = math.sin(t * 2.3 + phase) * 4 * bob if bob else 0.0
    br = math.sin(t * 2.3 + phase) * 2.0 * bob
    if shadow:
        ellipse(cv, x, y + 6, 180 * s, 34 * s, (8, 10, 16), 95, None)
    cv.save(); cv.translate(x, y + by); cv.scale(s * flip * squash, s / squash); cv.rotate(lean)
    if not hide_body:
        # legs
        if legs:
            for sgn in (-1, 1):
                hx, hy = sgn * 42, -216
                fx, fy = sgn * 58, -34
                curve_stroke(cv, (hx, hy), (sgn * 56, -120), (fx, fy), INKC, 42)
                curve_stroke(cv, (hx, hy), (sgn * 56, -120), (fx, fy), pal["trousers"], 30)
            for sgn in (-1, 1):
                ellipse(cv, sgn * 70, -20, 68, 32, pal["shoes"], 255, INKC, 6)
                ellipse(cv, sgn * 78, -28, 30, 10, tuple(min(255, c + 28) for c in pal["shoes"]), 160, None)
        # torso
        torso = skia.Path()
        torso.moveTo(-104, -196); torso.quadTo(-112, -330, -88, -408); torso.quadTo(0, -442, 88, -408)
        torso.quadTo(112, -330, 104, -196); torso.quadTo(0, -170, -104, -196); torso.close()
        path_fill(cv, torso, pal["coat"], alpha, INKC, 7)
        # coat shading left
        shade = skia.Path(); shade.moveTo(-92, -200); shade.quadTo(-102, -320, -82, -402); shade.quadTo(-56, -376, -58, -204); shade.close()
        path_fill(cv, shade, pal["coat2"], int(alpha * .75), None)
        # shirt & tie
        if pal.get("shirt"):
            shirt = poly([(-44, -420), (0, -332), (44, -420)])
            path_fill(cv, shirt, pal["shirt"], alpha, INKC, 4)
            if pal.get("tie"):
                path_fill(cv, poly([(-9, -402), (9, -402), (13, -348), (0, -326), (-13, -348)]), pal["tie"], alpha, INKC, 4)
        # buttons for uniform / smock pocket
        if kind in ("officer", "fey", "adenauer", "lawyer", "judge"):
            for k in range(3):
                circle(cv, 0, -292 + k * 34, 7, GOLD if kind in ("officer", "judge") else pal["coat2"], alpha, INKC, 3)
        if kind == "malskat":
            rrect(cv, -70, -320, 66, 58, 8, pal["coat2"], alpha, INKC, 4)
            stroke(cv, [(-50, -320), (-40, -290)], (230, 210, 120), 7, alpha)
            stroke(cv, [(-64, -320), (-56, -294)], (230, 210, 120), 7, alpha)
        if kind == "church":
            # gold cross on chest
            stroke(cv, [(0, -388), (0, -320)], GOLD_LT, 10, alpha)
            stroke(cv, [(-22, -362), (22, -362)], GOLD_LT, 10, alpha)
            rrect(cv, -86, -424, 172, 30, 12, pal["coat2"], alpha, INKC, 4)
    # arms
    l_sh, r_sh = (-84, -400), (84, -400)
    lh = hl if hl is not None else (-152, -212)
    rh = hr if hr is not None else (152, -212)
    # far arm drawn first if reaching across? keep simple
    _arm(cv, l_sh[0], l_sh[1], lh[0], lh[1], pal["coat"], bend=1.0, sleeve=sleeve)
    _arm(cv, r_sh[0], r_sh[1], rh[0], rh[1], pal["coat"], bend=-1.0, sleeve=sleeve)
    # head
    hy = -490 + br
    cv.save(); cv.translate(0, hy); cv.rotate(head_tilt)
    # neck
    rect(cv, -22, 64, 44, 34, pal["skin"], alpha, INKC, 5)
    # ears
    circle(cv, -72, 6, 18, pal["skin"], alpha, INKC, 5)
    circle(cv, 72, 6, 18, pal["skin"], alpha, INKC, 5)
    # head shape (slightly egg)
    head = skia.Path(); head.addOval(skia.Rect.MakeXYWH(-70, -78, 140, 160))
    path_fill(cv, head, pal["skin"], alpha, INKC, 7)
    # hair behind hat / sideburns
    if pal.get("hat") in ("none", "wig"):
        hair = skia.Path(); hair.moveTo(-68, -30); hair.quadTo(-80, -86, -30, -98); hair.quadTo(0, -106, 34, -96)
        hair.quadTo(78, -84, 68, -30); hair.quadTo(52, -58, 30, -62); hair.quadTo(0, -48, -34, -62); hair.quadTo(-54, -58, -68, -30); hair.close()
        path_fill(cv, hair, pal["hair"], alpha, INKC, 5)
    if kind == "adenauer":
        # jowls / wrinkles
        curve_stroke(cv, (-40, 32), (-32, 48), (-46, 52), (176, 126, 98), 4, alpha)
        curve_stroke(cv, (40, 32), (32, 48), (46, 52), (176, 126, 98), 4, alpha)
    # eyes
    for sgn in (-1, 1):
        ex_, ey_ = sgn * 26, -16
        if blink:
            curve_stroke(cv, (ex_ - 14, ey_), (ex_, ey_ + 6), (ex_ + 14, ey_), INKC, 5, alpha)
        else:
            ellipse(cv, ex_, ey_, 17, 22, (250, 247, 236), alpha, INKC, 4.5)
            px = ex_ + look[0] * 9; py = ey_ + look[1] * 11
            circle(cv, px, py, 7, INKC, alpha, None)
            circle(cv, px + 2, py - 2, 2.3, (255, 255, 255), alpha, None)
        # brows
        if brows > 0:
            stroke(cv, [(ex_ - 16, ey_ - 30), (ex_ + 16, ey_ - 36)], INKC, 6, alpha)
        elif brows < 0:
            stroke(cv, [(ex_ - 16, ey_ - 34), (ex_ + 16, ey_ - 26)], INKC, 6, alpha)
        else:
            stroke(cv, [(ex_ - 15, ey_ - 28), (ex_ + 15, ey_ - 30)], INKC, 5, alpha)
    if kind in ("lawyer",):
        for sgn in (-1, 1):
            cv.drawCircle(sgn * 26, -16, 24, _stroke_paint(INKC, 4, alpha))
        stroke(cv, [(-2, -16), (2, -16)], INKC, 4, alpha)
    # nose
    ellipse(cv, 6, 14, 24, 21, tuple(max(0, c - 10) for c in pal["skin"]), alpha, INKC, 5)
    # cheeks
    circle(cv, -44, 24, 9, (236, 138, 120), int(alpha * .5), None)
    circle(cv, 48, 24, 9, (236, 138, 120), int(alpha * .5), None)
    # moustache
    if kind in ("malskat", "fey", "officer", "adenauer", "town_a", "town_c"):
        mw = 34 if kind not in ("officer", "adenauer") else 26
        mcol = (64, 46, 36) if kind in ("malskat", "fey") else (210, 204, 190)
        if kind == "officer":
            mcol = (84, 62, 44)
        pp = skia.Path(); pp.moveTo(-mw, 36); pp.quadTo(-mw * .4, 26, 0, 34); pp.quadTo(mw * .4, 26, mw, 36)
        pp.quadTo(mw * .5, 48, 0, 42); pp.quadTo(-mw * .5, 48, -mw, 36); pp.close()
        path_fill(cv, pp, mcol, alpha, INKC, 4)
    # mouth
    my = 52
    if mouth == "smile":
        curve_stroke(cv, (-26, my), (0, my + 20), (26, my), INKC, 5.5, alpha)
    elif mouth == "flat":
        stroke(cv, [(-18, my + 6), (18, my + 6)], INKC, 5.5, alpha)
    elif mouth == "frown":
        curve_stroke(cv, (-24, my + 18), (0, my + 2), (24, my + 18), INKC, 5.5, alpha)
    elif mouth == "o":
        ellipse(cv, 0, my + 10, 14, 17, (90, 38, 34), alpha, INKC, 4.5)
    elif mouth == "shock":
        ellipse(cv, 0, my + 12, 26, 30, (90, 38, 34), alpha, INKC, 5)
        ellipse(cv, 0, my + 22, 12, 10, (172, 82, 78), alpha, None)
    elif mouth == "grin":
        g = skia.Path(); g.moveTo(-36, my); g.quadTo(0, my + 38, 36, my); g.close()
        path_fill(cv, g, (250, 244, 230), alpha, INKC, 5)
        stroke(cv, [(-18, my + 6), (-16, my + 17)], INKC, 3, alpha)
        stroke(cv, [(18, my + 6), (16, my + 17)], INKC, 3, alpha)
    elif mouth == "talk":
        ellipse(cv, 0, my + 8, 20, 13, (90, 38, 34), alpha, INKC, 4.5)
    # hat
    _hat(cv, 0, 0, pal.get("hat", "none"), pal.get("hat_col", (60, 50, 44)), pal.get("hat_col2", (40, 34, 30)), 1.0, alpha)
    cv.restore()
    # sweat / dust
    if sweat:
        for k in range(2):
            ph = (t * 1.4 + k * .5) % 1.0
            ellipse(cv, -88 - 12 * k, hy - 40 + 30 * ph, 5, 8, (150, 206, 236), int(220 * (1 - ph)), (40, 70, 96), 2)
    cv.restore()


# ============================================================ props
def draw_palette(cv, x, y, s=1.0, rot=0.0, a=255):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    oval = skia.Path(); oval.addOval(skia.Rect.MakeXYWH(-68, -44, 136, 88))
    path_fill(cv, oval, (198, 146, 86), a, INKC, 5)
    circle(cv, 34, 8, 13, (70, 50, 36), a, INKC, 4)
    for (bx, by, col) in ((-36, -14, SAINT_RED), (-8, -24, SAINT_GOLD), (-32, 12, SAINT_GREEN), (6, 2, GOTH_BLUE), (16, -16, (240, 238, 226))):
        circle(cv, bx, by, 11, col, a, INKC, 3)
    cv.restore()


def draw_brush(cv, x, y, ang=0.0, s=1.0, wet=True, a=255, col=(120, 78, 44)):
    cv.save(); cv.translate(x, y); cv.rotate(ang); cv.scale(s, s)
    rrect(cv, -6, -84, 12, 112, 5, col, a, INKC, 4)
    rrect(cv, -9, -100, 18, 26, 5, (190, 190, 186), a, INKC, 4)
    pth = skia.Path(); pth.moveTo(-11, -98); pth.quadTo(-12, -128, 0, -140); pth.quadTo(12, -128, 11, -98); pth.close()
    path_fill(cv, pth, GOTH_BLUE if wet else (90, 80, 70), a, INKC, 4)
    cv.restore()


def draw_briefcase(cv, x, y, s=1.0, rot=0.0):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    cv.drawCircle(0, -28, 18, _stroke_paint(INKC, 8))
    rrect(cv, -48, -26, 96, 68, 10, (112, 72, 44), 255, INKC, 5)
    rect(cv, -10, -8, 20, 16, GOLD, 255, INKC, 3)
    cv.restore()


def draw_paper(cv, x, y, s=1.0, rot=0.0, text="", fsize=26, fname=None, a=255, fill=PAGE):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    rect(cv, -46, -58, 92, 116, fill, a, INKC, 5)
    for k in range(4):
        stroke(cv, [(-30, -32 + k * 18), (30, -32 + k * 18)], (110, 92, 70), 4, int(a * .8))
    if text:
        draw_text(cv, text, fname or ELITE, fsize, 0, -14, RUST, a, "center")
    cv.restore()


def draw_magnifier(cv, x, y, s=1.0, rot=-20.0, lens=None):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    stroke(cv, [(30, 30), (112, 112)], (96, 58, 36), 24)
    stroke(cv, [(30, 30), (112, 112)], (146, 96, 56), 14)
    circle(cv, 0, 0, 56, (186, 222, 236), 110, INKC, 10)
    cv.drawCircle(0, 0, 56, _stroke_paint((96, 64, 42), 9))
    curve_stroke(cv, (-32, -20), (-18, -36), (0, -38), (255, 255, 255), 7, 200)
    cv.restore()


def qmark(cv, cx, cy, size=110, col=GOLD_LT, rot=0.0, a=255):
    out_text(cv, "?", BANGERS, size, cx, cy + size * .34, col, INKC, 10, "center", a)


# ============================================================ captions, hook, bug
def prepare_lines(cues, end_t):
    out = []
    for seg in cues["segments"]:
        for ln in seg["lines"]:
            out.append(dict(ln, _from=ln["start"] - 0.06, _until=ln["end"] + 0.34))
    for i in range(len(out)):
        if i + 1 < len(out):
            out[i]["_until"] = min(out[i]["_until"], out[i + 1]["_from"] - 0.04)
    out[-1]["_until"] = min(out[-1]["_until"], end_t)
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


def draw_captions(cv, t, lines):
    active = None
    for ln in lines:
        if ln["_from"] <= t < ln["_until"]:
            active = ln; break
    if active is None:
        return
    text = active["text"]
    is_devil = active.get("mood") == "devil"
    fname = ELITE
    size = 38
    max_w = 1520
    rows = wrap_caption(text, fname, size, max_w)
    n = len(rows)
    p = clamp01((t - active["_from"]) / 0.16)
    s = 0.9 + 0.1 * eob(p, 1.9)
    row_h = size * 1.28
    max_rw = max(text_w(" ".join(r), fname, size) for r in rows)
    pad_x, pad_y = 46, 17
    w = min(1700, max_rw + 2 * pad_x); h = row_h * n + 2 * pad_y
    cy = (1024 if n == 1 else (1012 if n == 2 else 1000)) + (1 - eio(p)) * 16
    age = t - active["_from"]
    rot = -0.7 + math.sin(age * 15) * 1.2 * math.exp(-age * 8) if p >= 1 else -0.7
    seed = 41 + (int(active["start"] * 7) % 5)
    if is_devil:
        fill, fill2, outline = (62, 22, 28), (34, 10, 14), GOLD
        draw_torn_panel(cv, 960, cy, w, h, rot, seed, s, fill, fill2, 255, True, 4.5, outline, 4.0, speckle=False)
        cv.save(); cv.translate(960, cy); cv.rotate(rot); cv.scale(s, s)
        for sgn in (-1, 1):
            hx = sgn * (w / 2 - 30)
            hp = skia.Path(); hp.moveTo(hx - sgn * 14, -h / 2 + 10); hp.quadTo(hx + sgn * 4, -h / 2 - 26, hx + sgn * 20, -h / 2 - 4)
            hp.quadTo(hx + sgn * 8, -h / 2 - 6, hx + sgn * 2, -h / 2 + 8); hp.close()
            path_fill(cv, hp, (216, 72, 58), 255, INKC, 4)
        cv.restore()
        base_col, hi_col = CREAM, GOLD_LT
    else:
        fill, fill2, outline = (244, 234, 208), (220, 204, 168), INKC
        draw_torn_panel(cv, 960, cy, w, h, rot, seed, s, fill, fill2, 255, True, 4.5, outline, 4.0)
        base_col, hi_col = INK, RUST
    # word progress
    words = text.split()
    wt = active["words"]
    progress_chars = 0.0
    total_chars = max(1, sum(len(w) + 1 for w in words))
    if wt and len(wt) == len(words):
        ci0 = 0
        for w, info in zip(words, wt):
            if t >= info["s"]:
                f = clamp01((t - info["s"]) / max(.05, info["e"] - info["s"]))
                progress_chars = ci0 + len(w) * f
            else:
                break
            ci0 += len(w) + 1
    else:
        progress_chars = total_chars * clamp01((t - active["start"]) / max(.1, active["end"] - active["start"]))
    cv.save(); cv.translate(960, cy); cv.rotate(rot); cv.scale(s, s)
    y0 = -(n - 1) * row_h / 2 + size * 0.34
    ci = 0
    for ri, row in enumerate(rows):
        row_text = " ".join(row)
        rw = text_w(row_text, fname, size)
        x = -rw / 2
        for wi, word in enumerate(row):
            ww = text_w(word, fname, size)
            frac = clamp01((progress_chars - ci) / max(1, len(word)))
            col = lerp_col(base_col, hi_col, frac)
            # tiny pop for the active word
            act = 0.0
            if frac > 0 and frac < 1:
                act = -3.0 * math.sin(frac * math.pi)
            draw_text(cv, word, fname, size, x, y0 + ri * row_h + act, col, 255, "left")
            x += ww + text_w(" ", fname, size)
            ci += len(word) + 1
    cv.restore()


def lerp_col(c1, c2, p):
    p = clamp01(p)
    return (c1[0] + (c2[0] - c1[0]) * p, c1[1] + (c2[1] - c1[1]) * p, c1[2] + (c2[2] - c1[2]) * p)


def draw_bug(cv, t):
    a = int(210 * clamp01((t - 0.35) / 0.5))
    if a <= 0:
        return
    out_text(cv, "DARK HISTORY MYSTERIES", ELITE, 24, 58, 58, GOLD_LT, (8, 10, 16), 5, "left", a)
    line_art_flourish(cv, 205, 74, 300, GOLD, int(a * .8), 2.5)


def draw_vignette(cv, strength=120):
    sh = skia.GradientShader.MakeRadial(skia.Point(W / 2, H / 2), H * .78,
                                        [C((4, 6, 10), 0), C((4, 6, 10), int(strength * .75))], None, skia.TileMode.kClamp)
    cv.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), skia.Paint(Shader=sh))


def dip_overlay(cv, t, cuts, width=0.075):
    for c in cuts:
        p = abs(t - c) / (width * .5)
        if p < 1.0:
            a = int(255 * (1.0 - p) ** 1.5)
            cv.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), P_fill((6, 7, 12), a))
            # thin gold sliver at the cut
            cv.drawRect(skia.Rect.MakeXYWH(0, H / 2 - 120, W, 240), P_fill(GOLD_LT, int(a * .16)))


def draw_hook(cv, t, t_out):
    if t > t_out + 0.3:
        return
    p = clamp01((t - 0.04) / 0.26)
    q = clamp01((t - t_out) / 0.28)
    s = (0.62 + 0.38 * eob(p, 2.1)) * (1.0 + 0.04 * eio(q))
    al = int(255 * (1 - q))
    cy = 250 - 30 * eio(q)
    rot = -1.2 + 1.0 * math.sin(t * 1.7) + 0.5 * math.sin((t - 0.04) * 15) * math.exp(-(t - 0.04) * 7)
    draw_torn_panel(cv, 960, cy, 1220, 250, rot, 6, s, (24, 20, 32), (10, 9, 16), al, True, 6.5, GOLD, 5.0, speckle=False)
    cv.save(); cv.translate(960, cy); cv.rotate(rot); cv.scale(s, s)
    for sgn in (-1, 1):
        hx = sgn * 490
        hp = skia.Path(); hp.moveTo(hx, -92); hp.quadTo(hx + sgn * 24, -128, hx + sgn * 44, -92)
        hp.quadTo(hx + sgn * 24, -104, hx + sgn * 12, -84); hp.close()
        path_fill(cv, hp, GOLD, al, INKC, 4)
    out_text(cv, "700-YEAR-OLD GOTHIC FRESCOES", PLAY_B, 56, 0, -20, CREAM, INKC, 9, "center", al)
    out_text(cv, "THEY WERE 3 YEARS OLD.", BANGERS, 86, 0, 72, GOLD_LT, INKC, 11, "center", al)
    cv.restore()


def draw_date_ribbon(cv, text, t, t0=0.0, x=960, y=930, size=32, col=GOLD_LT):
    """Bottom-of-frame archive slate above caption? We put it top-right."""
    if t < t0:
        return
    p = clamp01((t - t0) / 0.25)
    a = int(235 * p)
    tw = text_w(text, ELITE, size)
    draw_torn_panel(cv, 1790 - (1 - eio(p)) * 40, 56, tw + 56, 54, 0.8, 21, 1.0, (22, 18, 28), (10, 9, 14), a, True, 3.0, GOLD, 3.0, speckle=False)
    draw_text(cv, text, ELITE, size, 1790 - (1 - eio(p)) * 40, 56 + size * .34, col, a, "center")


def bubble(cv, cx, cy, text, t, t0, t1, tail=(0, 0), size=52, fname=BANGERS, fill=(250, 244, 228), fg=INKC,
           rot=-3.0, pad_x=30, pad_y=18, seed=1, ow=6.0, max_w=0, a=255):
    """Puffy cartoon bubble; tail = local offset of the tip from bubble centre."""
    if t < t0 or t >= t1:
        return
    p = clamp01((t - t0) / 0.20); q = clamp01((t1 - t) / 0.13)
    s = eob(p, 2.2) * (0.86 + 0.14 * eio(q))
    al = int(a * min(1.0, q * 4) * clamp01(p * 5))
    if s <= 0.01 or al <= 0:
        return
    lines = text.split("\n")
    tw = max(text_w(ln, fname, size) for ln in lines)
    if max_w and tw > max_w:
        size = max(20, int(size * max_w / tw)); tw = max(text_w(ln, fname, size) for ln in lines)
    w = max(110.0, tw + 2 * pad_x); h = size * 1.16 * len(lines) + 2 * pad_y
    cv.save(); cv.translate(cx, cy + 5 * math.sin(t * 4.0 + seed)); cv.rotate(rot + 1.2 * math.sin(t * 3.0 + seed)); cv.scale(s, s)
    tx, ty = tail
    if tx or ty:
        L = math.hypot(tx, ty) or 1.0; ux, uy = tx / L, ty / L; px, py = -uy, ux
        bx, by = ux * w * .26, uy * h * .24
        tri = poly([(bx + px * 22, by + py * 22), (tx, ty), (bx - px * 22, by - py * 22)])
        path_fill(cv, tri, fill, al, INKC, ow)
    body = skia.Path(); body.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), h / 2, h / 2))
    cv.drawPath(body, P_fill(fill, al))
    pp = P_fill(INKC, al); pp.setStyle(skia.Paint.kStroke_Style); pp.setStrokeWidth(ow); pp.setStrokeJoin(skia.Paint.kRound_Join)
    cv.drawPath(body, pp)
    curve_stroke(cv, (-w * .30, -h * .26), (0, -h * .36), (w * .18, -h * .28), (255, 255, 255), 6, int(al * .55))
    y0 = -(len(lines) - 1) * size * 0.58 + size * 0.34
    for i, ln in enumerate(lines):
        out_text(cv, ln, fname, size, 0, y0 + i * size * 1.16, fg, INKC if fname == BANGERS else fg, 6 if fname == BANGERS else 0, "center", al) if fname == BANGERS else draw_text(cv, ln, fname, size, 0, y0 + i * size * 1.16, fg, al, "center")
    cv.restore()


def puffs(cv, cx, cy, t, t0, dur=0.45, rmax=120, n=8, col=(232, 224, 204), seed=0):
    p = (t - t0) / dur
    if p <= 0 or p >= 1:
        return
    rng = random.Random(seed + 3)
    for i in range(n):
        ang = i * 2 * math.pi / n + rng.uniform(-.2, .2)
        rr = rmax * eob(p, 1.4) * rng.uniform(.7, 1.05)
        circle(cv, cx + math.cos(ang) * rr, cy + math.sin(ang) * rr * .55, (22 + 14 * rng.random()) * (1 - p * .5), col, int(220 * (1 - p)), INKC, 3)


def sparkle_burst(cv, cx, cy, t, t0, dur=0.5, r=150, col=GOLD_LT, n=10, seed=0):
    p = (t - t0) / dur
    if p <= 0 or p >= 1:
        return
    for i in range(n):
        ang = i * 2 * math.pi / n + seed
        rr = r * (0.35 + 0.75 * eob(p, 1.5))
        star4(cv, cx + math.cos(ang) * rr, cy + math.sin(ang) * rr, 14 * (1 - p * .6), col, int(255 * (1 - p)), ang)


def cam_shake(t, hits):
    dx = dy = 0.0
    for (t0, amp, dur, freq) in hits:
        if t0 <= t < t0 + dur:
            k = 1.0 - (t - t0) / dur
            a = amp * k * k
            dx += a * math.sin((t - t0) * 2 * math.pi * freq)
            dy += a * math.cos((t - t0) * 2 * math.pi * freq * 0.83)
    return dx, dy
