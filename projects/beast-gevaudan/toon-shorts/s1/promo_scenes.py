#!/usr/bin/env python3
"""Rubber-hose toon scenes for Beast of Gévaudan Short 1 (1080x1920, 27.0 s).

Tone rule: scenes 3 (shepherds), 4 (children) and 7 (true story / 250 years later)
are sober — no imp, no slapstick, no gags. The imp only reacts in scene 5
(broad daylight), which is not a death beat. No facts or numbers beyond the VO.
"""
import math, random
import skia
from promo_lib import *
from camera_rig import *
import promo_timings as TM
from beast_lib import *

S2, S3, S4, S5, S6, S7 = TM.S2, TM.S3, TM.S4, TM.S5, TM.S6, TM.S7


# ============================================================ small helpers
def _qmark_pop(cv, cx, cy, size, t, t0, col=GOLD_LT, rot=0.0, ph=0.0):
    sc = pop_scale(t, t0, 0.24)
    if sc <= 0.02:
        return
    yy = cy + 9 * math.sin((t - t0) * 2.6 + ph)
    cv.save()
    cv.translate(cx, yy)
    cv.rotate(rot + 6 * math.sin((t - t0) * 2.2 + ph))
    cv.scale(sc, sc)
    out_text(cv, "?", BANGERS, size, 0, size * 0.34, col, INKC, 11, "center")
    cv.restore()


def _sober_tag(cv, text, cx, cy, w, h, t, t0, seed=21, fill=(46, 50, 68)):
    """Slate documentary plaque for the sober beats (deliberately not a flashy red tag)."""
    sc = pop_scale(t, t0, 0.26)
    if sc <= 0.02:
        return
    plaque_panel(cv, cx, cy, w, h, [(text, ELITE, 42, CREAM, 14, 8.0)], rot=-1.2, seed=seed, sc=sc,
                 fill=fill, fill2=tuple(int(c * 0.70) for c in fill), border=GOLD_D,
                 tape=False, amp=4.0)


# ============================================================ hook (scene 1 + loop scene 8)
def _periodic_mist(cv, ph, y, h, col, a, seed=0, n=6):
    rng = random.Random(seed)
    for k in range(n):
        bx = rng.uniform(80, W - 80)
        cy_ = y + (rng.random() - 0.5) * h
        rx = rng.uniform(190, 330)
        ry = rng.uniform(44, 78)
        px = bx + 42 * math.sin(ph + k * 1.31)
        ellipse(cv, px, cy_, rx, ry, col, a, None)


def _hook_bg(cv, ph):
    """Night moor identical to bg_night_moor, but every motion is periodic in ph (2*pi)."""
    grad_rect(cv, 0, 0, W, H, (26, 36, 66), (12, 16, 32))
    rng = random.Random(77)
    for k in range(64):
        sx, sy = rng.uniform(20, W - 20), rng.uniform(140, 1040)
        m = 1 + (k % 3)
        tw = 0.5 + 0.5 * math.sin(ph * m + k * 1.7)
        circle(cv, sx, sy, 2.0 + (k % 3), (236, 226, 196), int(55 + 125 * tw), None)
    moon_x, moon_y, moon_r = 828, 486, 114
    glow_ellipse(cv, moon_x, moon_y, moon_r * 2.4, moon_r * 2.4, (244, 222, 158), int(38 + 8 * math.sin(ph)))
    circle(cv, moon_x, moon_y, moon_r, (238, 226, 190), 255, (196, 176, 132), 5)
    circle(cv, moon_x - moon_r * .26, moon_y - moon_r * .18, moon_r * .18, (222, 208, 172), 200, None)
    circle(cv, moon_x + moon_r * .22, moon_y + moon_r * .10, moon_r * .24, (224, 212, 174), 180, None)
    circle(cv, moon_x + moon_r * .40, moon_y - moon_r * .34, moon_r * .10, (220, 206, 170), 160, None)
    path_fill(cv, poly([(0, 1040), (0, 920), (150, 850), (320, 930), (470, 870), (640, 950),
                        (820, 880), (980, 930), (1080, 870), (1080, 1040)]),
              (30, 42, 66), 255, (14, 20, 36), 5)
    path_fill(cv, poly([(0, 1150), (0, 1030), (190, 990), (360, 1050), (560, 1000), (760, 1060),
                        (920, 1000), (1080, 1030), (1080, 1150)]),
              (22, 32, 54), 255, (10, 14, 28), 5)
    _periodic_mist(cv, ph, 1110, 130, (130, 150, 184), 36, seed=4)
    grad_rect(cv, 0, 1280, W, H - 1280, (30, 38, 58), (10, 12, 22))
    stroke(cv, [(0, 1284), (W, 1284)], (72, 88, 122), 5, 140)
    _periodic_mist(cv, ph, 1250, 110, (150, 166, 194), 26, seed=9)
    rng = random.Random(31)
    for k in range(26):
        gx = rng.uniform(0, W)
        gy = 1372 + rng.uniform(-8, 20)
        hgt = rng.uniform(16, 34)
        for j in (-1, 0, 1):
            curve_stroke(cv, (gx + j * 7, gy), (gx + j * 10 + 4, gy - hgt * 0.6),
                         (gx + j * 12, gy - hgt), (8, 12, 22), 5, 230)


