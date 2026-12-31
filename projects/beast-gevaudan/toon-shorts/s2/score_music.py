#!/usr/bin/env python3
"""Short 2 music, fast VO cut (am_onyx 1.2): same score plan, re-timed to the 20.74 s timeline."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from score_lib import *
from promo_timings import OUT_DUR as DUR, OUT_CUTS as C, S1, S2, S3, S4, S5, S6, S7, EC, unwarp as T
M = music


def build_music():
    # ---- S1 hook (0.00-3.67): tense low stride in D minor under the body tableau
    stride(M, 0.03, 3.52, "D2", "A2",
           [("D4", "F4", "A4"), ("Bb3", "D4", "F4"), ("G3", "Bb3", "D4"), ("A3", "C#4", "E4")],
           gain=.150, chord_gain=.036)
    melody(M, 0.12, ["D5", None, "F5", "E5", None, "D5", "C#5", "D5"], gain=.080, step=.36)
    pad(M, [NOTE["D3"], NOTE["A3"]], 0.04, 3.53, .034, fade=.28)

    # ---- S2 identified (3.67-5.63): sneaky upright bass + sparse pizzi question motif
    bass_line(M, 3.69, 5.59, "D2", "A2", gain=.105, pattern=(1, 0, 1, 0, 1, 0, 1, 0), step=B8 * 1.03)
    melody(M, 3.84, ["A4", None, "Bb4", "A4", None, "F#4", None, "A4", "C#5"], gain=.070, step=.21, bright=.30)

    # ---- S3 court (5.63-8.60): pompous regal walk in G major
    stride(M, 5.67, 8.56, "G2", "D3",
           [("G3", "B3", "D4"), ("C4", "E4", "G4"), ("D4", "F#4", "A4"), ("G3", "B3", "D4")],
           gain=.150, chord_gain=.038)
    melody(M, 5.78, ["G4", None, "B4", "D5", "G5", None, "F#5", "E5", "D5", "B4", "C5", "D5"],
           gain=.080, step=.215, bright=.40)
    place(M, bell(NOTE["G4"], 1.4, .065, 3.4), T(6.60))
    stab(M, T(S3["wolf"]), ("G3", "B3", "D4"), .075, .22, .46)
    place(M, upright(NOTE["G2"], .45, .18, 6.5), T(S3["wolf"]))
    stab(M, T(S3["tag"]), ("D4", "F#4", "A4"), .070, .22, .46)
    place(M, bell(NOTE["D5"], 1.3, .070, 3.4), T(S3["tag"]))

    # ---- S4 Antoine celebrated (8.60-10.48): bright brassy stride in D major
    stride(M, 8.63, 10.42, "D2", "A2",
           [("D4", "F#4", "A4"), ("G3", "B3", "D4"), ("A3", "C#4", "E4"), ("D4", "F#4", "A4")],
           gain=.160, chord_gain=.040)
    melody(M, 8.73, ["D5", "F#5", "A5", "D6", "A5", "F#5", "A5", "D6"], gain=.095, step=.196, bright=.52)
    place(M, bell(NOTE["D5"], 1.2, .075, 3.6), T(S4["medal"]))
    stab(M, T(S4["ribbon"]), ("D4", "F#4", "A4", "D5"), .080, .26, .50)

    # ---- S5 poems (10.48-12.19): soft lilting pad + bells, no drums
    pad(M, [NOTE["F3"], NOTE["C4"], NOTE["A3"]], 10.50, 12.13, .058, fade=.26)
    pad(M, [NOTE["D3"], NOTE["A3"], NOTE["F3"]], 11.00, 12.13, .030, fade=.26)
    for tt, nm in ((12.06, "A4"), (12.72, "C5"), (12.98, "F5"), (13.30, "G5"), (13.56, "F5")):
        place(M, bell(NOTE[nm], 1.1, .062, 4.2), T(tt))
    melody(M, T(12.16), ["A4", "C5", "F5", "A5", "G5", "F5", "C5"], gain=.070, step=.203, bright=.34)
    stab(M, T(S5["ribbon"]), ("F3", "A3", "C4", "F4"), .060, .24, .42)

    # ---- S6 nightmare over (12.19-15.01): warm hopeful stride in G major
    stride(M, 12.22, 14.95, "G2", "D3",
           [("G3", "B3", "D4"), ("E4", "G4", "B4"), ("C4", "E4", "G4"), ("D4", "F#4", "A4")],
           gain=.155, chord_gain=.039)
    melody(M, T(14.14), ["G4", "B4", "D5", "G5", "F#5", "E5", "D5", "B4", "C5", "D5", "E5", "G5", "F#5", "D5", "B4", "G4"],
           gain=.085, step=.163, bright=.46)
    stab(M, T(S6["ribbon"]), ("G3", "B3", "D4", "G4"), .080, .28, .50)
    place(M, upright(NOTE["G2"], .50, .20, 6.0), T(S6["ribbon"]))
    place(M, bell(NOTE["G4"], 1.5, .080, 3.2), T(S6["ribbon"]))
    place(M, bell(NOTE["D4"], 1.5, .070, 3.2), T(S6["ribbon2"]))

    # ---- S7 IT WAS NOT. (15.01-17.75): dark low stabs, descending bass, no melody froth
    pad(M, [NOTE["D3"], NOTE["A2"], NOTE["Bb2"]], 15.02, 17.69, .058, fade=.20)
    stab(M, T(S7["not_"]), ("D3", "F3", "Bb3", "D4"), .095, .34, .40)
    place(M, upright(NOTE["D2"], .60, .24, 5.2), T(S7["not_"]))
    stab(M, T(S7["wrong"]), ("D3", "Ab3", "B3"), .090, .30, .44)
    place(M, upright(NOTE["C2"], .55, .22, 5.6), T(S7["wrong"]))
    bass_line(M, T(18.66), 17.69, "D2", "A2", gain=.110, pattern=(1, 0, 1, 1, 0, 1, 0, 1), step=B8 * 1.095)
    stab(M, T(S7["attacks"]), ("D3", "F3", "A3", "D4"), .085, .32, .42)
    place(M, upright(NOTE["D2"], .58, .23, 5.2), T(S7["attacks"]))

    # ---- S8 loop hook (17.75-20.74): the opening tension returns
    stride(M, 17.78, 20.62, "D2", "A2",
           [("D4", "F4", "A4"), ("Bb3", "D4", "F4"), ("G3", "Bb3", "D4"), ("A3", "C#4", "E4")],
           gain=.150, chord_gain=.036)
    melody(M, 17.86, ["D5", None, "F5", "E5", None, "D5", "C#5", "D5"], gain=.078, step=.224)
    pad(M, [NOTE["D3"], NOTE["A3"]], 17.79, 20.65, .032, fade=.26)
