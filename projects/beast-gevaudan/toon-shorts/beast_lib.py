#!/usr/bin/env python3
"""Code-drawn Beast of Gévaudan cast + props for the two rubber-hose Shorts.

Original rubber-hose designs in the locked DHM palette. Every draw is deterministic
f(t) with seeded helpers only. No external images, stock art or fonts beyond the
8 bundled OFL TTFs.
"""
import math
import random
import skia
from promo_lib import *

# ---------------------------------------------------------------- locked extension colours
BEAST_COAT = (178, 118, 64)
BEAST_COAT_DK = (128, 80, 44)
BEAST_MANE = (78, 46, 30)
BEAST_MUZZLE = (216, 182, 132)
BEAST_BELLY = (230, 200, 156)
BEAST_EYE = (248, 196, 72)
WOLF_C = (128, 108, 84)
WOLF_DK = (92, 76, 58)
WOLF_BELLY = (218, 200, 170)
COURT_RED = (118, 36, 42)
COURT_RED_DK = (78, 22, 30)
ROYAL_PURPLE = (84, 48, 108)
ROYAL_PURPLE_DK = (58, 32, 78)
ERMINE = (242, 236, 222)
HEATHER = (126, 132, 160)
DAY_SKY_T = (148, 170, 196)
DAY_SKY_B = (214, 208, 190)


def _rot_pt(px, py, deg):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return (px * c - py * s, px * s + py * c)


def star_points(cx, cy, r_out, r_in, n=5, rot=-math.pi / 2):
    pts = []
    for i in range(n * 2):
        r = r_out if i % 2 == 0 else r_in
        a = rot + i * math.pi / n
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    return pts


# ================================================================ THE BEAST (original rig)
def beast(cv, x, y, s=1.0, t=0.0, flip=1, pose="stand", mouth="snarl", look=(0.55, 0.0),
          eyes="gold", silhouette=False, eye_glow=1.0, shadow=True, alpha=255,
          walk=0.0, bob=True, head_tilt=0.0, jaw=None):
    """Original Gévaudan Beast at feet (x, y), local height ~ 440 px * s, faces right.

    Tawny shaggy coat, dark dorsal mane, heavy shoulder hump, long muzzle with
    oversized jaws, pointed ears, long tufted tail. pose: stand | crouch | prowl.
    mouth: closed | snarl | open | howl. eyes: gold | x | closed.
    silhouette=True draws a flat dark shape with glowing eyes (for night hooks).
    """
    if s <= 0.02:
        return
    if silhouette:
        c1 = c2 = mane = muz = belly = (13, 17, 30)
        ink = (8, 10, 20)
        ow = 4
    else:
        c1, c2, mane, muz, belly = BEAST_COAT, BEAST_COAT_DK, BEAST_MANE, BEAST_MUZZLE, BEAST_BELLY
        ink = INKC
        ow = 7
    if shadow:
        ellipse(cv, x, y + 8 * s, 215 * s, 34 * s, (8, 8, 14), int(92 * alpha / 255), None)
    bob_y = math.sin(t * 2.1) * 4.0 if bob else 0.0
    crouch = -16.0 if pose == "crouch" else 0.0
    swing = math.sin(walk) * 15.0 if walk else 0.0
    wag = math.sin(t * 2.7) * 26.0 + (10.0 if walk else 0.0) * math.sin(walk)
    cv.save()
    cv.translate(x, y + bob_y * s)
    cv.scale(s * flip, s)

    # ---- long tufted tail
    curve_stroke(cv, (-118, -178), (-236, -118 + wag * 0.55), (-304, -228 + wag), ink, 42, alpha)
    curve_stroke(cv, (-118, -178), (-236, -118 + wag * 0.55), (-304, -228 + wag), c2, 28, alpha)
    tx, ty = -304, -228 + wag
    path_fill(cv, poly([(tx - 16, ty - 10), (tx - 64, ty - 62), (tx - 34, ty + 6), (tx - 76, ty + 34),
                        (tx - 18, ty + 26), (tx + 10, ty + 62), (tx + 22, ty + 8)]),
              mane, alpha, ink, ow - 1 if ow > 4 else ow)

    # ---- far-leg pair (behind body)
    curve_stroke(cv, (-92, -150), (-128, -72), (-116 + swing, -12), ink, 38, alpha)
    curve_stroke(cv, (-92, -150), (-128, -72), (-116 + swing, -12), c2, 24, alpha)
    ellipse(cv, -112 + swing, -8, 44, 20, c2, alpha, ink, ow)
    curve_stroke(cv, (88, -152), (120, -76), (112 - swing, -12), ink, 38, alpha)
    curve_stroke(cv, (88, -152), (120, -76), (112 - swing, -12), c2, 24, alpha)
    ellipse(cv, 118 - swing, -8, 42, 20, c2, alpha, ink, ow)

    # ---- shaggy barrel body + shoulder hump
    cv.save()
    cv.translate(0, crouch)
    body = poly([(-154, -182), (-166, -236), (-136, -274), (-92, -268), (-68, -296),
                 (-22, -280), (8, -300), (48, -282), (82, -304), (118, -270), (146, -236),
                 (150, -182), (120, -128), (58, -106), (-16, -104), (-92, -118), (-136, -148)])
    path_fill(cv, body, c1, alpha, ink, ow)
    # pale belly/chest
    belly_p = poly([(18, -168), (122, -166), (132, -136), (96, -108), (36, -106), (6, -136)])
    path_fill(cv, belly_p, belly, alpha, None)
    if not silhouette:
        # shaggy belly fringe + shoulder shading
        for k in range(5):
            fx = -70 + k * 38
            path_fill(cv, poly([(fx, -112), (fx + 18, -86), (fx + 34, -112)]), c1, alpha, ink, 4)
        ellipse(cv, 78, -226, 68, 60, c2, 150, None)
    # dark jagged dorsal mane
    dorsal = poly([(-166, -238), (-140, -286), (-108, -266), (-82, -306), (-48, -280),
                   (-14, -312), (20, -286), (52, -310), (86, -278), (116, -300),
                   (140, -254), (118, -240), (62, -268), (4, -274), (-62, -260), (-116, -248)])
    path_fill(cv, dorsal, mane, alpha, ink, ow - 2 if ow > 4 else ow)

    # ---- near-leg pair (in front of body, rubber-hose noodles)
    curve_stroke(cv, (-44, -148), (-58, -66), (-26 - swing, -12), ink, 40, alpha)
    curve_stroke(cv, (-44, -148), (-58, -66), (-26 - swing, -12), c1, 26, alpha)
    ellipse(cv, -24 - swing, -8, 48, 22, c1, alpha, ink, ow)
    # claws
    for k in (-1, 0, 1):
        path_fill(cv, poly([(-2 - swing + k * 14, -12), (12 - swing + k * 14, -8), (0 - swing + k * 14, 4)]),
                  CREAM if not silhouette else c1, alpha, ink, 3)
    curve_stroke(cv, (86, -158), (112, -74), (82 + swing, -12), ink, 42, alpha)
    curve_stroke(cv, (86, -158), (112, -74), (82 + swing, -12), c1, 28, alpha)
    ellipse(cv, 88 + swing, -8, 50, 23, c1, alpha, ink, ow)
    for k in (-1, 0, 1):
        path_fill(cv, poly([(108 + swing + k * 14, -12), (122 + swing + k * 14, -8), (110 + swing + k * 14, 4)]),
                  CREAM if not silhouette else c1, alpha, ink, 3)

    # ---- neck
    curve_stroke(cv, (92, -240), (134, -288), (160, -322), ink, 92, alpha)
    curve_stroke(cv, (92, -240), (134, -288), (160, -322), c1, 78, alpha)

    # ---- head (faces right)
    cv.save()
    cv.translate(176, -326)
    cv.rotate(-5 + head_tilt)
    # ears
    path_fill(cv, poly([(-48, -40), (-40, -112), (-8, -52)]), c2, alpha, ink, ow)
    path_fill(cv, poly([(2, -54), (28, -118), (46, -44)]), c2, alpha, ink, ow)
    path_fill(cv, poly([(-38, -52), (-34, -92), (-18, -56)]), (196, 128, 112) if not silhouette else c2, alpha, None)
    path_fill(cv, poly([(16, -60), (28, -98), (34, -54)]), (196, 128, 112) if not silhouette else c2, alpha, None)
    # skull
    ellipse(cv, 0, -4, 64, 58, c1, alpha, ink, ow)
    # jaw amount
    if jaw is None:
        jaw_deg = {"closed": 2.0, "snarl": 18.0 + 5.0 * math.sin(t * 5.6),
                   "open": 28.0 + 4.0 * math.sin(t * 4.2), "howl": 38.0}[mouth]
    else:
        jaw_deg = jaw

    # dark mouth cavity between jaws
    if jaw_deg > 4:
        lx, ly = _rot_pt(112, 2, jaw_deg)
        path_fill(cv, poly([(16, 14), (128, 10), (24 + lx, 18 + ly), (8, 34)]),
                  (88, 28, 30) if not silhouette else c1, alpha, ink, 4)

    # lower jaw (hinged at 24, 14)
    cv.save()
    cv.translate(24, 14)
    cv.rotate(jaw_deg)
    path_fill(cv, poly([(-6, -4), (104, -8), (118, 12), (96, 32), (20, 30), (-12, 12)]),
              muz, alpha, ink, ow)
    if not silhouette:
        for tx in (36, 62, 88):
            path_fill(cv, poly([(tx, -6), (tx + 12, -6), (tx + 6, -22)]), CREAM, alpha, ink, 3)
        path_fill(cv, poly([(94, -8), (108, -8), (102, -28)]), CREAM, alpha, ink, 3)
        # tongue on open/howl
        if jaw_deg > 24:
            curve_stroke(cv, (36, 16), (66, 32 + 6 * math.sin(t * 7)), (94, 20), (204, 104, 112), 12, alpha)
    cv.restore()

    # upper muzzle / oversized snout
    path_fill(cv, poly([(18, -32), (58, -46), (118, -34), (154, -16), (158, 2), (128, 14),
                        (60, 16), (22, 12)]), muz, alpha, ink, ow)
    # nose
    ellipse(cv, 150, -10, 23, 17, ink, alpha, None)
    if not silhouette:
        ellipse(cv, 155, -15, 7, 4, (150, 140, 126), 200, None)
        # upper teeth
        for tx, tl in ((62, 22), (86, 24), (110, 28), (132, 22)):
            path_fill(cv, poly([(tx, 10), (tx + 15, 10), (tx + 7, 10 + tl)]), CREAM, alpha, ink, 3)
    # face dark bridge
    path_fill(cv, poly([(6, -44), (46, -52), (58, -38), (20, -26)]), mane, alpha, None)
    # eye(s)
    if eyes == "x":
        for sgn in (-1, 1):
            stroke(cv, [(20 + sgn * 11 - 11, -24 - 11), (20 + sgn * 11 + 11, -24 + 11)], ink, 6, alpha)
            stroke(cv, [(20 + sgn * 11 - 11, -24 + 11), (20 + sgn * 11 + 11, -24 - 11)], ink, 6, alpha)
    elif eyes == "closed":
        curve_stroke(cv, (10, -22), (26, -14), (44, -22), ink, 6, alpha)
    else:
        if silhouette and eye_glow > 0.01:
            glow_ellipse(cv, 30, -22, 70, 46, BEAST_EYE, int(95 * eye_glow))
            glow_ellipse(cv, 4, -24, 42, 34, BEAST_EYE, int(60 * eye_glow))
        ellipse(cv, 32, -22, 20, 16, BEAST_EYE, alpha, ink, 5)
        ellipse(cv, 4, -24, 13, 12, BEAST_EYE, alpha, ink, 4)
        px = look[0] * 7
        py = look[1] * 5
        ellipse(cv, 34 + px, -22 + py, 5.5, 11, ink, alpha, None)
        ellipse(cv, 5 + px, -24 + py, 4.5, 8, ink, alpha, None)
        circle(cv, 36 + px, -26 + py, 2.2, (255, 255, 255), alpha, None)
    # heavy angry brow
    stroke(cv, [(-2, -44), (24, -38), (56, -26)], ink, 9, alpha)
    if not silhouette:
        # forehead mane tuft
        path_fill(cv, poly([(-34, -48), (-18, -78), (-2, -56), (18, -84), (30, -54), (50, -68), (44, -48)]),
                  mane, alpha, ink, 5)
    cv.restore()  # head
    cv.restore()  # crouch offset
    cv.restore()


