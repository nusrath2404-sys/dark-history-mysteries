#!/usr/bin/env python3
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from score_lib import *
from promo_timings import DUR, CUTS, S1, S2, S3, S4, S5, S6, S7, EC
M = music


def build_music():
    # ---- S1 hook (0.00-4.10): tense low stride in D minor under the body tableau
    stride(M, 0.04, 4.04, "D2", "A2",
           [("D4", "F4", "A4"), ("Bb3", "D4", "F4"), ("G3", "Bb3", "D4"), ("A3", "C#4", "E4")],
           gain=.150, chord_gain=.036)
    melody(M, 0.14, ["D5", None, "F5", "E5", None, "D5", "C#5", "D5"], gain=.080, step=.40)
    pad(M, [NOTE["D3"], NOTE["A3"]], 0.05, 4.06, .034, fade=.30)

    # ---- S2 identified (4.10-6.48): sneaky upright bass + sparse pizzi question motif
    bass_line(M, 4.12, 6.44, "D2", "A2", gain=.105, pattern=(1, 0, 1, 0, 1, 0, 1, 0), step=B8 * 1.25)
    melody(M, 4.30, ["A4", None, "Bb4", "A4", None, "F#4", None, "A4", "C#5"], gain=.070, step=.25, bright=.30)

    # ---- S3 court (6.48-10.35): pompous regal walk in G major
    stride(M, 6.52, 10.30, "G2", "D3",
           [("G3", "B3", "D4"), ("C4", "E4", "G4"), ("D4", "F#4", "A4"), ("G3", "B3", "D4")],
           gain=.150, chord_gain=.038)
    melody(M, 6.66, ["G4", None, "B4", "D5", "G5", None, "F#5", "E5", "D5", "B4", "C5", "D5"],
           gain=.080, step=.28, bright=.40)
    place(M, bell(NOTE["G4"], 1.5, .065, 3.4), 6.60)
    stab(M, S3["wolf"], ("G3", "B3", "D4"), .075, .22, .46)
    place(M, upright(NOTE["G2"], .45, .18, 6.5), S3["wolf"])
    stab(M, S3["tag"], ("D4", "F#4", "A4"), .070, .22, .46)
    place(M, bell(NOTE["D5"], 1.4, .070, 3.4), S3["tag"])

    # ---- S4 Antoine celebrated (10.35-11.98): bright brassy stride in D major
    stride(M, 10.38, 11.92, "D2", "A2",
           [("D4", "F#4", "A4"), ("G3", "B3", "D4"), ("A3", "C#4", "E4"), ("D4", "F#4", "A4")],
           gain=.160, chord_gain=.040)
    melody(M, 10.46, ["D5", "F#5", "A5", "D6", "A5", "F#5", "A5", "D6"], gain=.095, step=.17, bright=.52)
    place(M, bell(NOTE["D5"], 1.3, .075, 3.6), S4["medal"])
    stab(M, S4["ribbon"], ("D4", "F#4", "A4", "D5"), .080, .26, .50)

    # ---- S5 poems (11.98-14.00): soft lilting pad + bells, no drums
    pad(M, [NOTE["F3"], NOTE["C4"], NOTE["A3"]], 12.00, 13.96, .058, fade=.30)
    pad(M, [NOTE["D3"], NOTE["A3"], NOTE["F3"]], 12.60, 13.96, .030, fade=.30)
    for tt, nm in ((12.06, "A4"), (12.72, "C5"), (12.98, "F5"), (13.30, "G5"), (13.56, "F5")):
        place(M, bell(NOTE[nm], 1.2, .062, 4.2), tt)
    melody(M, 12.16, ["A4", "C5", "F5", "A5", "G5", "F5", "C5"], gain=.070, step=.24, bright=.34)
    stab(M, S5["ribbon"], ("F3", "A3", "C4", "F4"), .060, .24, .42)

    # ---- S6 nightmare over (14.00-17.45): warm hopeful stride in G major
    stride(M, 14.04, 17.38, "G2", "D3",
           [("G3", "B3", "D4"), ("E4", "G4", "B4"), ("C4", "E4", "G4"), ("D4", "F#4", "A4")],
           gain=.155, chord_gain=.039)
    melody(M, 14.14, ["G4", "B4", "D5", "G5", "F#5", "E5", "D5", "B4", "C5", "D5", "E5", "G5", "F#5", "D5", "B4", "G4"],
           gain=.085, step=.20, bright=.46)
    stab(M, S6["ribbon"], ("G3", "B3", "D4", "G4"), .080, .28, .50)
    place(M, upright(NOTE["G2"], .50, .20, 6.0), S6["ribbon"])
    place(M, bell(NOTE["G4"], 1.6, .080, 3.2), S6["ribbon"])
    place(M, bell(NOTE["D4"], 1.6, .070, 3.2), S6["ribbon2"])

    # ---- S7 IT WAS NOT. (17.45-20.20): dark low stabs, descending bass, no melody froth
    pad(M, [NOTE["D3"], NOTE["A2"], NOTE["Bb2"]], 17.46, 20.14, .058, fade=.22)
    stab(M, S7["not_"], ("D3", "F3", "Bb3", "D4"), .095, .34, .40)
    place(M, upright(NOTE["D2"], .60, .24, 5.2), S7["not_"])
    stab(M, S7["wrong"], ("D3", "Ab3", "B3"), .090, .30, .44)
    place(M, upright(NOTE["C2"], .55, .22, 5.6), S7["wrong"])
    bass_line(M, 18.66, 20.10, "D2", "A2", gain=.110, pattern=(1, 0, 1, 1, 0, 1, 0, 1), step=B8 * 1.1)
    stab(M, S7["attacks"], ("D3", "F3", "A3", "D4"), .085, .32, .42)
    place(M, upright(NOTE["D2"], .58, .23, 5.2), S7["attacks"])

    # ---- S8 loop hook (20.20-24.14): the opening tension returns
    stride(M, 20.24, 24.10, "D2", "A2",
           [("D4", "F4", "A4"), ("Bb3", "D4", "F4"), ("G3", "Bb3", "D4"), ("A3", "C#4", "E4")],
           gain=.150, chord_gain=.036)
    melody(M, 20.34, ["D5", None, "F5", "E5", None, "D5", "C#5", "D5"], gain=.078, step=.30)
    pad(M, [NOTE["D3"], NOTE["A3"]], 20.26, 24.14, .032, fade=.30)
