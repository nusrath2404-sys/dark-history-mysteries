#!/usr/bin/env python3
"""Rubber-hose toon scenes for Beast of Gévaudan Short 2 (1080x1920, 24.17 s).

Story beats follow the locked VO only, no invented facts or numbers:
  hook -> identified -> taken to the King, stuffed, displayed at court ->
  Antoine celebrated -> poems written about him -> the nightmare was over ->
  IT WAS NOT. / the attacks continued -> loop hook.

Tone rule: the hook, identification, court display and the "It was not. / attacks
continued" beats are sober — no imp, no bunting, no slapstick. The imp only appears
on the celebration beats (Antoine, poems) and the relief beat (nightmare over).
"""
import math, random
import skia
from promo_lib import *
from camera_rig import *
import promo_timings as TM
from beast_lib import *

S2, S3, S4, S5, S6, S7 = TM.S2, TM.S3, TM.S4, TM.S5, TM.S6, TM.S7


# ============================================================ small helpers
def _trestle(cv, cx, cy, w=470, scale=1.0, top_col=None):
    """Wooden trestle slab; (cx, cy) = centre of the top surface."""
    top_col = top_col or WOOD_LT
    for sgn in (-1, 1):
        lx = cx + sgn * (w * 0.33)
        stroke(cv, [(lx, cy + 6), (lx - sgn * 28, cy + 232 * scale)], INKC, 36)
        stroke(cv, [(lx, cy + 6), (lx - sgn * 28, cy + 232 * scale)], WOOD_DK, 23)
    stroke(cv, [(cx - w * 0.29, cy + 142 * scale), (cx + w * 0.29, cy + 142 * scale)], INKC, 20)
    stroke(cv, [(cx - w * 0.29, cy + 142 * scale), (cx + w * 0.29, cy + 142 * scale)], WOOD, 11)
    rrect(cv, cx - w / 2, cy - 2, w, 32, 10, top_col, 255, INKC, 7)
    rrect(cv, cx - w / 2 + 12, cy + 5, w - 24, 8, 4, (210, 170, 116), 170, None)


def _periodic_mist(cv, ph, y, h, col, a, seed=0, n=6):
    rng = random.Random(seed)
    for k in range(n):
        bx = rng.uniform(80, W - 80)
        cy_ = y + (rng.random() - 0.5) * h
        rx = rng.uniform(190, 330)
        ry = rng.uniform(44, 78)
        px = bx + 42 * math.sin(ph + k * 1.31)
        ellipse(cv, px, cy_, rx, ry, col, a, None)


def _sober_tag(cv, text, cx, cy, w, h, t, t0, seed=21, fill=(46, 50, 68), fsize=42):
    sc = pop_scale(t, t0, 0.26)
    if sc <= 0.02:
        return
    plaque_panel(cv, cx, cy, w, h, [(text, ELITE, fsize, CREAM, 14, 8.0)], rot=-1.2, seed=seed, sc=sc,
                 fill=fill, fill2=tuple(int(c * 0.70) for c in fill), border=GOLD_D,
                 tape=False, amp=4.0)


def _stamp(cv, text, cx, cy, t, t0, rot=-10.0, size=96, w=440, h=176, seed=79):
    sc = pop_scale(t, t0, 0.20, over=2.3)
    if sc <= 0.02:
        return
    cv.save()
    cv.translate(cx, cy)
    cv.rotate(rot)
    cv.scale(0.72 + 0.28 * sc, 0.72 + 0.28 * sc)
    draw_torn_panel(cv, 0, 0, w, h, 0.0, seed=seed, fill=RUST, fill2=(126, 52, 32),
                    outline=CREAM, ow=7, amp=4.0)
    out_text(cv, text, PLAY_XB, size, 0, size * 0.35, CREAM, INKC, 8, "center")
    cv.restore()