# ================================================================ wolf on a slab (Short 2)
def draw_wolf_slab(cv, cx, cy, s=1.0, t=0.0, stuffed=False, flip=1, shadow=True):
    """Dead wolf lying on a trestle slab; (cx, cy) = centre of the slab's top surface.

    Non-graphic cartoon staging: X eye, tongue, stiff legs. stuffed=True adds stitches.
    """
    if shadow:
        pass
    cv.save()
    cv.translate(cx, cy)
    cv.scale(s * flip, s)
    ink = INKC
    ow = 7
    # bushy tail drooping over the left edge
    curve_stroke(cv, (-140, -72), (-208, -64), (-206, 26), ink, 40)
    curve_stroke(cv, (-140, -72), (-208, -64), (-206, 26), WOLF_DK, 26)
    path_fill(cv, poly([(-206, 22), (-232, 58), (-204, 42), (-180, 60), (-188, 20)]), WOLF_DK, 255, ink, 5)
    # stiff legs pointing up/right (cartoon shorthand for a stuffed wolf)
    for (x0, y0, dx, dy) in ((20, -92, 40, -86), (64, -88, 74, -58), (-42, -86, -50, -74), (98, -74, 86, -22)):
        curve_stroke(cv, (x0, y0), (x0 + dx * .5 + 8, y0 + dy * .55), (x0 + dx, y0 + dy), ink, 34)
        curve_stroke(cv, (x0, y0), (x0 + dx * .5 + 8, y0 + dy * .55), (x0 + dx, y0 + dy), WOLF_DK, 22)
        ex, ey = x0 + dx, y0 + dy
        ellipse(cv, ex, ey, 28, 18, WOLF_DK, 255, ink, 5)
    # body
    ellipse(cv, -14, -72, 150, 66, WOLF_C, 255, ink, ow)
    ellipse(cv, -6, -56, 108, 42, WOLF_BELLY, 255, None)
    # shaggy back fringe
    for k in range(5):
        fx = -122 + k * 46
        path_fill(cv, poly([(fx, -128), (fx + 20, -150), (fx + 40, -128)]), WOLF_C, 255, ink, 5)
    # stitches if stuffed
    if stuffed:
        stroke(cv, [(6, -84), (98, -76)], INKC, 5, 220)
        for k in range(5):
            xx = 18 + k * 17
            stroke(cv, [(xx, -94), (xx + 8, -66)], INKC, 4, 230)
        # little display tag hanging off the tail end
        draw_torn_panel(cv, -18, -26, 150, 46, -5, seed=71, scale=1.0, fill=PAGE, fill2=PAGE_DK,
                        outline=INKC, ow=4, amp=3.5, shadow=False)
        draw_text(cv, "STUFFED", ELITE, 22, -18, -19, INKC, 255, "center")
    # head at right, tilted back on the slab
    cv.save()
    cv.translate(138, -94)
    cv.rotate(-8)
    # ears
    path_fill(cv, poly([(-34, -30), (-26, -82), (-2, -40)]), WOLF_DK, 255, ink, 6)
    path_fill(cv, poly([(8, -40), (28, -82), (38, -28)]), WOLF_DK, 255, ink, 6)
    # skull
    ellipse(cv, 0, 0, 56, 52, WOLF_C, 255, ink, ow)
    # snout up/right
    path_fill(cv, poly([(18, -26), (90, -34), (110, -14), (92, 8), (25, 12)]), WOLF_C, 255, ink, ow)
    ellipse(cv, 104, -16, 16, 13, ink, 255, None)
    # muzzle bottom / jaw
    path_fill(cv, poly([(22, 14), (86, 10), (94, 30 + 8 * math.sin(t * 2.2)), (34, 40)]), WOLF_BELLY, 255, ink, 6)
    # X eye
    stroke(cv, [(4, -24), (28, -2)], ink, 7)
    stroke(cv, [(4, -2), (28, -24)], ink, 7)
    # tongue lolling out
    pp = skia.Path(); pp.moveTo(78, 24); pp.quadTo(86, 64, 62, 70); pp.quadTo(48, 64, 58, 34); pp.close()
    path_fill(cv, pp, (204, 104, 112), 255, ink, 5)
    cv.restore()
    cv.restore()


