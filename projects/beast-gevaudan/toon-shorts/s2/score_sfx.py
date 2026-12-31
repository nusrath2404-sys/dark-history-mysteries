#!/usr/bin/env python3
"""Short 2 SFX, fast VO cut (am_onyx 1.2): same cue plan, placed via unwarp() on the 20.74 s timeline."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from score_lib import *
from promo_timings import OUT_DUR as DUR, OUT_CUTS as C, S1, S2, S3, S4, S5, S6, S7, EC, unwarp as T
S = sfx


def build_sfx():
    # ---- S1 hook: soft low thump as the VO opens (not at t=0 -> clean loop seam)
    thud(0.18, .16, 110, 48, .16)

    # ---- S2 identified: page wipe, IDENTIFIED AS THE BEAST pops, magnifier
    whoosh(C[2] - .14, .28, .13, lp=40)
    paper_flap(C[2], .10)
    pop(T(S2["tag"]), 240, 74, .16, .26)
    pop(T(S2["mag"]), 300, 86, .14, .24)

    # ---- S3 court: TAKEN TO THE KING lands, wolf pops onto the pedestal, plaque
    whoosh(C[3] - .14, .28, .13, lp=42)
    stamp_thud(T(S3["ribbon"]), .34)
    ding(T(S3["king"]), "G4", .12, 1.6, 3.0)
    pop(T(S3["wolf"]), 220, 70, .16, .26)
    pop(T(S3["tag"]), 250, 80, .14, .24)

    # ---- S4 Antoine celebrated: medal ding, imp springs up, confetti sparkle
    whoosh(C[4] - .15, .28, .13, lp=42)
    pop(T(S4["ribbon"]), 240, 78, .16, .28)
    ding(T(S4["medal"]), "D5", .16, 1.4, 3.4)
    pop(T(S4["imp"]), 220, 70, .16, .30)
    boing(T(S4["imp"]) + .05, .10, 190, 320, 8.5, .26)
    sparkle(T(S4["confetti"]) + .10, names=("D6", "F#6", "A6", "D6"), step=.06, gain=.10, dur=.6)

    # ---- S5 poems: sheet flap, ribbon, imp, quill scratches
    whoosh(C[5] - .14, .26, .11, lp=46)
    paper_flap(T(S5["sheet"]), .12)
    pop(T(S5["ribbon"]), 250, 80, .15, .25)
    pop(T(S5["imp"]), 220, 72, .15, .27)
    for k in range(5):
        tick(T(S5["quill"]) + .12 + k * .185, .045)
    ding(T(S5["quill"]) + .02, "A4", .10, 1.6, 3.6)

    # ---- S6 nightmare over: banner lands, bell, imp + PHEW! bubble
    whoosh(C[6] - .14, .28, .13, lp=40)
    stamp_thud(T(S6["ribbon"]), .32)
    ding(T(S6["ribbon"]), "G4", .15, 1.8, 3.2)
    pop(T(S6["ribbon2"]), 280, 90, .14, .22)
    pop(T(S6["imp"]), 220, 74, .15, .28)
    boing(T(S6["imp"]) + .05, .10, 190, 330, 8.0, .24)
    pop(T(S6["bubble_in"]), 320, 120, .13, .22)

    # ---- S7 IT WAS NOT. / WRONG / THE ATTACKS CONTINUED. (sober, heavy)
    whoosh(C[7] - .13, .30, .14, lp=34)
    stamp_thud(T(S7["not_"]), .55)
    thud(T(S7["not_"]), .26, 150, 46, .20)
    stamp_thud(T(S7["wrong"]), .48)
    stamp_thud(T(S7["attacks"]), .44)
    thud(T(S7["attacks"]), .20, 140, 48, .18)

    # ---- S8 loop: wipe back into the hook tableau, soft bell
    whoosh(C[8] - .14, .28, .12, lp=38)
    ding(C[8] + .02, "D4", .09, 1.8, 3.0)