# ============================================================ hook 2 (scene 1 + loop scene 8)
def _hook2_bg(cv, ph):
    """Blood-dusk night over Gévaudan; every motion is periodic in ph (2*pi)."""
    grad_rect(cv, 0, 0, W, H, (20, 24, 54), (70, 30, 38))
    rng = random.Random(120)
    for k in range(58):
        sx, sy = rng.uniform(18, W - 18), rng.uniform(130, 980)
        m = 1 + (k % 3)
        tw = 0.5 + 0.5 * math.sin(ph * m + k * 1.9)
        circle(cv, sx, sy, 2.0 + (k % 3), (236, 226, 196), int(45 + 120 * tw), None)
    # moon
    moon_x, moon_y, moon_r = 816, 596, 104
    glow_ellipse(cv, moon_x, moon_y, moon_r * 2.5, moon_r * 2.5, (242, 190, 126), int(32 + 10 * math.sin(ph)))
    circle(cv, moon_x, moon_y, moon_r, (240, 214, 166), 255, (190, 148, 102), 5)
    circle(cv, moon_x - 30, moon_y - 22, 20, (224, 196, 146), 210, None)
    circle(cv, moon_x + 26, moon_y + 12, 26, (226, 200, 150), 190, None)
    circle(cv, moon_x + 44, moon_y - 34, 11, (220, 192, 142), 170, None)
    # distant village roofs
    rng = random.Random(44)
    for k in range(7):
        hx = 60 + k * 152 + rng.randint(-20, 20)
        hw = rng.randint(96, 142)
        hh = rng.randint(62, 116)
        by = 1150
        rect(cv, hx - hw / 2, by - hh, hw, hh, (26, 24, 40), 255, None)
        path_fill(cv, poly([(hx - hw / 2 - 14, by - hh + 4), (hx, by - hh - rng.randint(36, 62)),
                            (hx + hw / 2 + 14, by - hh + 4)]), (20, 18, 34), 255, (12, 12, 24), 4)
        fl = int(140 + 70 * math.sin(ph * 2 + k * 1.3))
        rect(cv, hx - 10, by - hh + 26, 20, 26, (242, 190, 104), max(40, fl), None)
    # far hills
    path_fill(cv, poly([(0, 1250), (0, 1110), (140, 1060), (310, 1130), (470, 1070), (650, 1150),
                        (820, 1080), (990, 1120), (1080, 1060), (1080, 1250)]),
              (36, 34, 60), 255, (16, 16, 32), 5)
    _periodic_mist(cv, ph, 1180, 108, (150, 140, 180), 26, seed=14, n=5)
    # near moor ridge + ground
    grad_rect(cv, 0, 1300, W, H - 1300, (42, 36, 48), (12, 12, 22))
    path_fill(cv, poly([(0, 1330), (0, 1262), (190, 1228), (360, 1276), (560, 1244), (760, 1282),
                        (920, 1246), (1080, 1278), (1080, 1330)]),
              (30, 28, 44), 255, (12, 12, 24), 5)
    stroke(cv, [(0, 1374), (W, 1374)], (92, 80, 96), 4, 105)
    # grass tufts
    rng = random.Random(57)
    for k in range(20):
        gx = rng.uniform(0, W)
        gy = 1362 + rng.uniform(-6, 26)
        hgt = rng.uniform(16, 32)
        for j in (-1, 0, 1):
            curve_stroke(cv, (gx + j * 7, gy), (gx + j * 10 + 4, gy - hgt * .6),
                         (gx + j * 12, gy - hgt), (10, 12, 22), 5, 220)