# ================================================================ shepherd / village props
def draw_sheep(cv, x, y, s=1.0, t=0.0, flip=1, head_down=True, tint=(242, 236, 222), bob=1.0):
    """Fluffy rubber-hose sheep, feet at (x, y), faces right when flip=1."""
    if s <= 0.02:
        return
    by = math.sin(t * 1.7 + x * 0.01) * 3 * bob
    ellipse(cv, x, y + 4 * s, 84 * s, 18 * s, (8, 8, 14), 72, None)
    cv.save()
    cv.translate(x, y + by * s)
    cv.scale(s * flip, s)
    ink = INKC
    # legs
    for lx in (-42, -22, 24, 44):
        stroke(cv, [(lx, -46), (lx + 2, 0)], ink, 17)
        stroke(cv, [(lx, -46), (lx + 2, 0)], (64, 56, 54), 9)
        ellipse(cv, lx + 6, 0, 12, 7, ink, 255, None)
    # wool cloud
    for (cx_, cy_, r) in ((-46, -86, 42), (-8, -108, 48), (34, -104, 46), (58, -78, 40),
                          (28, -60, 42), (-22, -58, 42), (-4, -84, 52)):
        circle(cv, cx_, cy_, r, tint, 255, ink, 6)
    for (cx_, cy_, r) in ((-40, -90, 34), (-4, -102, 40), (34, -92, 36), (4, -68, 34)):
        circle(cv, cx_, cy_, r, tint, 255, None)
    # head
    hx, hy = (76, -76) if not head_down else (82, -52)
    ellipse(cv, hx, hy, 30, 24, (66, 58, 58), 255, ink, 6)
    path_fill(cv, poly([(hx - 18, hy - 16), (hx - 34, hy - 34), (hx - 8, hy - 24)]), (66, 58, 58), 255, ink, 5)
    path_fill(cv, poly([(hx + 8, hy - 20), (hx + 20, hy - 40), (hx + 24, hy - 16)]), (66, 58, 58), 255, ink, 5)
    circle(cv, hx + 10, hy - 4, 4.2, CREAM, 255, None)
    circle(cv, hx + 11, hy - 4, 2.2, INKC, 255, None)
    ellipse(cv, hx + 26, hy + 4, 7, 5, (26, 22, 24), 255, None)
    cv.restore()


def draw_crook(cv, x, y, s=1.0, rot=0.0, col=WOOD_LT):
    """Shepherd's crook with base at (x, y)."""
    cv.save()
    cv.translate(x, y)
    cv.rotate(rot)
    cv.scale(s, s)
    stroke(cv, [(0, 0), (0, -310)], INKC, 26)
    stroke(cv, [(0, 0), (0, -310)], col, 16)
    pp = skia.Path(); pp.moveTo(0, -310); pp.quadTo(0, -392, 58, -386); pp.quadTo(102, -380, 88, -336)
    p = P_fill(INKC); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(26); p.setStrokeCap(skia.Paint.kRound_Cap)
    cv.drawPath(pp, p)
    p = P_fill(col); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(16); p.setStrokeCap(skia.Paint.kRound_Cap)
    cv.drawPath(pp, p)
    cv.restore()


def draw_lantern(cv, x, y, s=1.0, t=0.0, lit=True, rot=0.0):
    """Hand lantern with origin at the top ring centre."""
    cv.save()
    cv.translate(x, y)
    cv.rotate(rot)
    cv.scale(s, s)
    if lit:
        glow_ellipse(cv, 0, 96, 165, 175, (255, 196, 96), 88)
    # handle & cap
    pp = skia.Path(); pp.moveTo(-34, 0); pp.quadTo(0, -50, 34, 0)
    p = P_fill(INKC); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(9); p.setStrokeCap(skia.Paint.kRound_Cap)
    cv.drawPath(pp, p)
    path_fill(cv, poly([(-40, 8), (40, 8), (54, 34), (-54, 34)]), (62, 58, 62), 255, INKC, 6)
    # glass
    path_fill(cv, poly([(-44, 34), (44, 34), (38, 146), (-38, 146)]), (248, 200, 106) if lit else (92, 96, 108),
              255, INKC, 6)
    if lit:
        ellipse(cv, 0, 98, 22, 34, (255, 232, 150), 235, None)
        ellipse(cv, 0, 104, 11, 22, (255, 250, 222), 255, None)
    # base
    path_fill(cv, poly([(-42, 146), (42, 146), (52, 172), (-52, 172)]), (62, 58, 62), 255, INKC, 6)
    # bars
    stroke(cv, [(-24, 36), (-20, 144)], INKC, 5, 190)
    stroke(cv, [(24, 36), (20, 144)], INKC, 5, 190)
    cv.restore()


def draw_crown(cv, cx, cy, s=1.0, t=0.0, rot=0.0):
    """Gold royal crown centred at (cx, cy)."""
    cv.save()
    cv.translate(cx, cy)
    cv.rotate(rot + 2.0 * math.sin(t * 1.8))
    cv.scale(s, s)
    # velvet cap
    pp = skia.Path(); pp.moveTo(-58, 4); pp.quadTo(-64, -58, 0, -64); pp.quadTo(64, -58, 58, 4); pp.close()
    path_fill(cv, pp, (132, 40, 48), 255, INKC, 6)
    # gold band + spikes
    path_fill(cv, poly([(-76, 6), (76, 6), (82, 34), (-82, 34)]), GOLD, 255, INKC, 7)
    pts = [(-76, 6), (-84, -36), (-50, -8), (-34, -58), (0, -14), (34, -58), (50, -8), (84, -36), (76, 6)]
    path_fill(cv, poly(pts), GOLD_LT, 255, INKC, 7)
    for (jx, jy, col) in ((-50, 20, RUST), (0, 18, (58, 116, 168)), (50, 20, (60, 130, 92))):
        circle(cv, jx, jy, 9, col, 255, INKC, 3)
    for (jx, jy) in ((-84, -38), (-34, -60), (0, -17), (34, -60), (84, -38)):
        circle(cv, jx, jy, 8, GOLD_LT, 255, INKC, 3)
    cv.restore()


def draw_royal(cv, x, y, s, t, flip=1, kind="lawyer", cape_col=ROYAL_PURPLE, cape_dk=ROYAL_PURPLE_DK,
               look=(0.0, 0.0), mouth="smile", brows=0.0, hl=None, hr=None, crown=True,
               lean=0.0, shadow=True, phase=0.0, bob=1.0, scepter=False, blush=False):
    """King / court figure: rubber-hose person with cape, ermine and crown (generic, not a likeness)."""
    if s <= 0.02:
        return
    if shadow:
        ellipse(cv, x, y + 8 * s, 175 * s, 32 * s, (8, 10, 16), 86, None)
    # cape behind body
    cv.save()
    cv.translate(x, y)
    cv.scale(s * flip, s)
    cape = poly([(-92, -420), (88, -420), (138, -310), (174, -12), (86, -28), (0, -8),
                 (-86, -28), (-174, -12), (-138, -310)])
    path_fill(cv, cape, cape_col, 255, INKC, 8)
    path_fill(cv, poly([(-130, -308), (-154, -12), (-86, -28), (-98, -306)]), cape_dk, 220, None)
    # ermine hem
    for k in range(6):
        fx = -142 + k * 52
        circle(cv, fx, -20 - abs(k - 2.5) * 2, 10, ERMINE, 255, INKC, 3)
        circle(cv, fx + 4, -18, 3.2, INKC, 255, None)
    cv.restore()
    person(cv, x, y, s, t, kind=kind, flip=flip, hl=hl, hr=hr, look=look, mouth=mouth, brows=brows,
           lean=lean, shadow=False, phase=phase, bob=bob, blush=blush)
    # ermine collar across shoulders
    cv.save()
    cv.translate(x, y + math.sin(t * 2.3 + phase) * 4 * bob * s)
    cv.scale(s * flip, s)
    for k in range(5):
        ex = -86 + k * 43
        circle(cv, ex, -404 + abs(k - 2) * 8, 15, ERMINE, 255, INKC, 4)
        circle(cv, ex + 3, -402 + abs(k - 2) * 8, 4, INKC, 255, None)
    if crown:
        draw_crown(cv, 0, -560, 0.92, t, rot=math.sin(t * 1.5) * 2.5)
    if scepter:
        # scepter held in right hand (local coords, then flip handled via mirroring at x)
        sx = (hr[0] if hr is not None else 152)
        sy = (hr[1] if hr is not None else -212)
        stroke(cv, [(sx, sy + 40), (sx + 10, sy - 190)], INKC, 16)
        stroke(cv, [(sx, sy + 40), (sx + 10, sy - 190)], GOLD, 9)
        circle(cv, sx + 10, sy - 205, 20, GOLD_LT, 255, INKC, 5)
        circle(cv, sx + 10, sy - 205, 7, RUST, 255, None)
    cv.restore()


