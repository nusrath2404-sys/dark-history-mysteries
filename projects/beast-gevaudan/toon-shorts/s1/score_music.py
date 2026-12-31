#!/usr/bin/env python3
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from score_lib import *
from promo_timings import DUR, CUTS, S1, S2, S3, S4, S5, S6, S7, EC
M = music


def build_music():
    # ---- S1 hook (0.00-4.45): dusty minor stride under the NOT A WOLF tableau
    stride(M, 0.04, 4.42, "D2", "A2",
           [("D4", "F4", "A4"), ("Bb3", "D4", "F4"), ("G3", "Bb3", "D4"), ("A3", "C#4", "E4")],
           gain=.155, chord_gain=.038)
    melody(M, 0.12, ["D5", "F5", "A5", None, "G5", "F5", "E5", "D5", "C5", "D5"], gain=.085, step=.42)

    # ---- S2 stalker (4.45-8.45): sneaky muted bass + sparse pizzi question motif
    bass_line(M, 4.45, 8.42, "D2", "A2", gain=.105, pattern=(1, 0, 0, 1, 0, 0, 1, 0), step=B8 * 1.25)
    melody(M, 4.64, ["A4", None, "Bb4", None, "A4", None, "F#4", None, "G4", None, "A4", None, "C#5"],
           gain=.070, step=.30, bright=.30)
    pad(M, [NOTE["D3"], NOTE["A3"]], 4.45, 8.45, .032, fade=.4)

    # ---- S3 shepherds (8.45-10.10): SOBER — low pad + one quiet bell
    pad(M, [NOTE["D3"], NOTE["A3"], NOTE["F3"]], 8.45, 10.10, .066, fade=.22)
    place(M, bell(NOTE["D4"], 1.5, .070, 3.4), 8.54)

    # ---- S4 children (10.10-11.40): SOBER — low pad + one lower bell
    pad(M, [NOTE["D3"], NOTE["F3"], NOTE["C4"]], 10.10, 11.40, .062, fade=.20)
    place(M, bell(NOTE["A3"], 1.5, .064, 3.2), 10.18)

    # ---- S5 broad daylight (11.40-13.70): bright brassy alarm, imp pops in
    stride(M, 11.40, 13.66, "G2", "D3",
           [("G3", "B3", "D4"), ("C4", "E4", "G4"), ("G3", "B3", "D4"), ("D4", "F#4", "A4")],
           gain=.155, chord_gain=.040)
    melody(M, 11.42, ["G4", "B4", "D5", "G5", "F#5", "D5", "B4", "G4", "A4", "C5", "E5", "A5"],
           gain=.095, step=.175, bright=.50)

    # ---- S6 tally (13.70-17.80): driving ticking pulse, builds to the 100+ slam
    bass_line(M, 13.72, 17.72, "D2", "A2", gain=.115, pattern=(1, 0, 1, 1, 0, 1, 1, 0), step=B8)
    hat(M, 13.72, 17.72, gain=.026)
    melody(M, 13.86, ["D4", "D4", "F4", "D4", "A4", "D4", "F4", "D4"] * 3, gain=.060, step=.19, bright=.32)
    pad(M, [NOTE["D3"], NOTE["A3"]], 13.72, 15.72, .044, fade=.30)
    stab(M, S6["slam"], ("D4", "F#4", "A4", "D5"), .085, .30, .50)
    place(M, upright(NOTE["D2"], .50, .22, 6.5), S6["slam"])
    melody(M, 16.08, ["D5", "F5", "A5", "G5", "F5", "E5"], gain=.075, step=.28, bright=.38)

    # ---- S7 true story / 250+ years later (17.80-24.10): noble pad, bells, slow theme
    pad(M, [NOTE["D3"], NOTE["A3"], NOTE["F3"]], 17.84, 24.06, .060, fade=.50)
    for tt in (17.94, 20.10, 21.20, 23.30):
        place(M, bell(NOTE["D4"], 1.5, .070, 3.4), tt)
    melody(M, 18.12, ["D5", "F5", "A5", "D6", None, "A5", "F5", "G5", "A5"], gain=.090, step=.30, bright=.36)
    stab(M, S7["banner"], ("A3", "C#4", "E4", "A4"), .075, .26, .46)
    place(M, upright(NOTE["A2"], .45, .18, 6.5), S7["banner"])

    # ---- S8 loop hook (24.10-27.00): the opening stride returns
    stride(M, 24.14, 26.95, "D2", "A2",
           [("D4", "F4", "A4"), ("Bb3", "D4", "F4"), ("G3", "Bb3", "D4"), ("A3", "C#4", "E4")],
           gain=.145, chord_gain=.036)
    melody(M, 24.20, ["D5", "F5", "A5", None, "G5", "F5", "E5", "D5"], gain=.080, step=.26)