def _hook(cv, lt):
    """Hook tableau. Periodic in lt with period LOOP_PERIOD, so lt=P equals lt=0."""
    ph = 2.0 * math.pi * lt / TM.LOOP_PERIOD
    _hook2_bg(cv, ph)
    # the Beast, alive, prowling the ridge behind the slab
    bs = 0.64
    ex, ey = 250 + 214 * bs, 1272 - 362 * bs
    glow_ellipse(cv, ex, ey, 98, 68, BEAST_EYE, int(30 + 14 * math.sin(ph * 2)))
    cv.save()
    cv.translate(250, 1272)
    cv.scale(bs, bs * (1.0 + 0.014 * math.sin(ph)))
    cv.translate(-250, -1272)
    beast(cv, 250, 1272, bs, 0.0, flip=1, pose="prowl", mouth="snarl", silhouette=True,
          eye_glow=0.88 + 0.12 * math.sin(ph * 2), bob=False)
    cv.restore()
    # trestle slab + dead wolf
    _trestle(cv, 688, 1254, 470, 1.0)
    draw_wolf_slab(cv, 688, 1248, 0.72, 0.0, stuffed=False, flip=1)
    # lantern resting on the left end of the slab (periodic glow)
    glow_ellipse(cv, 486, 1190, 190, 200, (255, 196, 96), int(46 + 16 * math.sin(ph + 0.8)))
    draw_lantern(cv, 486, 1082, 0.62, 0.0, lit=True, rot=4.0 * math.sin(ph))
    # onlookers (periodic bob only; nothing one-shot)
    bob1 = 3.2 * math.sin(ph + 0.7)
    cv.save()
    cv.translate(0, bob1)
    person(cv, 930, 1496, 0.50, 0.0, kind="marie", flip=-1, look=(-0.62, 0.22), mouth="frown",
           brows=-0.25, hr=(152, -300), bob=0.0)
    cv.restore()
    bob2 = 3.2 * math.sin(ph + 2.1)
    cv.save()
    cv.translate(0, bob2)
    person(cv, 150, 1500, 0.56, 0.0, kind="town_c", flip=1, look=(0.62, 0.2), mouth="flat",
           brows=-0.2, hr=(168, -276), bob=0.0)
    cv.restore()
    # 1764-style torn red tag (constant from frame 0 so the loop seam matches)
    rtag = -3.0 + 1.2 * math.sin(ph)
    draw_torn_panel(cv, 540, 314, 864, 236, rtag, seed=61, fill=RUST, fill2=(126, 52, 32),
                    outline=GOLD_LT, ow=7, amp=5.0)
    cv.save()
    cv.translate(540, 314)
    cv.rotate(rtag)
    out_text(cv, "THE KING'S HUNTER", PLAY_XB, 58, 0, -24, CREAM, INKC, 9, "center")
    out_text(cv, "WAS WRONG", PLAY_XB, 112, 0, 84, GOLD_LT, INKC, 11, "center")
    cv.restore()


def sc1(cv, t):
    _hook(cv, t)


def sc8(cv, t):
    _hook(cv, t - TM.CUTS[8])


# ============================================================ scene 2: identified as the beast
def sc2(cv, t):
    bg_village_square(cv, t, warm=False, night=True)
    cv.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), P_fill((8, 10, 24), 68))
    draw_fog_band(cv, t, 1320, h=170, a=30, col=(176, 178, 200), seed=5, speed=10.0)
    glow_ellipse(cv, 540, 1130, 380, 240, (255, 200, 120), 30)
    # closer trestle + wolf
    _trestle(cv, 540, 1168, 610, 0.98)
    draw_wolf_slab(cv, 540, 1162, 0.94, t, stuffed=False, flip=1)
    # magnifier hovering over the wolf's head
    msc = pop_scale(t, S2["mag"], 0.24)
    if msc > 0.02:
        aa = t - S2["mag"]
        draw_magnifier(cv, 742 + 12 * math.sin(aa * 2.0), 1024 + 8 * math.cos(aa * 2.6),
                       0.82 * msc, rot=-16 + 7 * math.sin(aa * 2.2))
    # Marie-Jeanne (left, pointing) and a survivor (right)
    person(cv, 224, 1478, 0.62, t, kind="marie", flip=1, look=(0.62, 0.2), mouth="flat",
           brows=-0.15, hr=(176, -296))
    person(cv, 866, 1478, 0.60, t, kind="town_c", flip=-1, look=(-0.62, 0.2), mouth="o",
           brows=0.25, hr=(156, -306))
    # lantern on a post at left
    stroke(cv, [(72, 1468), (72, 1040)], INKC, 22)
    stroke(cv, [(72, 1468), (72, 1040)], WOOD_DK, 13)
    stroke(cv, [(72, 1050), (150, 1050)], INKC, 14)
    draw_lantern(cv, 138, 1052, 0.62, t, lit=True, rot=5 * math.sin(t * 2.1))
    # IDENTIFIED AS / THE BEAST ribbon
    sc = pop_scale(t, S2["tag"], 0.26)
    if sc > 0.02:
        plaque_panel(cv, 540, 336, 830, 196,
                     [("IDENTIFIED AS", ELITE, 34, GOLD_LT, -16, 9.0),
                      ("THE BEAST", PLAY_XB, 84, CREAM, 58)],
                     rot=-1.4, seed=63, sc=sc, fill=RUST, fill2=(126, 52, 32),
                     border=GOLD_LT, tape=False, amp=4.5)