def draw_medallion(cv, cx, cy, r, sc=1.0, rot=0.0, line1="ANTOINE", line2="CELEBRATED"):
    if sc <= 0.02:
        return
    cv.save()
    cv.translate(cx, cy)
    cv.rotate(rot)
    cv.scale(sc, sc)
    circle(cv, 0, 0, r, GOLD, 255, INKC, 12)
    circle(cv, 0, 0, r * 0.86, PAGE, 255, INKC, 6)
    circle(cv, 0, 0, r * 0.78, PAGE, 255, RUST, 4)
    # ribbon tails
    path_fill(cv, poly([(-r * .42, r * .78), (-r * .10, r * .86), (-r * .22, r * 1.55), (-r * .48, r * 1.32), (-r * .66, r * 1.5)]),
              RUST, 255, INKC, 7)
    path_fill(cv, poly([(r * .42, r * .78), (r * .10, r * .86), (r * .22, r * 1.55), (r * .48, r * 1.32), (r * .66, r * 1.5)]),
              RUST, 255, INKC, 7)
    path_fill(cv, star_path(0, -r * 0.44, r * 0.17, r * 0.07, 5, -math.pi / 2), RUST, 255, INKC, 5)
    out_text(cv, line1, PLAY_XB, int(r * 0.42), 0, r * 0.16, INKC, None, 0, "center")
    out_text(cv, line2, PLAY_XB, int(r * 0.25), 0, r * 0.48, RUST, None, 0, "center")
    # little laurel ticks
    for sgn in (-1, 1):
        for k in range(3):
            a = (sgn * (0.5 - k * 0.16) + (0.0 if sgn > 0 else math.pi))
            ellipse(cv, math.cos(a) * r * 0.86, math.sin(a) * r * 0.86, r * 0.10, r * 0.045, GOLD, 255, INKC, 3)
    cv.restore()


# ================================================================ tree / backdrop helpers
def draw_pine(cv, x, y, s, t=0.0, col=(12, 18, 30), sway=1.0, seed=0):
    sw = math.sin(t * 1.3 + seed) * 6 * sway
    cv.save()
    cv.translate(x, y)
    cv.scale(s, s)
    rect(cv, -12, -130, 24, 130, (22, 22, 30), 255, None)
    for k, (w, h, yy) in enumerate(((105, 170, -80), (86, 150, -160), (62, 130, -236))):
        cx_ = sw * (k + 1) * 0.35
        path_fill(cv, poly([(cx_ - w, yy + 20), (cx_, yy - h), (cx_ + w, yy + 20)]), col, 255, (6, 8, 16), 5)
    cv.restore()


def draw_tree_bare(cv, x, y, s, t=0.0, col=(16, 22, 36), seed=0):
    sw = math.sin(t * 1.1 + seed) * 4
    cv.save()
    cv.translate(x, y)
    cv.scale(s, s)
    # trunk
    pp = skia.Path(); pp.moveTo(-28, 0); pp.quadTo(-18, -180, -10, -330 + sw); pp.lineTo(14, -330 + sw)
    pp.quadTo(22, -170, 34, 0); pp.close()
    path_fill(cv, pp, col, 255, (6, 8, 16), 5)
    for (p0, pc, p1, wd) in (((-4, -250), (-90, -330), (-130, -392 + sw), 18),
                             ((8, -280), (84, -350), (142, -386 + sw), 17),
                             ((-8, -322), (-28, -410), (-64, -462 + sw), 13),
                             ((10, -326), (34, -408), (72, -450 + sw), 12)):
        curve_stroke(cv, p0, pc, p1, col, wd + 8)
        curve_stroke(cv, p0, pc, p1, col, wd)
        curve_stroke(cv, p1, (p1[0] + 26, p1[1] - 26), (p1[0] + 56, p1[1] - 14), col, wd * 0.5)
    cv.restore()


def draw_clouds(cv, t, y0, y1, n=4, col=(232, 232, 226), a=150, seed=3, speed=12.0):
    rng = random.Random(seed)
    for k in range(n):
        base = rng.uniform(0, W + 300)
        cx_ = ((base + t * speed * (0.7 + 0.3 * (k % 3))) % (W + 360)) - 180
        cy_ = y0 + (y1 - y0) * ((k + 0.5) / n)
        sc = rng.uniform(0.75, 1.25)
        for (dx, dy, r) in ((-70, 10, 42), (-20, -8, 56), (38, -2, 48), (86, 12, 34), (8, 20, 56)):
            circle(cv, cx_ + dx * sc, cy_ + dy * sc, r * sc, col, a, None)


def draw_bunting(cv, y, t, x0=30, x1=1050, n=11, sag=36, cols=None, seed=0):
    cols = cols or (RUST, GOLD_LT, (196, 186, 160), (96, 118, 150))
    pts = []
    for k in range(n + 1):
        u = k / n
        xx = x0 + (x1 - x0) * u
        yy = y + sag * math.sin(u * math.pi) + 4 * math.sin(t * 2.0 + k * 0.7)
        pts.append((xx, yy))
    stroke(cv, pts, (32, 26, 24), 5, 230)
    for k in range(n):
        ax, ay = pts[k]
        bx, by = pts[k + 1]
        mx, my = (ax + bx) / 2, (ay + by) / 2
        sway = 8 * math.sin(t * 2.4 + k * 0.8)
        path_fill(cv, poly([(ax + 4, ay), (bx - 4, by), (mx + sway, my + 46)]), cols[k % len(cols)], 240, INKC, 4)


def draw_bell(cv, cx, cy, s=1.0, t=0.0, swing=8.0, col=GOLD, dark=GOLD_D):
    """Hanging bronze bell; (cx, cy) = pivot at top."""
    ang = swing * math.sin(t * 3.0)
    cv.save()
    cv.translate(cx, cy)
    cv.rotate(ang)
    cv.scale(s, s)
    stroke(cv, [(0, 0), (0, 34)], INKC, 11)
    # bell body
    pp = skia.Path(); pp.moveTo(-58, 120); pp.quadTo(-52, 38, 0, 26); pp.quadTo(52, 38, 58, 120); pp.close()
    path_fill(cv, pp, col, 255, INKC, 8)
    ellipse(cv, 0, 122, 74, 19, dark, 255, INKC, 7)
    path_fill(cv, poly([(-32, 34), (0, 4), (32, 34)]), dark, 255, INKC, 6)
    curve_stroke(cv, (-30, 52), (-36, 82), (-32, 108), (255, 232, 166), 6, 180)
    circle(cv, 0, 146, 16, INKC, 255, None)
    circle(cv, 0, 148, 8, (120, 90, 54), 255, None)
    cv.restore()


def draw_tally_block(cv, x, y, n=10, got=10, col=RUST, w=52, h=66, gap=14):
    """One five-bar bundle style: n tally strokes (vertical, every 5th crossed)."""
    got = max(0, min(n, int(got)))
    for k in range(got):
        gx = x + k * gap
        stroke(cv, [(gx, y), (gx + 4, y + h)], col, 8, 235)
    if got >= 5:
        stroke(cv, [(x - 12, y + h * .72), (x + 4 * gap + 18, y + h * .24)], col, 8, 235)