def _hook(cv, lt):
    """Hook tableau. Periodic in lt with period LOOP_PERIOD, so lt=P equals lt=0."""
    ph = 2.0 * math.pi * lt / TM.LOOP_PERIOD
    _hook_bg(cv, ph)
    # France map with the Gévaudan pin — gently floats / tilts
    my = 694 + 5 * math.sin(ph)
    glow_ellipse(cv, 700, my, 280, 280, (255, 214, 150), int(22 + 8 * math.sin(ph)))
    cv.save()
    cv.translate(700, my)
    cv.rotate(1.4 * math.sin(ph))
    cv.translate(-700, -my)
    draw_france_map(cv, 700, my, 1.0, 0.0, marks=3, alpha=255, label=False)
    # cream label tag beside the pin so "GÉVAUDAN" reads on the dark sky
    px_, py_ = 700 + 56, my + 80
    stroke(cv, [(px_ + 18, py_ - 6), (804, my + 40)], INKC, 5, 255)
    draw_torn_panel(cv, 906, my + 34, 214, 62, 2.0, seed=44, fill=PAGE, fill2=PAGE_DK,
                    outline=INKC, ow=4.0, amp=3.5)
    draw_text(cv, "GÉVAUDAN", ELITE, 24, 906, my + 43, INKC, 255, "center")
    cv.restore()
    # Beast silhouette (breathing squash, pulsing eye glow)
    ex, ey = 400 + 206 * 1.04, 1410 - 348 * 1.04
    glow_ellipse(cv, ex, ey, 120, 86, BEAST_EYE, int(34 + 14 * math.sin(ph * 2)))
    cv.save()
    cv.translate(400, 1410)
    cv.scale(1.0, 1.0 + 0.012 * math.sin(ph))
    cv.translate(-400, -1410)
    beast(cv, 400, 1410, 1.04, 0.0, flip=1, pose="prowl", mouth="snarl", silhouette=True,
          eye_glow=0.90 + 0.10 * math.sin(ph * 2), bob=False)
    cv.restore()
    # NOT A WOLF tag — fully on from frame 0
    draw_status_tag(cv, "NOT A WOLF", 540, 322, 800, 156, sc=1.0,
                    rot=-4.0 + 1.3 * math.sin(ph), fill=RUST, fsize=84)


def sc1(cv, t):
    _hook(cv, t)


def sc8(cv, t):
    _hook(cv, t - TM.CUTS[8])