# ============================================================ scene 3: taken to the King, stuffed, displayed at court
def sc3(cv, t):
    bg_court_hall(cv, t)
    # ribbon: TAKEN TO THE KING
    sc = pop_scale(t, S3["ribbon"], 0.26)
    if sc > 0.02:
        plaque_panel(cv, 540, 322, 830, 114, [("TAKEN TO THE KING", PLAY_XB, 64, GOLD_LT, 22)],
                     rot=-1.4, seed=65, sc=sc, fill=NAVY, fill2=NAVY_DK, border=GOLD_LT,
                     tape=False, amp=4.0)
    # the King on the right, facing the displayed wolf
    draw_royal(cv, 812, 1440, 0.80, t, flip=-1, kind="judge", look=(-0.46, -0.04),
               mouth="smile", brows=0.12, hr=(156, -244), crown=True, scepter=True,
               phase=0.6, bob=1.0)
    # pedestal + stuffed wolf on the left
    rect(cv, 78, 1168, 480, 272, (56, 18, 28), 255, INKC, 7)
    rrect(cv, 96, 1186, 444, 236, 14, (76, 24, 34), 255, (140, 100, 52), 4)
    rrect(cv, 70, 1140, 496, 34, 9, (128, 92, 48), 255, INKC, 7)
    rrect(cv, 84, 1146, 468, 8, 4, (204, 158, 86), 170, None)
    wp = pop_scale(t, S3["wolf"], 0.28)
    if wp > 0.02:
        cv.save()
        cv.translate(318, 1136)
        cv.scale(wp, wp)
        cv.translate(-318, -1136)
        draw_wolf_slab(cv, 318, 1136, 0.80, t, stuffed=True, flip=1)
        cv.restore()
    # plaque on the pedestal: STUFFED / DISPLAYED AT COURT
    tp = pop_scale(t, S3["tag"], 0.26)
    if tp > 0.02:
        plaque_panel(cv, 318, 1294, 404, 102,
                     [("STUFFED", ELITE, 28, GOLD_LT, -8, 6.0),
                      ("DISPLAYED AT COURT", ELITE, 23, CREAM, 30, 3.5)],
                     rot=-0.8, seed=67, sc=tp, fill=NAVY, fill2=NAVY_DK, border=GOLD_LT,
                     tape=False, amp=3.5)