def draw_sun(cv, x, y, r, t=0.0, col=(248, 232, 190), ray_col=(250, 214, 138)):
    for k in range(14):
        a = k * 2 * math.pi / 14 + t * 0.25
        r0, r1 = r * 1.25, r * (1.7 + 0.12 * (k % 2))
        stroke(cv, [(x + math.cos(a) * r0, y + math.sin(a) * r0),
                    (x + math.cos(a) * r1, y + math.sin(a) * r1)], ray_col, 8, 170)
    circle(cv, x, y, r, col, 255, None)
    circle(cv, x, y, r * 0.82, (255, 246, 214), 200, None)


def draw_house(cv, x, y, w, h, t=0.0, wall=(196, 182, 154), roof=(92, 58, 50), lit=True, shutters=True,
               seed=0, door=True):
    """Generic Gévaudan stone cottage; (x, y) = bottom-centre."""
    rect(cv, x - w / 2, y - h, w, h, wall, 255, INKC, 7)
    path_fill(cv, poly([(x - w / 2 - 28, y - h + 4), (x, y - h - h * 0.42), (x + w / 2 + 28, y - h + 4)]),
              roof, 255, INKC, 7)
    # chimney & smoke
    rect(cv, x + w * 0.22, y - h - h * 0.34, 40, 84, (104, 78, 66), 255, INKC, 5)
    rng = random.Random(seed + 7)
    for k in range(3):
        ph = (t * 0.22 + k * 0.3 + rng.random()) % 1.0
        circle(cv, x + w * 0.22 + 22 + 26 * math.sin(ph * 6 + k), y - h - h * 0.34 - 34 - ph * 110,
               16 + 18 * ph, (190, 188, 182), int(70 * (1 - ph)), None)
    # windows
    for k, wx in enumerate((-w * 0.24, w * 0.22)):
        wy = y - h * 0.68
        rrect(cv, x + wx - 34, wy, 68, 86, 8, (250, 208, 112) if lit else (40, 48, 66), 255, INKC, 6)
        stroke(cv, [(x + wx, wy), (x + wx, wy + 86)], INKC, 5, 220)
        stroke(cv, [(x + wx - 34, wy + 43), (x + wx + 34, wy + 43)], INKC, 5, 220)
        if shutters:
            rrect(cv, x + wx - 58, wy - 2, 20, 90, 4, (86, 68, 50), 255, INKC, 4)
            rrect(cv, x + wx + 38, wy - 2, 20, 90, 4, (86, 68, 50), 255, INKC, 4)
    # door
    if door:
        rrect(cv, x - 24, y - 92, 54, 92, 8, (74, 50, 36), 255, INKC, 6)
        circle(cv, x + 18, y - 44, 5, GOLD, 255, None)


def draw_fog_band(cv, t, y, h=120, a=44, col=(188, 198, 212), seed=0, speed=18.0):
    rng = random.Random(seed)
    for k in range(6):
        cx_ = ((rng.uniform(0, W + 500) + t * speed * (0.6 + 0.4 * (k % 3))) % (W + 600)) - 300
        cy_ = y + (rng.random() - 0.5) * h
        ellipse(cv, cx_, cy_, rng.uniform(180, 320), rng.uniform(42, 76), col, a, None)


def draw_ember_fall(cv, t, t0, n=14, y0=200, seed=5, col=GOLD_LT):
    """Sober falling ash/leaves (deterministic)."""
    rng = random.Random(seed)
    for k in range(n):
        x0 = rng.uniform(60, W - 60)
        sp = rng.uniform(0.10, 0.20)
        ph = (max(0.0, t - t0) * sp + rng.random()) % 1.0
        y = y0 + ph * 1050
        x = x0 + 40 * math.sin(ph * 9 + k)
        a = int(150 * (1 - ph * 0.4))
        ellipse(cv, x, y, rng.uniform(3, 6), rng.uniform(6, 10), col, a, None)


def draw_confetti(cv, t, t0, n=42, seed=9, cols=None):
    """Falling celebratory confetti; deterministic, used only on celebration beats."""
    if t < t0:
        return
    cols = cols or (GOLD_LT, RUST, CREAM, (96, 118, 150), (86, 140, 110))
    rng = random.Random(seed)
    dt = t - t0
    for k in range(n):
        x0 = rng.uniform(40, W - 40)
        vy = rng.uniform(180, 340)
        delay = rng.uniform(0.0, 0.5)
        if dt < delay:
            continue
        y = -30 + (dt - delay) * vy
        if y > 1560:
            continue
        x = x0 + 42 * math.sin(dt * 2.6 + k * 0.8)
        sc = rng.uniform(0.65, 1.25)
        cv.save()
        cv.translate(x, y)
        cv.rotate(dt * 220 + k * 31)
        rect(cv, -12 * sc, -6 * sc, 24 * sc, 12 * sc, cols[k % len(cols)], 235, INKC, 2)
        cv.restore()


def draw_ink_lines(cv, x, y, w, rows, p=1.0, col=INKC, lh=34, seed=0):
    """Wavy handwritten poem lines that write themselves deterministically (no fake quotes)."""
    rng = random.Random(seed)
    for r in range(rows):
        row_p = clamp01(p * rows - r)
        if row_p <= 0:
            continue
        rw = w * rng.uniform(0.72, 0.96) * row_p
        y0 = y + r * lh
        pts = []
        n = max(2, int(rw / 22))
        for k in range(n + 1):
            xx = x + rw * k / n
            pts.append((xx, y0 + 4 * math.sin(k * 1.9 + r * 1.3)))
        stroke(cv, pts, col, 5, 210)


# ================================================================ shared UI helpers
def pop_scale(t, t0, dur=0.24, over=1.8):
    """0 before t0, springs to 1 after; usable as a scale multiplier."""
    if t < t0:
        return 0.0
    return 0.35 + 0.65 * eob(clamp01((t - t0) / dur), over)


def plaque_panel(cv, cx, cy, w, h, specs, rot=-1.5, seed=11, sc=1.0, fill=NAVY, fill2=NAVY_DK,
                 border=GOLD, alpha=255, amp=6.0, tape=True, shadow=True):
    """Torn-paper/wood plaque with centred text specs (text, fname, size, rgb, dy[, track])."""
    if sc <= 0.02 or alpha <= 0:
        return
    draw_torn_panel(cv, cx, cy, w * sc, h * sc, rot, seed=seed, fill=fill, fill2=fill2, alpha=alpha,
                    shadow=shadow, outline=border, ow=6.0, amp=amp)
    if tape:
        draw_tape(cv, cx + w * 0.39 * sc, cy - h * 0.42 * sc, 15, 116 * sc, 28 * sc, int(160 * alpha / 255))
    cv.save()
    cv.translate(cx, cy)
    cv.rotate(rot)
    cv.scale(sc, sc)
    for spec in specs:
        text, fname, size, rgb, dy = spec[:5]
        track = spec[5] if len(spec) > 5 else 0.0
        if fname == BANGERS:
            out_text(cv, text, BANGERS, size, 0, dy, rgb, INKC, 8, "center", alpha)
        elif track:
            draw_tracked(cv, text, fname, size, 0, dy, rgb, alpha, track, "center")
        else:
            draw_text(cv, text, fname, size, 0, dy, rgb, alpha, "center")
    cv.restore()


def imp_rise(cv, x, y, sc, t, t0, **kw):
    """Imp springs up from below with a little dust ring."""
    if t < t0:
        return
    p = eob(clamp01((t - t0) / 0.26), 1.9)
    yy = y + 140 * (1 - p) * sc
    draw_imp(cv, x, yy, sc, t, **kw)
    if t - t0 < 0.30:
        q = (t - t0) / 0.30
        for k in range(6):
            a = k * math.pi / 3 + 0.4
            circle(cv, x + math.cos(a) * (46 + 120 * q), yy + math.sin(a) * (18 + 36 * q),
                   10 * (1 - q), (226, 214, 186), int(170 * (1 - q)), None)


