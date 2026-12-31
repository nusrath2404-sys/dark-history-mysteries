#!/usr/bin/env python3
"""Beat sheet for the Beast of Gévaudan Short 2 (rubber-hose toon, VO-led).

1080x1920, 24 fps, 580 frames (24.1667 s) = locked Short 2 VO cut.
Picture, captions and sound all read this file, so every beat lands on the VO.

Scene map (CUTS):
  1 0.00-4.10   HOOK: onlookers at the dead wolf on a slab, Beast shadow behind,
                THE KING'S HUNTER WAS WRONG
  2 4.10-6.48   They identified it as the beast (magnifier + IDENTIFIED AS THE BEAST)
  3 6.48-10.35  The wolf was taken to the King, stuffed, displayed at court
  4 10.35-11.98 ANTOINE WAS CELEBRATED (medallion, confetti, imp cheering)
  5 11.98-14.00 POEMS WERE WRITTEN ABOUT HIM (quill + parchment, imp writing)
  6 14.00-17.45 THE NIGHTMARE WAS OVER (relieved village, imp thumbs up, PHEW!)
  7 17.45-20.20 IT WAS NOT. -> WRONG -> THE ATTACKS CONTINUED. (sober, no imp)
  8 20.20-24.17 loop hook (periodic copy of scene 1; last frame == frame 0)
"""
FPS = 24
NFRAMES = 580
DUR = NFRAMES / FPS                          # 24.166667 s
NFRAMES = 580

CUTS = {1: 0.0, 2: 4.10, 3: 6.48, 4: 10.35, 5: 11.98, 6: 14.00, 7: 17.45, 8: 20.20}
END_T = CUTS[8]
LOOP_PERIOD = DUR - 1.0 / FPS - CUTS[8]      # 3.925 s: frame 579 phase == frame 0

# ---------------------------------------------------------------- scene beats
S1 = dict()                                  # hook is periodic (no one-shot beats)
S2 = dict(dark=4.10, tag=4.20, mag=4.52)
S3 = dict(ribbon=6.60, king=6.62, wolf=7.92, tag=9.02)
S4 = dict(ribbon=10.44, confetti=10.46, medal=10.50, imp=10.60)
S5 = dict(sheet=12.00, imp=12.04, ribbon=12.06, quill=12.16)
S6 = dict(ribbon=14.08, bell=14.20, ribbon2=14.38, confetti=14.10, imp=14.52,
          bubble_in=15.02, bubble_out=17.06)
# slam lands right after the 17.45 page wipe clears (17.61) so the wipe never hides it
S7 = dict(not_=17.64, wrong=18.10, attacks=18.68)
EC = dict(loop=20.20)                        # loop hook: no one-shots

# ---------------------------------------------------------------- camera
# First segment starts at scale 1.00; last segment ends at scale 1.00 / centre
# 960 at 20.20, so from 20.20 to the last frame the camera is the identity ->
# frame 579 (and the whole hook loop) matches frame 0 and loops cleanly.
CAM = [
    (0.00, 4.10, "push", dict(cx=540, cy=980, s0=1.00, s1=1.06)),
    (4.10, 6.48, "push", dict(cx=540, cy=980, s0=1.03, s1=1.07)),
    (6.48, 10.35, "pan", dict(dx0=-24, dx1=26, s=1.06)),
    (10.35, 11.98, "push", dict(cx=540, cy=980, s0=1.02, s1=1.06)),
    (11.98, 14.00, "pan", dict(dx0=22, dx1=-16, s=1.06)),
    (14.00, 17.45, "push", dict(cx=540, cy=980, s0=1.02, s1=1.07)),
    (17.45, 20.20, "push", dict(cx=540, cy=960, s0=1.08, s1=1.00)),
]
FOREGROUND = True
# bunting only on the celebration / relief stretch (10.35-17.45); the hook,
# identification, court display and the "It was not." turn stay restrained.
SOBER = [(0.00, 10.35), (17.45, DUR)]
PAGE_WIPE = True