# ============================================================ scene 4: Antoine was celebrated
def sc4(cv, t):
    bg_village_square(cv, t, warm=False, night=False)
    draw_clouds(cv, t, 250, 480, n=3, col=(246, 242, 228), a=140, seed=6, speed=15.0)
    draw_sun(cv, 848, 452, 78, t)
    draw_confetti(cv, t, S4["confetti"], n=46, seed=9)
    # Antoine, modest hero on the left
    person(cv, 300, 1440, 0.80, t, kind="town_a", flip=1, look=(0.42, -0.06), mouth="grin",
           brows=0.25, hl=(-146, -232), hr=(152, -330))
    # the gold medallion
    mp = pop_scale(t, S4["medal"], 0.26)
    if mp > 0.02:
        draw_medallion(cv, 558, 902, 132, sc=mp, rot=-6 + 2.2 * math.sin(t * 1.9),
                       line1="ANTOINE", line2="CELEBRATED")
    # the imp cheering him on
    imp_rise(cv, 842, 1436, 0.76, t, S4["imp"], pose="cheer", look=(-0.52, -0.22),
             mouth="grin", brows=0.35, blink_seed=0.6)
    # ribbon
    sc = pop_scale(t, S4["ribbon"], 0.26)
    if sc > 0.02:
        plaque_panel(cv, 540, 322, 880, 116, [("ANTOINE WAS CELEBRATED", PLAY_XB, 56, GOLD_LT, 21)],
                     rot=-1.4, seed=69, sc=sc, fill=RUST, fill2=(126, 52, 32), border=GOLD_LT,
                     tape=False, amp=4.0)


# ============================================================ scene 5: poems were written about him
def _bg_desk(cv, t):
    grad_rect(cv, 0, 0, W, H, (60, 40, 32), (20, 14, 18))
    glow_ellipse(cv, 176, 1090, 300, 300, (255, 194, 108), int(44 + 6 * math.sin(t * 5.2)))
    grad_rect(cv, 0, 1310, W, H - 1310, (46, 30, 25), (14, 10, 14))
    for k in range(6):
        yy = 1336 + k * 96
        stroke(cv, [(0, yy), (W, yy)], (14, 10, 12), 5, 150)
        stroke(cv, [(0, yy + 6), (W, yy + 6)], (96, 66, 46), 3, 60)


def sc5(cv, t):
    _bg_desk(cv, t)
    # candle at left
    rrect(cv, 136, 1090, 52, 190, 10, (236, 224, 198), 255, INKC, 6)
    ellipse(cv, 162, 1092, 26, 8, (212, 198, 168), 255, INKC, 4)
    fl = 2.2 * math.sin(t * 9.0)
    path_fill(cv, poly([(140, 1086), (162, 1046 + fl), (184, 1086), (162, 1098)]), (250, 196, 92), 255, None)
    ellipse(cv, 162, 1080, 10, 20, (255, 238, 170), 235, None)
    # the poem sheet
    sp = pop_scale(t, S5["sheet"], 0.26)
    if sp > 0.02:
        cv.save()
        cv.translate(540, 880)
        cv.rotate(-1.5)
        cv.scale(sp, sp)
        draw_torn_panel(cv, 0, 0, 760, 820, 0.0, seed=73, fill=(244, 234, 208), fill2=(224, 208, 172),
                        outline=INKC, ow=7, amp=7.0, shadow=True)
        draw_tracked(cv, "ODE TO ANTOINE", PLAY_XB, 58, 0, -306, INKC, 255, 2.0, "center")
        stroke(cv, [(-250, -278), (250, -278)], GOLD_D, 6, 220)
        wp = clamp01((t - S5["quill"]) / 1.05)
        draw_ink_lines(cv, -296, -224, 592, 9, p=wp, col=(52, 40, 30), lh=58, seed=5)
        if wp > 0.82:
            sp2 = eob(clamp01((wp - 0.82) / 0.18), 1.9)
            cv.save(); cv.translate(214, 306); cv.scale(sp2, sp2); cv.rotate(-8)
            circle(cv, 0, 0, 46, RUST, 255, INKC, 5)
            circle(cv, 0, 0, 34, (224, 78, 62), 255, (126, 52, 32), 4)
            path_fill(cv, star_path(0, -16, 15, 6, 5, -math.pi / 2), CREAM, 255, INKC, 3)
            cv.restore()
        cv.restore()
    # inkwell at right front
    rrect(cv, 882, 1296, 96, 100, 14, (44, 52, 74), 255, INKC, 6)
    rrect(cv, 870, 1284, 120, 26, 8, (70, 80, 108), 255, INKC, 5)
    ellipse(cv, 930, 1286, 42, 10, (16, 18, 28), 255, None)
    # quill in the imp's hand, scribbling
    if t >= S5["quill"]:
        wr = (t - S5["quill"]) * 1.7
        draw_quill(cv, 612 + 46 * math.sin(wr * 4.2), 1150 + 8 * math.cos(wr * 3.1), 1.05,
                   rot=-20, t=t, write=wr)
    # the imp as poet
    imp_rise(cv, 848, 1436, 0.76, t, S5["imp"], pose="point", look=(-0.55, -0.12),
             mouth="grin", brows=0.3, blink_seed=0.2)
    # ribbon
    sc = pop_scale(t, S5["ribbon"], 0.26)
    if sc > 0.02:
        plaque_panel(cv, 540, 306, 900, 112, [("POEMS WRITTEN ABOUT HIM", PLAY_XB, 54, GOLD_LT, 21)],
                     rot=-1.3, seed=71, sc=sc, fill=NAVY, fill2=NAVY_DK, border=GOLD_LT,
                     tape=False, amp=4.0)