def draw_magnifier(cv, x, y, s=1.0, rot=-18.0):
    cv.save()
    cv.translate(x, y)
    cv.rotate(rot)
    cv.scale(s, s)
    stroke(cv, [(38, 38), (128, 128)], INKC, 30)
    stroke(cv, [(38, 38), (128, 128)], WOOD_LT, 18)
    circle(cv, 0, 0, 68, (176, 214, 232), 120, INKC, 11)
    curve_stroke(cv, (-38, -24), (-22, -44), (0, -46), (255, 255, 255), 8, 200)
    cv.restore()


def draw_musket(cv, x, y, ang=-78.0, s=1.0):
    """Flintlock musket; origin at the butt, barrel points along +x before rotation."""
    cv.save()
    cv.translate(x, y)
    cv.rotate(ang)
    cv.scale(s, s)
    # stock
    path_fill(cv, poly([(0, -12), (110, -18), (150, -6), (150, 10), (90, 22), (20, 26), (0, 14)]),
              (112, 74, 44), 255, INKC, 5)
    # barrel
    rrect(cv, 132, -11, 280, 18, 6, (88, 96, 110), 255, INKC, 5)
    rrect(cv, 140, -7, 250, 6, 3, (176, 186, 198), 190, None)
    # bands & muzzle
    for bx in (190, 290, 392):
        rect(cv, bx, -14, 12, 24, GOLD_D, 255, INKC, 3)
    circle(cv, 414, -2, 11, (70, 76, 88), 255, INKC, 4)
    # flintlock hammer
    curve_stroke(cv, (96, -14), (116, -44), (144, -30), INKC, 12)
    curve_stroke(cv, (96, -14), (116, -44), (144, -30), GOLD, 6)
    curve_stroke(cv, (78, 14), (92, 34), (112, 30), INKC, 8)
    cv.restore()


def draw_quill(cv, x, y, s=1.0, rot=0.0, t=0.0, write=0.0):
    """Feather quill; origin at nib, feather extends up-right."""
    cv.save()
    cv.translate(x, y)
    cv.rotate(rot + 5.0 * math.sin(write * 17.0))
    cv.scale(s, s)
    stroke(cv, [(0, 0), (18, -70), (48, -160)], INKC, 9)
    stroke(cv, [(0, 0), (18, -70), (48, -160)], CREAM, 4)
    pp = skia.Path()
    pp.moveTo(18, -66); pp.quadTo(0, -140, 42, -196); pp.quadTo(94, -138, 66, -92); pp.quadTo(44, -114, 18, -66); pp.close()
    path_fill(cv, pp, (230, 222, 206), 255, INKC, 5)
    stroke(cv, [(18, -66), (48, -172)], (140, 126, 104), 3, 220)
    for k in range(3):
        stroke(cv, [(28 + k * 7, -92 - k * 24), (48 + k * 12, -104 - k * 24)], (140, 126, 104), 2, 200)
    cv.restore()


def draw_shepherd_hat(cv, x, y, s=1.0, rot=0.0):
    cv.save()
    cv.translate(x, y)
    cv.rotate(rot)
    cv.scale(s, s)
    ellipse(cv, 0, 0, 118, 30, (74, 56, 42), 255, INKC, 7)
    path_fill(cv, poly([(-62, -8), (-48, -78), (0, -92), (48, -78), (62, -8)]), (86, 64, 46), 255, INKC, 7)
    path_fill(cv, poly([(-52, -10), (-42, -40), (42, -40), (52, -10)]), (132, 48, 42), 255, INKC, 4)
    cv.restore()


def draw_clogs(cv, x, y, s=1.0, rot=0.0):
    """Pair of small wooden clogs (non-graphic memory object for the sober beat)."""
    cv.save()
    cv.translate(x, y)
    cv.rotate(rot)
    cv.scale(s, s)
    for (ox, oy, sc) in ((-62, 6, 0.92), (52, -6, 1.0)):
        cv.save()
        cv.translate(ox, oy)
        cv.scale(sc, sc)
        path_fill(cv, poly([(-58, -8), (-42, -44), (8, -56), (60, -40), (74, -12), (40, 12), (-40, 14)]),
                  (150, 98, 54), 255, INKC, 6)
        path_fill(cv, poly([(-62, -10), (76, -14), (74, 14), (-56, 18)]), (92, 58, 34), 255, INKC, 5)
        curve_stroke(cv, (-12, -46), (-6, -28), (8, -22), INKC, 5, 220)
        curve_stroke(cv, (14, -48), (20, -30), (34, -24), INKC, 5, 220)
        cv.restore()
    cv.restore()


def draw_hoop(cv, x, y, r=74, s=1.0, rot=0.0, col=(196, 86, 58)):
    """Child's wooden hoop with a stick."""
    cv.save()
    cv.translate(x, y)
    cv.rotate(rot)
    cv.scale(s, s)
    p = P_fill(INKC)
    p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(22); cv.drawCircle(0, 0, r, p)
    p = P_fill(col)
    p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(12); cv.drawCircle(0, 0, r, p)
    for k in range(4):
        a = k * math.pi / 2 + 0.3
        stroke(cv, [(math.cos(a) * (r - 8), math.sin(a) * (r - 8)),
                    (math.cos(a) * (r + 8), math.sin(a) * (r + 8))], GOLD, 6, 230)
    stroke(cv, [(r * 0.72, r * 0.72), (r * 1.8, r * 1.25)], INKC, 14)
    stroke(cv, [(r * 0.72, r * 0.72), (r * 1.8, r * 1.25)], WOOD_LT, 7)
    cv.restore()


# ================================================================ backdrops
def bg_night_moor(cv, t, moon_x=820, moon_y=520, moon_r=118, sky_top=(26, 36, 66), sky_bot=(12, 16, 32)):
    grad_rect(cv, 0, 0, W, H, sky_top, sky_bot)
    # stars
    rng = random.Random(77)
    for k in range(70):
        sx, sy = rng.uniform(20, W - 20), rng.uniform(140, 1040)
        tw = 0.55 + 0.45 * math.sin(t * (1.2 + (k % 4) * 0.3) + k * 1.7)
        circle(cv, sx, sy, 2.0 + (k % 3), (236, 226, 196), int(70 + 110 * tw), None)
    # moon
    glow_ellipse(cv, moon_x, moon_y, moon_r * 2.4, moon_r * 2.4, (244, 222, 158), 42)
    circle(cv, moon_x, moon_y, moon_r, (238, 226, 190), 255, (196, 176, 132), 5)
    circle(cv, moon_x - moon_r * 0.26, moon_y - moon_r * 0.18, moon_r * 0.18, (222, 208, 172), 200, None)
    circle(cv, moon_x + moon_r * 0.22, moon_y + moon_r * 0.10, moon_r * 0.24, (224, 212, 174), 180, None)
    circle(cv, moon_x + moon_r * 0.40, moon_y - moon_r * 0.34, moon_r * 0.10, (220, 206, 170), 160, None)
    # far hills
    path_fill(cv, poly([(0, 1040), (0, 920), (150, 850), (320, 930), (470, 870), (640, 950),
                        (820, 880), (980, 930), (1080, 870), (1080, 1040)]), (30, 42, 66), 255, (14, 20, 36), 5)
    path_fill(cv, poly([(0, 1150), (0, 1030), (190, 990), (360, 1050), (560, 1000), (760, 1060),
                        (920, 1000), (1080, 1030), (1080, 1150)]), (22, 32, 54), 255, (10, 14, 28), 5)
    # mist
    draw_fog_band(cv, t, 1120, h=150, a=42, col=(130, 150, 184), seed=4, speed=14.0)
    # ground
    grad_rect(cv, 0, 1280, W, H - 1280, (30, 38, 58), (10, 12, 22))
    stroke(cv, [(0, 1284), (W, 1284)], (72, 88, 122), 5, 140)
    draw_fog_band(cv, t, 1250, h=120, a=30, col=(150, 166, 194), seed=9, speed=20.0)
    # grass tufts along foreground ridge
    rng = random.Random(31)
    for k in range(26):
        gx = rng.uniform(0, W)
        gy = 1372 + rng.uniform(-8, 20)
        hgt = rng.uniform(16, 34)
        for j in (-1, 0, 1):
            curve_stroke(cv, (gx + j * 7, gy), (gx + j * 10 + 4, gy - hgt * 0.6), (gx + j * 12, gy - hgt),
                         (8, 12, 22), 5, 230)