# ============================================================ scene 2: stalked, unidentified
def sc2(cv, t):
    bg_forest_mist(cv, t)
    # Beast prowling out of the mist, right side
    beast(cv, 720, 1372, 0.88, t, flip=1, pose="prowl", mouth="snarl", eyes="gold", look=(-0.42, 0.0))
    # floating question marks
    _qmark_pop(cv, 470, 560, 128, t, S2["q1"], GOLD_LT, -10, 0.0)
    _qmark_pop(cv, 640, 470, 108, t, S2["q2"], CREAM, 8, 1.0)
    _qmark_pop(cv, 852, 520, 112, t, S2["q3"], (232, 96, 62), -6, 2.0)
    # magnifying glass sweeps the dark
    msc = pop_scale(t, S2["mag"], 0.24)
    if msc > 0.02:
        aa = t - S2["mag"]
        draw_magnifier(cv, 430 + 40 * math.sin(aa * 1.9), 730 + 14 * math.cos(aa * 2.6),
                       0.95 * msc, rot=-20 + 8 * math.sin(aa * 2.2))
    # Nervous shepherd with a lantern, left side
    ps = 0.84
    px, py = 235, 1372
    by = math.sin(t * 2.3) * 4 * ps
    person(cv, px, py, ps, t, kind="town_b", flip=1, hl=(-88, -150), hr=(150, -292),
           look=(0.55, -0.05), mouth="o", brows=0.35, sweat=True)
    draw_lantern(cv, px + 150 * ps, py - 292 * ps + by, 0.66, t, lit=True, rot=6 * math.sin(t * 2.2))


# ============================================================ scene 3: SOBER — shepherds
def sc3(cv, t):
    bg_meadow_day(cv, t)
    cv.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), P_fill((10, 14, 26), 82))
    draw_fog_band(cv, t, 1170, h=210, a=30, col=(188, 194, 198), seed=5, speed=9.0)
    draw_ember_fall(cv, t, TM.CUTS[3], n=12, y0=360, col=(226, 214, 186))
    # two sheep, one still grazing, one looking up toward the crook
    draw_sheep(cv, 820, 1372, 0.60, t + 0.7, flip=-1, head_down=True)
    draw_sheep(cv, 665, 1372, 0.74, t, flip=-1, head_down=False)
    # planted crook with the shepherd's hat on its hook
    draw_crook(cv, 380, 1372, 0.92, rot=0.0)
    hpop = pop_scale(t, S3["hat"], 0.24)
    if hpop > 0.02:
        cv.save()
        cv.translate(432, 1034)
        cv.rotate(7 + 2 * math.sin(t * 1.8))
        cv.scale(0.62 * hpop, 0.62 * hpop)
        draw_shepherd_hat(cv, 0, 0, 1.0, 0.0)
        cv.restore()
    # unlit lantern resting on the ground
    draw_lantern(cv, 292, 1266, 0.60, t, lit=False, rot=0.0)
    _sober_tag(cv, "SHEPHERDS", 540, 380, 600, 122, t, S3["tag"], seed=23)


# ============================================================ scene 4: SOBER — children
def sc4(cv, t):
    bg_village_square(cv, t, warm=False, night=False)
    cv.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), P_fill((10, 14, 26), 88))
    draw_fog_band(cv, t, 1210, h=180, a=26, col=(184, 190, 196), seed=7, speed=8.0)
    draw_ember_fall(cv, t, TM.CUTS[4], n=10, y0=360, col=(226, 214, 186))
    # small wooden clogs on the cobbles
    cpop = pop_scale(t, S4["clogs"], 0.26)
    if cpop > 0.02:
        cv.save()
        cv.translate(390, 1348)
        cv.scale(cpop, cpop)
        cv.translate(-390, -1348)
        draw_clogs(cv, 390, 1348, 1.25, rot=-6)
        cv.restore()
    # child's hoop resting upright
    hpop = pop_scale(t, S4["hoop"], 0.26)
    if hpop > 0.02:
        cv.save()
        cv.translate(700, 1286)
        cv.scale(hpop, hpop)
        cv.translate(-700, -1286)
        draw_hoop(cv, 700, 1286, r=80, s=1.0, rot=-14)
        cv.restore()
    _sober_tag(cv, "CHILDREN", 540, 380, 560, 122, t, S4["tag"], seed=27, fill=(48, 48, 66))


