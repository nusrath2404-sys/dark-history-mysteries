#!/usr/bin/env python3
"""Short 1 music, fast VO cut (am_onyx 1.2): same score plan, re-timed to the 22.09 s timeline."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from score_lib import *
from promo_timings import OUT_DUR as DUR, OUT_CUTS as C, S1, S2, S3, S4, S5, S6, S7, EC, unwarp as T
M = music


def build_music():
    # ---- S1 hook (0.00-3.93): dusty minor stride under the NOT A WOLF tableau
    stride(M, 0.03, 3.78, "D2", "A2",
           [("D4", "F4", "A4"), ("Bb3", "D4", "F4"), ("G3", "Bb3", "D4"), ("A3", "C#4", "E4")],
           gain=.155, chord_gain=.038)
    melody(M, 0.10, ["D5", "F5", "A5", None, "G5", "F5", "E5", "D5", "C5", "D5"], gain=.085, step=.36)

    # ---- S2 stalker (3.93-6.58): sneaky muted bass + sparse pizzi question motif
    bass_line(M, 3.95, 6.54, "D2", "A2", gain=.105, pattern=(1, 0, 0, 1, 0, 0, 1, 0), step=B8 * 0.83)
    melody(M, 4.06, ["A4", None, "Bb4", None, "A4", None, "F#4", None, "G4", None, "A4", None, "C#5"],
           gain=.070, step=.20, bright=.30)
    pad(M, [NOTE["D3"], NOTE["A3"]], 3.93, 6.58, .032, fade=.30)

    # ---- S3 shepherds (6.58-8.00): SOBER — low pad + one quiet bell
    pad(M, [NOTE["D3"], NOTE["A3"], NOTE["F3"]], 6.58, 8.00, .066, fade=.18)
    place(M, bell(NOTE["D4"], 1.4, .070, 3.4), T(S3["tag"]))

    # ---- S4 children (8.00-9.59): SOBER — low pad + one lower bell
    pad(M, [NOTE["D3"], NOTE["F3"], NOTE["C4"]], 8.00, 9.59, .062, fade=.16)
    place(M, bell(NOTE["A3"], 1.4, .064, 3.2), T(S4["tag"]))

    # ---- S5 broad daylight (9.59-11.33): bright brassy alarm, imp pops in
    stride(M, 9.59, 11.31, "G2", "D3",
           [("G3", "B3", "D4"), ("C4", "E4", "G4"), ("G3", "B3", "D4"), ("D4", "F#4", "A4")],
           gain=.155, chord_gain=.040)
    melody(M, 9.61, ["G4", "B4", "D5", "G5", "F#5", "D5", "B4", "G4", "A4", "C5", "E5", "A5"],
           gain=.095, step=.132, bright=.50)

    # ---- S6 tally (11.33-14.53): driving ticking pulse, builds to the 100+ slam
    bass_line(M, 11.35, 14.47, "D2", "A2", gain=.115, pattern=(1, 0, 1, 1, 0, 1, 1, 0), step=B8 * 0.80)
    hat(M, 11.35, 14.47, gain=.026)
    melody(M, 11.44, ["D4", "D4", "F4", "D4", "A4", "D4", "F4", "D4"] * 3, gain=.060, step=.148, bright=.32)
    pad(M, [NOTE["D3"], NOTE["A3"]], 11.35, T(S6["slam"]), .044, fade=.24)
    stab(M, T(S6["slam"]), ("D4", "F#4", "A4", "D5"), .085, .30, .50)
    place(M, upright(NOTE["D2"], .50, .22, 6.5), T(S6["slam"]))
    melody(M, T(16.08), ["D5", "F5", "A5", "G5", "F5", "E5"], gain=.075, step=.22, bright=.38)

    # ---- S7 true story / 250+ years later (14.53-19.83): noble pad, bells, slow theme
    pad(M, [NOTE["D3"], NOTE["A3"], NOTE["F3"]], 14.56, 19.79, .060, fade=.42)
    for tt in (17.94, 20.10, 21.20, 23.30):
        place(M, bell(NOTE["D4"], 1.4, .070, 3.4), T(tt))
    melody(M, T(18.12), ["D5", "F5", "A5", "D6", None, "A5", "F5", "G5", "A5"], gain=.090, step=.252, bright=.36)
    stab(M, T(S7["banner"]), ("A3", "C#4", "E4", "A4"), .075, .26, .46)
    place(M, upright(NOTE["A2"], .45, .18, 6.5), T(S7["banner"]))

    # ---- S8 loop hook (19.83-22.09): the opening stride returns
    stride(M, 19.86, 22.03, "D2", "A2",
           [("D4", "F4", "A4"), ("Bb3", "D4", "F4"), ("G3", "Bb3", "D4"), ("A3", "C#4", "E4")],
           gain=.145, chord_gain=.036)
    melody(M, 19.92, ["D5", "F5", "A5", None, "G5", "F5", "E5", "D5"], gain=.080, step=.21)