def bg_meadow_day(cv, t):
    grad_rect(cv, 0, 0, W, 1300, (112, 156, 198), (212, 218, 204))
    glow_ellipse(cv, 835, 545, 360, 360, (255, 226, 150), 46)
    draw_sun(cv, 835, 545, 92, t)
    draw_clouds(cv, t, 260, 700, n=4, col=(246, 242, 228), a=170, seed=3, speed=14.0)
    # distant hills
    path_fill(cv, poly([(0, 1120), (0, 960), (170, 880), (360, 980), (560, 900), (760, 990),
                        (940, 910), (1080, 950), (1080, 1120)]), (112, 142, 120), 255, (58, 82, 70), 5)
    path_fill(cv, poly([(0, 1230), (0, 1070), (220, 1020), (420, 1100), (640, 1040), (860, 1110),
                        (1080, 1060), (1080, 1230)]), (84, 122, 98), 255, (46, 72, 58), 5)
    # meadow
    grad_rect(cv, 0, 1190, W, H - 1190, (104, 142, 92), (44, 74, 50))
    # fence posts in the back
    for k in range(9):
        fx = 40 + k * 128
        rect(cv, fx, 1130, 20, 120, (106, 78, 52), 255, INKC, 5)
        stroke(cv, [(fx, 1160), (fx + 128, 1160)], INKC, 10, 220)
        stroke(cv, [(fx, 1160), (fx + 128, 1160)], (146, 108, 70), 5, 240)
    # flowers & grass
    rng = random.Random(1764)
    for k in range(46):
        gx = rng.uniform(20, W - 20)
        gy = rng.uniform(1300, 1520)
        if k % 3 == 0:
            circle(cv, gx, gy, 7, (250, 236, 190) if k % 2 else (246, 190, 170), 235, INKC, 3)
            circle(cv, gx, gy, 3, GOLD, 235, None)
        else:
            hgt = rng.uniform(14, 26)
            for j in (-1, 1):
                curve_stroke(cv, (gx, gy), (gx + j * 6, gy - hgt * 0.6), (gx + j * 12, gy - hgt), (38, 70, 44), 5, 235)


def bg_forest_mist(cv, t):
    grad_rect(cv, 0, 0, W, H, (46, 66, 82), (14, 22, 34))
    glow_ellipse(cv, 300, 520, 520, 520, (196, 212, 204), 34)
    # far bare trunks
    rng = random.Random(52)
    for k in range(9):
        tx = 40 + k * 126 + rng.uniform(-22, 22)
        top = 180 + rng.uniform(0, 250)
        rrect(cv, tx - 14, top, 28, 1160 - top, 12, (42, 62, 76), 255, (18, 30, 42), 4)
        curve_stroke(cv, (tx, top + 150), (tx + 70, top + 60), (tx + 120, top + 40), (36, 54, 68), 14, 255)
        curve_stroke(cv, (tx, top + 230), (tx - 70, top + 150), (tx - 110, top + 120), (36, 54, 68), 12, 255)
    # ground
    grad_rect(cv, 0, 1210, W, H - 1210, (34, 54, 54), (10, 18, 24))
    stroke(cv, [(0, 1212), (W, 1212)], (74, 102, 102), 5, 170)
    draw_fog_band(cv, t, 1120, h=220, a=52, col=(168, 190, 192), seed=6, speed=16.0)
    # big near trunks at the edges
    for (tx, wdt, top) in ((48, 124, 60), (1008, 116, 140)):
        rrect(cv, tx - wdt / 2, top, wdt, 1280, 26, (16, 26, 34), 255, (6, 10, 16), 7)
        for k in range(4):
            yb = top + 240 + k * 160
            rrect(cv, tx - wdt / 2 + 16, yb, wdt - 32, 26, 10, (30, 44, 52), 120, None)
        # branches
        sgn = 1 if tx < 540 else -1
        curve_stroke(cv, (tx + sgn * wdt * 0.2, top + 250), (tx + sgn * 150, top + 190), (tx + sgn * 240, top + 200),
                     (12, 20, 28), 28, 255)
        curve_stroke(cv, (tx + sgn * wdt * 0.2, top + 390), (tx + sgn * 130, top + 310), (tx + sgn * 200, top + 260),
                     (12, 20, 28), 22, 255)
    # foreground grass
    rng = random.Random(63)
    for k in range(26):
        gx = rng.uniform(0, W)
        for j in (-1, 0, 1):
            curve_stroke(cv, (gx + j * 8, 1430), (gx + j * 12 + 4, 1380), (gx + j * 14, 1340), (8, 14, 22), 6, 240)


def bg_village_square(cv, t, warm=False, night=False):
    if night:
        grad_rect(cv, 0, 0, W, 1300, (18, 26, 48), (36, 42, 60))
        rng = random.Random(88)
        for k in range(46):
            circle(cv, rng.uniform(20, W - 20), rng.uniform(150, 820), 2 + (k % 3), (232, 224, 196), int(80 + 80 * (0.5 + 0.5 * math.sin(t * 1.4 + k))), None)
        glow_ellipse(cv, 540, 1080, 540, 300, (244, 190, 110), 30)
    elif warm:
        grad_rect(cv, 0, 0, W, 1300, (90, 70, 98), (228, 160, 104))
        glow_ellipse(cv, 540, 1150, 560, 320, (255, 204, 120), 56)
    else:
        grad_rect(cv, 0, 0, W, 1300, (74, 96, 126), (176, 176, 164))
        glow_ellipse(cv, 540, 1100, 500, 300, (230, 220, 190), 32)
    # church steeple in the distance
    path_fill(cv, poly([(450, 1210), (450, 760), (540, 610), (630, 760), (630, 1210)]), (58, 66, 88), 255, (28, 32, 48), 6)
    rect(cv, 530, 540, 20, 84, (58, 66, 88), 255, (28, 32, 48), 5)
    circle(cv, 540, 536, 10, GOLD, 230, None)
    circle(cv, 540, 880, 34, (232, 200, 122) if (warm or night) else (64, 76, 98), 255, (28, 32, 48), 5)
    # stone houses left & right, stepping back
    house_t = 0.0 if not night else t
    draw_house(cv, 168, 1272, 310, 330, t, wall=(196, 180, 148), roof=(98, 60, 52), lit=(warm or night), seed=2)
    draw_house(cv, 900, 1272, 320, 350, t, wall=(184, 168, 138), roof=(88, 54, 48), lit=(warm or night), seed=5)
    draw_house(cv, 332, 1215, 220, 240, t, wall=(206, 190, 160), roof=(106, 66, 56), lit=(warm or night), seed=8)
    draw_house(cv, 742, 1215, 230, 250, t, wall=(190, 176, 148), roof=(92, 58, 50), lit=(warm or night), seed=11)
    # cobbled square
    grad_rect(cv, 0, 1250, W, H - 1250, (70, 72, 82) if not night else (36, 40, 54), (28, 30, 40) if not night else (12, 14, 24))
    stroke(cv, [(0, 1254), (W, 1254)], (150, 140, 120), 6, 190)
    rng = random.Random(1764)
    for r in range(7):
        yy = 1280 + r * 62
        stroke(cv, [(0, yy), (W, yy)], (16, 18, 28), 4, 150)
        off = 0 if r % 2 == 0 else 58
        for c in range(10):
            xx = off + c * 118
            rrect(cv, xx + 5, yy + 5, 104, 48, 10,
                  rng.choice([(84, 86, 96), (76, 78, 88), (92, 94, 104)]) if not night else rng.choice([(48, 52, 68), (42, 46, 60), (54, 58, 74)]),
                  160, (20, 22, 32), 3)


