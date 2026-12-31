#!/usr/bin/env python3
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from score_lib import *
from promo_timings import CUTS, S1, S2, S3, S4, S5, S6, S7, EC
S = sfx


def build_sfx():
    # ---- S1 hook: soft low thump as the VO opens (not at t=0 -> clean loop seam)
    thud(0.22, .16, 110, 48, .16)

    # ---- S2 identified: page wipe, IDENTIFIED AS THE BEAST pops, magnifier
    whoosh(3.96, .28, .13, lp=40)
    paper_flap(4.10, .10)
    pop(S2["tag"], 240, 74, .16, .26)
    pop(S2["mag"], 300, 86, .14, .24)

    # ---- S3 court: TAKEN TO THE KING lands, wolf pops onto the pedestal, plaque
    whoosh(6.34, .28, .13, lp=42)
    stamp_thud(S3["ribbon"], .34)
    ding(S3["king"], "G4", .12, 1.6, 3.0)
    pop(S3["wolf"], 220, 70, .16, .26)
    pop(S3["tag"], 250, 80, .14, .24)

    # ---- S4 Antoine celebrated: medal ding, imp springs up, confetti sparkle
    whoosh(10.20, .28, .13, lp=42)
    pop(S4["ribbon"], 240, 78, .16, .28)
    ding(S4["medal"], "D5", .16, 1.4, 3.4)
    pop(S4["imp"], 220, 70, .16, .30)
    boing(S4["imp"] + .05, .10, 190, 320, 8.5, .26)
    sparkle(S4["confetti"] + .10, names=("D6", "F#6", "A6", "D6"), step=.07, gain=.10, dur=.6)

    # ---- S5 poems: sheet flap, ribbon, imp, quill scratches
    whoosh(11.84, .26, .11, lp=46)
    paper_flap(S5["sheet"], .12)
    pop(S5["ribbon"], 250, 80, .15, .25)
    pop(S5["imp"], 220, 72, .15, .27)
    for k in range(5):
        tick(S5["quill"] + .12 + k * .22, .045)
    ding(S5["quill"] + .02, "A4", .10, 1.6, 3.6)

    # ---- S6 nightmare over: banner lands, bell, imp + PHEW! bubble
    whoosh(13.86, .28, .13, lp=40)
    stamp_thud(S6["ribbon"], .32)
    ding(S6["ribbon"], "G4", .15, 1.8, 3.2)
    pop(S6["ribbon2"], 280, 90, .14, .22)
    pop(S6["imp"], 220, 74, .15, .28)
    boing(S6["imp"] + .05, .10, 190, 330, 8.0, .24)
    pop(S6["bubble_in"], 320, 120, .13, .22)

    # ---- S7 IT WAS NOT. / WRONG / THE ATTACKS CONTINUED. (sober, heavy)
    whoosh(17.32, .30, .14, lp=34)
    stamp_thud(S7["not_"], .55)
    thud(S7["not_"], .26, 150, 46, .20)
    stamp_thud(S7["wrong"], .48)
    stamp_thud(S7["attacks"], .44)
    thud(S7["attacks"], .20, 140, 48, .18)

    # ---- S8 loop: wipe back into the hook tableau, soft bell
    whoosh(20.06, .28, .12, lp=38)
    ding(EC["loop"] + .02, "D4", .09, 1.8, 3.0)