# ============================================================ scene 6: the nightmare was over
def sc6(cv, t):
    bg_village_square(cv, t, warm=True, night=False)
    draw_clouds(cv, t, 260, 470, n=3, col=(250, 224, 198), a=130, seed=9, speed=14.0)
    draw_confetti(cv, t, S6["confetti"], n=30, seed=13)
    # hanging bronze bell, left
    stroke(cv, [(116, 200), (116, 278)], INKC, 14)
    draw_bell(cv, 116, 278, 1.0, t, swing=9.0)
    # relieved villagers
    person(cv, 250, 1432, 0.72, t, kind="town_c", flip=1, look=(0.15, -0.22), mouth="grin",
           brows=0.25, hl=(-158, -416), hr=(158, -420), bob=1.0)
    person(cv, 506, 1442, 0.68, t, kind="town_d", flip=-1, look=(-0.15, -0.2), mouth="grin",
           brows=0.2, hl=(-160, -410), hr=(160, -404), phase=1.4)
    # the imp, relieved, thumbs up
    imp_rise(cv, 850, 1438, 0.74, t, S6["imp"], pose="thumbs", look=(-0.5, -0.12),
             mouth="grin", brows=0.25, blink_seed=0.7)
    bubble(cv, 686, 942, "PHEW!", t, S6["bubble_in"], S6["bubble_out"], tail=(150, 170),
           size=60, rot=-3.5, pad_x=34, pad_y=22)
    # two-line banner: THE NIGHTMARE / WAS OVER
    sc = pop_scale(t, S6["ribbon"], 0.26)
    if sc > 0.02:
        plaque_panel(cv, 540, 342, 830, 228,
                     [("THE NIGHTMARE", PLAY_XB, 66, CREAM, -22),
                      ("WAS OVER", PLAY_XB, 98, GOLD_LT, 84)],
                     rot=-1.3, seed=75, sc=sc, fill=RUST, fill2=(126, 52, 32),
                     border=GOLD_LT, tape=False, amp=4.5)