def bg_court_hall(cv, t):
    grad_rect(cv, 0, 0, W, 1250, (92, 30, 38), (38, 14, 22))
    glow_ellipse(cv, 540, 560, 560, 520, (255, 204, 130), 34)
    # side curtains
    for side in (-1, 1):
        x0 = 0 if side < 0 else W - 200
        for k in range(4):
            xx = x0 + k * 50
            grad_rect(cv, xx, 0, 50, 1220, (126, 36, 46), (58, 14, 24), 255, False)
            stroke(cv, [(xx, 0), (xx, 1220)], (38, 8, 16), 5, 210)
    # gold pilasters
    for px in (46, 982):
        rect(cv, px, 230, 56, 960, (122, 88, 44), 255, INKC, 6)
        rect(cv, px + 8, 250, 14, 920, (196, 150, 78), 160, None)
        rect(cv, px - 10, 210, 76, 34, GOLD, 255, INKC, 5)
        rect(cv, px - 10, 1176, 76, 40, GOLD_D, 255, INKC, 5)
    # swagged valance
    sw = skia.Path()
    sw.moveTo(0, 0); sw.lineTo(W, 0); sw.lineTo(W, 190)
    for k in range(4):
        x1 = W - k * 270; x0 = x1 - 270
        sw.quadTo((x0 + x1) / 2, 248, x0, 190)
    sw.close()
    path_fill(cv, sw, (112, 32, 42), 255, (40, 10, 18), 6)
    for k in range(4):
        circle(cv, k * 270 + 135, 196, 10, GOLD, 235, None)
        stroke(cv, [(k * 270 - 24, 170), (k * 270 + 24, 170)], GOLD_D, 5, 150)
    # back wall panels with gold fleur motifs
    for px in (270, 810):
        rrect(cv, px - 150, 380, 300, 560, 24, (64, 20, 30), 255, GOLD_D, 6)
        rrect(cv, px - 130, 400, 260, 520, 16, (78, 26, 36), 255, (140, 100, 52), 3)
        # simplified fleur-de-lis
        ellipse(cv, px, 620, 24, 70, GOLD, 200, INKC, 4)
        curve_stroke(cv, (px, 660), (px - 80, 590), (px - 54, 540), GOLD, 16, 200)
        curve_stroke(cv, (px, 660), (px + 80, 590), (px + 54, 540), GOLD, 16, 200)
        rrect(cv, px - 44, 680, 88, 18, 8, GOLD, 200, INKC, 3)
        path_fill(cv, poly([(px, 704), (px + 18, 750), (px, 780), (px - 18, 750)]), GOLD, 200, INKC, 3)
    # checker floor in perspective
    grad_rect(cv, 0, 1200, W, H - 1200, (54, 34, 40), (18, 12, 20))
    hy = 1200.0
    rows = 8
    ys = [hy + (H - hy) * (i / rows) ** 1.2 for i in range(rows + 1)]
    for r in range(rows):
        y0, y1 = ys[r], ys[r + 1]
        p0 = 0.35 + 0.65 * r / rows; p1 = 0.35 + 0.65 * (r + 1) / rows
        for c in range(8):
            u0 = (c - 4) / 4.0; u1 = (c - 3) / 4.0
            col = (226, 212, 184) if (c + r) % 2 == 0 else (52, 32, 40)
            path_fill(cv, poly([(CX + u0 * 640 * p0, y0), (CX + u1 * 640 * p0, y0),
                                (CX + u1 * 640 * p1, y1), (CX + u0 * 640 * p1, y1)]), col, 255, (24, 14, 20), 3)
    stroke(cv, [(0, 1200), (W, 1200)], (160, 124, 64), 7, 220)


# ================================================================ map, tally, court props
_FR_HX = [(-112, -170), (38, -198), (150, -86), (122, 42), (64, 172), (-62, 152), (-152, 22), (-140, -92)]


def draw_france_map(cv, cx, cy, s=1.0, t=0.0, marks=0, alpha=255, label=True):
    """Friendly hexagon-ish parchment map of France with the Gévaudan region marked."""
    cv.save()
    cv.translate(cx, cy)
    cv.scale(s, s)
    pts = [(x, y) for x, y in _FR_HX]
    path_fill(cv, poly(pts), (224, 210, 176), alpha, INKC, 9)
    # inner coast lines
    path_fill(cv, poly([(-90, -130), (16, -154), (112, -74), (92, 24), (46, 130), (-46, 118), (-112, 10), (-104, -64)]),
              (236, 224, 192), alpha, (150, 130, 96), 3)
    # region boundary hint in the south-center
    curve_stroke(cv, (-18, 58), (42, 30), (96, 78), (150, 90, 110), 4, int(alpha * .7))
    curve_stroke(cv, (96, 78), (76, 126), (28, 126), (150, 90, 110), 4, int(alpha * .7))
    # Gévaudan mark
    gx, gy = 56, 80
    if marks > 0:
        for k in range(min(marks, 18)):
            rng = random.Random(900 + k)
            mx = gx + rng.uniform(-96, 84)
            my = gy + rng.uniform(-92, 62)
            ang = rng.uniform(-0.6, 0.6)
            ln = rng.uniform(16, 28)
            stroke(cv, [(mx - math.cos(ang) * ln, my - math.sin(ang) * ln),
                        (mx + math.cos(ang) * ln, my + math.sin(ang) * ln)], RUST, 7, int(alpha * .9))
            stroke(cv, [(mx - math.cos(ang + 0.8) * ln * .7, my - math.sin(ang + 0.8) * ln * .7),
                        (mx + math.cos(ang + 0.8) * ln * .7, my + math.sin(ang + 0.8) * ln * .7)], RUST, 6, int(alpha * .8))
    # marker glow + dot
    glow_ellipse(cv, gx, gy, 80, 80, (232, 96, 62), 60)
    circle(cv, gx, gy, 17, RUST, alpha, INKC, 5)
    circle(cv, gx, gy, 6, GOLD_LT, alpha, None)
    if label:
        stroke(cv, [(gx + 12, gy - 8), (gx + 50, gy - 58), (gx + 86, gy - 62)], INKC, 5, alpha)
        draw_text(cv, "GÉVAUDAN", ELITE, 26, gx + 90, gy - 54, INKC, alpha, "left")
        draw_text(cv, "FRANCE", PLAY_XB, 34, -112, -128, (150, 110, 70), alpha, "left")
    # compass rose
    star4(cv, -112, 86, 30, GOLD_D, alpha, 0.0, INKC)
    star4(cv, -112, 86, 14, RUST, alpha, 0.0, None)
    cv.restore()


def draw_tally_bundle(cv, x, y, s=1.0, done=5, col=RUST, alpha=255):
    """One 5-stroke tally bundle (4 uprights + diagonal); done in 0..5."""
    if done <= 0:
        return
    for k in range(min(4, done)):
        stroke(cv, [(x + k * 15 * s, y), (x + (k * 15 + 5) * s, y + 74 * s)], col, 8, alpha)
    if done >= 5:
        stroke(cv, [(x - 10 * s, y + 58 * s), (x + 62 * s, y + 14 * s)], col, 8, alpha)


def draw_tally_board(cv, cx, cy, w, h, progress, t=0.0, cols=4, rows=5, col=RUST, seed=41):
    """Dark slate tally board; progress 0..1 fills 20 five-stroke bundles = 100 strikes."""
    draw_torn_panel(cv, cx, cy, w, h, 1.2, seed=seed, fill=(48, 54, 70), fill2=(26, 30, 44),
                    outline=GOLD_D, ow=6.0, amp=5.0)
    draw_tracked(cv, "STRIKES", ELITE, 30, cx, cy - h / 2 + 54, GOLD_LT, 235, 6, "center")
    total = max(0.0, min(20.0, progress * 20.0))
    gx0 = cx - (cols - 1) * 72 / 2 - 36
    gy0 = cy - h / 2 + 118
    gapx, gapy = 92, 88
    for g in range(cols * rows):
        c = g % cols
        r = g // cols
        done = int(max(0.0, min(5.0, (total - g) * 5.0)))
        draw_tally_bundle(cv, gx0 + c * gapx, gy0 + r * gapy, s=0.9, done=done, col=col, alpha=245)


def draw_status_tag(cv, text, cx, cy, w, h, sc=1.0, rot=0.0, fill=(196, 52, 44), border=GOLD_LT,
                    fg=CREAM, fsize=46, fname=BANGERS, seed=17):
    if sc <= 0.02:
        return
    plaque_panel(cv, cx, cy, w, h, [(text, fname, fsize, fg, fsize * 0.34)],
                 rot=rot, seed=seed, sc=sc, fill=fill, fill2=tuple(int(c * 0.72) for c in fill),
                 border=border, amp=4.0, tape=False)