# ============================================================ scene 5: broad daylight (not a death beat)
def sc5(cv, t):
    bg_village_square(cv, t, warm=False, night=False)
    draw_clouds(cv, t, 250, 520, n=3, col=(246, 242, 228), a=150, seed=8, speed=16.0)
    draw_sun(cv, 838, 470, 86, t)
    glow_ellipse(cv, 540, 980, 540, 340, (255, 224, 160), 26)
    sc = pop_scale(t, S5["tag"], 0.26)
    if sc > 0.02:
        draw_status_tag(cv, "BROAD DAYLIGHT", 540, 340, 820, 130, sc=sc, rot=-2.0,
                        fill=RUST, fsize=64, fname=PLAY_XB, seed=31)
    # the Beast in full colour, in the middle of a sunlit square
    beast(cv, 420, 1372, 0.86, t, flip=1, pose="prowl", mouth="open", eyes="gold", look=(0.35, 0.0))
    # the imp pops up — baffled, not laughing
    imp_rise(cv, 862, 1372, 0.80, t, S5["imp"], pose="point", look=(-0.62, -0.28),
             mouth="oh", brows=0.75, eyes="wide", sweat=True, blink_seed=0.4)
    bubble(cv, 660, 898, "IN DAYLIGHT?!", t, S5["bubble_in"], S5["bubble_out"],
           tail=(196, 128), size=54, rot=-4, pad_x=32, pad_y=22)


# ============================================================ scene 6: 100+ recorded strikes
def sc6(cv, t):
    grad_rect(cv, 0, 0, W, H, (34, 42, 62), (10, 14, 24))
    glow_ellipse(cv, 540, 760, 540, 430, (190, 160, 110), 24)
    woodcut_grain(cv, seed=8, a=20)
    broadsheet_frame(cv, t, GOLD_D)
    bpop = pop_scale(t, S6["board"], 0.28)
    if bpop > 0.02:
        plaque_panel(cv, 540, 300, 540, 104, [("1764 – 1767", PLAY_XB, 46, GOLD_LT, 14)],
                     rot=-1.2, seed=33, sc=bpop, fill=NAVY, fill2=NAVY_DK, border=GOLD,
                     tape=False, amp=4.0)
    prog = clamp01((t - S6["count0"]) / (S6["count1"] - S6["count0"]))
    scb = pop_scale(t, S6["board"], 0.26)
    if scb > 0.02:
        cv.save()
        cv.translate(540, 760)
        cv.scale(scb, scb)
        cv.translate(-540, -760)
        draw_tally_board(cv, 540, 760, 860, 560, prog, t)
        cv.restore()
    if t >= S6["slam"]:
        p = pop_scale(t, S6["slam"], 0.26)
        impact_star(cv, 540, 1290, t, S6["slam"], 260, col=GOLD_LT, dur=0.34, n=14)
        cv.save()
        cv.translate(540, 1290)
        cv.scale(p, p)
        cv.translate(-540, -1290)
        draw_torn_panel(cv, 540, 1290, 660, 230, -2, seed=47, fill=RUST, fill2=(126, 52, 32),
                        outline=GOLD_LT, ow=7, amp=5.0)
        out_text(cv, "100+", PLAY_XB, 136, 540, 1296, CREAM, INKC, 10, "center")
        draw_tracked(cv, "RECORDED STRIKES", ELITE, 26, 540, 1360, CREAM, 235, 4.0, "center")
        cv.restore()