# ============================================================ scene 7: It was not. / the attacks continued.
def _storm_bg(cv, t):
    grad_rect(cv, 0, 0, W, H, (74, 20, 26), (14, 10, 20))
    glow_ellipse(cv, 760, 460, 380, 320, (226, 92, 68), 34)
    # storm clouds
    rng = random.Random(31)
    for k in range(7):
        cx_ = 90 + k * 158 + 18 * math.sin(t * 0.7 + k)
        cy_ = 190 + (k % 3) * 86
        ellipse(cv, cx_, cy_, 150, 54, (36, 18, 30), 230, None)
        ellipse(cv, cx_ + 40, cy_ - 22, 96, 40, (48, 22, 34), 200, None)
    # far ridge and pines
    path_fill(cv, poly([(0, 1320), (0, 1180), (160, 1130), (330, 1200), (520, 1150), (720, 1215),
                        (900, 1160), (1080, 1200), (1080, 1320)]),
              (28, 16, 26), 255, (10, 8, 14), 6)
    for k, (px, sc, sd) in enumerate(((96, 1.25, 1), (191, 0.9, 2), (876, 1.05, 3), (992, 1.3, 4))):
        draw_pine(cv, px, 1284, sc, t, col=(10, 10, 18), sway=1.4, seed=sd)
    _periodic_mist(cv, (t * 0.9) % (2 * math.pi), 1280, 150, (120, 76, 86), 22, seed=6, n=5)
    grad_rect(cv, 0, 1300, W, H - 1300, (34, 20, 26), (10, 8, 14))
    # driving rain
    rng = random.Random(73)
    for k in range(46):
        rx = rng.uniform(-40, W + 40)
        sp = rng.uniform(900, 1400)
        ry = (rng.uniform(0, 1500) + t * sp) % 1560 - 30
        ln = rng.uniform(26, 52)
        stroke(cv, [(rx - ry * 0.18, ry), (rx - (ry + ln) * 0.18, ry + ln)], (170, 170, 200), 3, 46 + (k % 3) * 10)


def _bolt(cv, t, t0, x0, x1, y0, y1):
    dt = t - t0
    if dt < 0 or dt > 0.20:
        return
    al = int(255 * (1 - dt / 0.20))
    pts = [(x0, y0), (x0 + (x1 - x0) * 0.22, y0 + (y1 - y0) * 0.24),
           (x0 + (x1 - x0) * 0.08, y0 + (y1 - y0) * 0.46),
           (x0 + (x1 - x0) * 0.42, y0 + (y1 - y0) * 0.62),
           (x0 + (x1 - x0) * 0.30, y0 + (y1 - y0) * 0.82), (x1, y1)]
    stroke(cv, pts, (255, 238, 190), 26, int(al * 0.30))
    stroke(cv, pts, GOLD_LT, 11, al)
    stroke(cv, pts, (255, 250, 230), 4, al)


def sc7(cv, t):
    _storm_bg(cv, t)
    # lightning flash on the two slams
    for tt in (S7["not_"], S7["wrong"]):
        if tt <= t < tt + 0.15:
            cv.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), P_fill((255, 240, 210), int(54 * (1 - (t - tt) / 0.15))))
    _bolt(cv, t, S7["not_"], 176, 92, 190, 740)
    _bolt(cv, t, S7["wrong"], 900, 980, 230, 700)
    # the Beast silhouette, huge, prowling left
    bs = 1.02
    ex, ey = 556 - 214 * bs, 1468 - 362 * bs
    glow_ellipse(cv, ex, ey, 130, 92, BEAST_EYE, int(52 + 16 * math.sin(t * 3.1)))
    beast(cv, 556, 1468, bs, t, flip=-1, pose="prowl", mouth="snarl", silhouette=True,
          eye_glow=0.92, bob=True)
    # IT WAS NOT.
    p = clamp01((t - S7["not_"]) / 0.22)
    if p > 0.0:
        sc = 0.62 + 0.38 * eob(p, 2.4)
        cv.save()
        cv.translate(540, 372)
        cv.scale(sc, sc)
        cv.rotate(-1.2)
        out_text(cv, "IT WAS NOT.", PLAY_XB, 124, 0, 44, CREAM, INKC, 18, "center")
        cv.restore()
    # WRONG stamp
    _stamp(cv, "WRONG", 720, 640, t, S7["wrong"], rot=-9.0, size=96, w=440, h=176, seed=79)
    # THE ATTACKS CONTINUED.
    sca = pop_scale(t, S7["attacks"], 0.26)
    if sca > 0.02:
        plaque_panel(cv, 540, 836, 900, 110, [("THE ATTACKS CONTINUED.", PLAY_XB, 54, CREAM, 21)],
                     rot=1.0, seed=81, sc=sca, fill=(30, 16, 20), fill2=(14, 8, 12),
                     border=RUST, tape=False, amp=4.0)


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