# ---------------------------------------------------------------- captions (VO verbatim, <=30 chars/line)
CAPTIONS = [
    dict(t0=0.14, t1=4.06, size=44, lines=["Survivors, including", "*Marie-Jeanne Vallet*,", "were brought to look", "at the body."]),
    dict(t0=4.20, t1=5.96, size=58, lines=["They identified it", "as *THE BEAST*."]),
    dict(t0=6.57, t1=9.76, size=50, lines=["The wolf was taken to", "the *KING*, stuffed,", "and displayed at court."]),
    dict(t0=10.45, t1=11.86, size=58, lines=["*ANTOINE*", "was celebrated."]),
    dict(t0=12.10, t1=13.50, size=56, lines=["*POEMS* were written", "about him."]),
    dict(t0=14.04, t1=17.17, size=48, lines=["The people of *GÉVAUDAN*", "believed the nightmare", "was over."]),
    dict(t0=17.50, t1=18.12, size=62, lines=["It was *NOT*."]),
    dict(t0=18.64, t1=20.04, size=54, lines=["The attacks *CONTINUED*."]),
    dict(t0=20.98, t1=24.05, size=50, lines=["Almost *two years* later,", "the killings were", "still going on."]),
]

# no shake at t=0 (loop seam) and none near the final frame
SHAKES = [(4.10, 6), (6.48, 8), (10.35, 6), (14.00, 5), (17.64, 13), (18.10, 10), (18.68, 7), (20.20, 8)]

# ================================================================ fast VO cut (31 Dec 2026)
# Shorts VO re-synthesised with Kokoro am_onyx at speed 1.2 (20.744 s instead of
# the old 24.167 s am_liam 0.73 cut).  The design-time layout above (CUTS, S*,
# CAM, SOBER, SHAKES, LOOP_PERIOD) is kept unchanged; at render time warp() maps
# the new VO timeline onto it, piecewise linear and frame-exact at every cut, so
# scenes, camera, wipes, shakes and the periodic loop hook still land on the cuts.
# Captions get the new windows below.
OUT_DUR = 20.744
OUT_NFRAMES = 497
OUT_CUTS = {1: 0.0, 2: 3.67, 3: 5.63, 4: 8.60, 5: 10.48, 6: 12.19, 7: 15.01, 8: 17.75}
_WARP_T = [0.0, 3.67, 5.63, 8.60, 10.48, 12.19, 15.01, 17.75, (OUT_NFRAMES - 1) / FPS]
_WARP_U = [0.0, CUTS[2], CUTS[3], CUTS[4], CUTS[5], CUTS[6], CUTS[7], CUTS[8], (NFRAMES - 1) / FPS]


def warp(t):
    """New VO time (s) -> design time (s), piecewise linear between cut anchors."""
    if t <= _WARP_T[0]:
        return _WARP_U[0]
    for i in range(1, len(_WARP_T)):
        if t <= _WARP_T[i]:
            a, b = _WARP_T[i - 1], _WARP_T[i]
            q = (t - a) / (b - a) if b > a else 0.0
            return _WARP_U[i - 1] + (_WARP_U[i] - _WARP_U[i - 1]) * q
    return _WARP_U[-1]


def unwarp(u):
    """Design time (s) -> new VO time (s) (inverse of warp, for score beats)."""
    if u <= _WARP_U[0]:
        return _WARP_T[0]
    for i in range(1, len(_WARP_U)):
        if u <= _WARP_U[i]:
            a, b = _WARP_U[i - 1], _WARP_U[i]
            q = (u - a) / (b - a) if b > a else 0.0
            return _WARP_T[i - 1] + (_WARP_T[i] - _WARP_T[i - 1]) * q
    return _WARP_T[-1]


DUR = OUT_DUR   # score_lib uses N = round(DUR * SR); mix length still follows the voice file
_WIN_OUT = [(0.12, 3.63), (3.73, 5.59), (5.69, 8.56), (8.66, 10.44), (10.54, 12.15),
            (12.25, 14.98), (15.08, 15.97), (16.05, 17.69), (17.83, 20.50)]
CAPTIONS_OUT = [dict(c, t0=a, t1=b) for c, (a, b) in zip(CAPTIONS, _WIN_OUT)]