# ============================================================ scene 7: true story -> 250+ years later (SOBER)
def _pop_title(cv, text, fname, size, cx, cy, fill, t, t0, ow=9):
    sc = pop_scale(t, t0, 0.26)
    if sc <= 0.02:
        return
    cv.save()
    cv.translate(cx, cy)
    cv.scale(sc, sc)
    cv.translate(-cx, -cy)
    if fname == ELITE:
        draw_tracked(cv, text, ELITE, size, cx, cy + size * 0.36, fill, 255, 7.0, "center")
    else:
        out_text(cv, text, fname, size, cx, cy + size * 0.35, fill, INKC, ow, "center")
    cv.restore()


def sc7(cv, t):
    bg_navy_rays(cv, t, ray_a=18, cy=820)
    broadsheet_frame(cv, t, GOLD_D)
    sparkle_field(cv, t, 16, 160, 1460, seed=5, a0=95)
    _pop_title(cv, "THE TRUE STORY OF", ELITE, 42, 540, 372, GOLD_LT, t, S7["t1"])
    _pop_title(cv, "BEAST OF", PLAY_XB, 116, 540, 500, CREAM, t, S7["t2"], ow=10)
    _pop_title(cv, "GÉVAUDAN", PLAY_XB, 150, 540, 648, GOLD_LT, t, S7["t3"], ow=12)
    if t >= S7["rule"]:
        q = clamp01((t - S7["rule"]) / 0.28)
        w = 250 * eob(q, 1.7)
        stroke(cv, [(540 - w, 748), (540 + w, 748)], GOLD_LT, 8, 230)
        stroke(cv, [(540 - w * .72, 766), (540 + w * .72, 766)], RUST, 5, 210)
    # Beast silhouette fades up under the title
    q = clamp01((t - S7["beast"]) / 0.45)
    if q > 0.01:
        al = int(255 * clamp01(q * 1.4))
        glow_ellipse(cv, 540, 1190, 300, 230, BEAST_EYE, int(26 * q))
        beast(cv, 540, 1424, 0.72, t, flip=1, pose="prowl", mouth="snarl", silhouette=True,
              eye_glow=q, alpha=al, shadow=False)
    # 250+ YEARS LATER banner replaces the middle of the title
    if t >= S7["banner"]:
        p = pop_scale(t, S7["banner"], 0.26)
        cv.save()
        cv.translate(540, 960)
        cv.scale(p, p)
        cv.translate(-540, -960)
        plaque_panel(cv, 540, 960, 880, 210,
                     [("250+ YEARS", PLAY_XB, 94, CREAM, -10), ("LATER", ELITE, 34, GOLD_LT, 58, 10.0)],
                     rot=-1.5, seed=57, sc=1.0, fill=RUST, fill2=(126, 52, 32),
                     border=GOLD_LT, tape=False, amp=5.0)
        cv.restore()
    # mystery marks + magnifier over the silhouette
    _qmark_pop(cv, 268, 1160, 110, t, S7["q1"], GOLD_LT, -10, 0.0)
    _qmark_pop(cv, 885, 1340, 96, t, S7["q2"], CREAM, 8, 1.2)
    msc = pop_scale(t, S7["mag"], 0.24)
    if msc > 0.02:
        aa = t - S7["mag"]
        draw_magnifier(cv, 800 + 10 * math.sin(aa * 2.0), 1120 + 8 * math.cos(aa * 2.4),
                       0.72 * msc, rot=-18 + 6 * math.sin(aa * 2.2))


# ============================================================ captions + scene router
def draw_captions(cv, t, caps):
    from promo_lib import draw_captions as dc
    dc(cv, t, caps)


def scene_at(t):
    if t < TM.CUTS[2]:
        return sc1
    if t < TM.CUTS[3]:
        return sc2
    if t < TM.CUTS[4]:
        return sc3
    if t < TM.CUTS[5]:
        return sc4
    if t < TM.CUTS[6]:
        return sc5
    if t < TM.CUTS[7]:
        return sc6
    if t < TM.CUTS[8]:
        return sc7
    return sc8
