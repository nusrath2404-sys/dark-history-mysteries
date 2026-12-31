#!/usr/bin/env python3
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from score_lib import *
from promo_timings import CUTS, S1, S2, S3, S4, S5, S6, S7, EC
S = sfx


def build_sfx():
    # ---- S1 hook: soft low thump under the tag as the VO opens (not at t=0)
    thud(0.25, .18, 110, 48, .16)

    # ---- S2 stalker: page wipe whoosh, three question-mark pops, magnifier sweep
    whoosh(4.30, .30, .13, lp=40)
    for k, tt in enumerate((S2["q1"], S2["q2"], S2["q3"])):
        pop(tt, 250 + k * 30, 76, .16, .26)
    whoosh(S2["mag"], .34, .09, lp=52)

    # ---- S3 shepherds (SOBER): only a quiet page flap and a single soft bell
    paper_flap(CUTS[3], .10)
    ding(S3["tag"] + .02, "D4", .11, 2.0, 2.6)

    # ---- S4 children (SOBER): quiet page flap and a single lower bell
    paper_flap(CUTS[4], .09)
    ding(S4["tag"] + .02, "A3", .095, 2.0, 2.4)

    # ---- S5 broad daylight: sunlit sting, imp pops in (not a death beat)
    whoosh(11.30, .26, .13, lp=42)
    pop(S5["tag"], 230, 72, .16, .28)
    pop(S5["imp"], 220, 72, .16, .30)
    boing(S5["imp"] + .05, .11, 190, 320, 8.5, .26)

    # ---- S6 tally: board lands, 100 strokes tick up, 100+ slams down
    stamp_thud(S6["board"], .40)
    n = 20
    dt = (S6["count1"] - S6["count0"]) / n
    for k in range(n):
        tick(S6["count0"] + k * dt, .062 + (.022 if k % 5 == 4 else 0.0))
    stamp_thud(S6["slam"], .50)
    thud(S6["slam"], .26, 150, 52, .18)

    # ---- S7 true story title, banner land, mystery marks
    whoosh(17.64, .30, .12, lp=36)
    stamp_thud(S7["t1"], .30)
    pop(S7["t2"], 220, 70, .16, .25)
    pop(S7["t3"], 260, 80, .16, .27)
    ding(S7["rule"], "D4", .15, 1.6, 3.2)
    whoosh(S7["banner"] - .20, .30, .20, lp=38)
    stamp_thud(S7["banner"], .44)
    pop(S7["q1"], 300, 90, .15, .26)
    pop(S7["q2"], 340, 100, .15, .26)
    paper_flap(S7["mag"], .12)

    # ---- S8 loop: wipe sound back into the hook tableau, soft bell
    whoosh(23.96, .28, .11, lp=40)
    ding(EC["loop"] + .02, "D4", .09, 1.8, 3.0)
