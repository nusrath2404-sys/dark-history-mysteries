#!/usr/bin/env python3
"""Short 1 SFX, fast VO cut (am_onyx 1.2): same cue plan, placed via unwarp() on the 22.09 s timeline."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from score_lib import *
from promo_timings import OUT_DUR as DUR, OUT_CUTS as C, S1, S2, S3, S4, S5, S6, S7, EC, unwarp as T
S = sfx


def build_sfx():
    # ---- S1 hook: soft low thump under the tag as the VO opens (not at t=0)
    thud(0.18, .18, 110, 48, .16)

    # ---- S2 stalker: page wipe whoosh, three question-mark pops, magnifier sweep
    whoosh(C[2] - .22, .28, .13, lp=40)
    for k, tt in enumerate((S2["q1"], S2["q2"], S2["q3"])):
        pop(T(tt), 250 + k * 30, 76, .16, .26)
    whoosh(T(S2["mag"]), .30, .09, lp=52)

    # ---- S3 shepherds (SOBER): only a quiet page flap and a single soft bell
    paper_flap(C[3], .10)
    ding(T(S3["tag"]) + .02, "D4", .11, 2.0, 2.6)

    # ---- S4 children (SOBER): quiet page flap and a single lower bell
    paper_flap(C[4], .09)
    ding(T(S4["tag"]) + .02, "A3", .095, 2.0, 2.4)

    # ---- S5 broad daylight: sunlit sting, imp pops in (not a death beat)
    whoosh(C[5] - .20, .26, .13, lp=42)
    pop(T(S5["tag"]), 230, 72, .16, .28)
    pop(T(S5["imp"]), 220, 72, .16, .30)
    boing(T(S5["imp"]) + .05, .11, 190, 320, 8.5, .26)

    # ---- S6 tally: board lands, 100 strokes tick up, 100+ slams down
    stamp_thud(T(S6["board"]), .40)
    n = 20
    dt = (T(S6["count1"]) - T(S6["count0"])) / n
    for k in range(n):
        tick(T(S6["count0"]) + k * dt, .062 + (.022 if k % 5 == 4 else 0.0))
    stamp_thud(T(S6["slam"]), .50)
    thud(T(S6["slam"]), .26, 150, 52, .18)

    # ---- S7 true story title, banner land, mystery marks
    whoosh(C[7] - .05, .30, .12, lp=36)
    stamp_thud(T(S7["t1"]), .30)
    pop(T(S7["t2"]), 220, 70, .16, .25)
    pop(T(S7["t3"]), 260, 80, .16, .27)
    ding(T(S7["rule"]), "D4", .15, 1.6, 3.2)
    whoosh(T(S7["banner"]) - .20, .30, .20, lp=38)
    stamp_thud(T(S7["banner"]), .44)
    pop(T(S7["q1"]), 300, 90, .15, .26)
    pop(T(S7["q2"]), 340, 100, .15, .26)
    paper_flap(T(S7["mag"]), .12)

    # ---- S8 loop: wipe sound back into the hook tableau, soft bell
    whoosh(C[8] - .16, .28, .11, lp=40)
    ding(C[8] + .02, "D4", .09, 1.8, 3.0)
