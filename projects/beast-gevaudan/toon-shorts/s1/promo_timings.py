#!/usr/bin/env python3
"""Beat sheet for the Beast of Gévaudan Short 1 (rubber-hose toon, VO-led).

1080x1920, 24 fps, 27.000 s (648 frames) = locked Short 1 VO length.
Picture, captions and sound all read this file, so every beat lands on the VO.

Scene map (CUTS):
  1 0.00-4.45   hook: night moor, France map, Beast silhouette, NOT A WOLF tag
  2 4.45-8.45   stalked by something nobody could identify (lantern + magnifier + ?)
  3 8.45-10.10  SOBER  It killed shepherds. (crook, hat, sheep; no imp)
  4 10.10-11.40 SOBER  It killed children. (clogs, hoop; no imp)
  5 11.40-13.70 It attacked in broad daylight (Beast in sun + imp reaction)
  6 13.70-17.80 100+ strikes tally board -> 100+ counter
  7 17.80-24.10 true story title -> 250+ YEARS LATER -> mystery
  8 24.10-27.00 loop hook (periodic copy of scene 1; last frame == frame 0)
"""
FPS = 24
DUR = 27.0
NFRAMES = 648

CUTS = {1: 0.0, 2: 4.45, 3: 8.45, 4: 10.10, 5: 11.40, 6: 13.70, 7: 17.80, 8: 24.10}
END_T = CUTS[8]
LOOP_PERIOD = DUR - 1.0 / FPS - CUTS[8]      # 2.858333 s: frame 647 phase == frame 0

# ---------------------------------------------------------------- scene beats
S1 = dict()                                  # hook is periodic (no one-shot beats)
S2 = dict(q1=4.72, q2=4.96, q3=5.20, mag=5.52)
S3 = dict(tag=8.50, hat=8.66)
S4 = dict(tag=10.16, clogs=10.18, hoop=10.26)
S5 = dict(tag=11.50, imp=11.98, bubble_in=12.10, bubble_out=13.46)
S6 = dict(board=13.80, count0=13.92, count1=15.72, slam=15.72)
S7 = dict(t1=17.90, t2=18.10, t3=18.32, rule=18.54, beast=18.58,
          banner=21.16, q1=21.60, q2=21.86, mag=22.06)
EC = dict(loop=24.10)                        # loop hook: no one-shots

# ---------------------------------------------------------------- camera
# Last segment ends at scale 1.00 / centre at 24.10, so from 24.10 to the last
# frame the camera is the identity -> frame 647 has the same framing as frame 0.
CAM = [
    (0.00, 4.45, "push", dict(cx=540, cy=980, s0=1.00, s1=1.07)),
    (4.45, 8.45, "pan", dict(dx0=-30, dx1=30, s=1.07)),
    (8.45, 10.10, "push", dict(cx=540, cy=980, s0=1.02, s1=1.06)),
    (10.10, 11.40, "push", dict(cx=540, cy=980, s0=1.03, s1=1.07)),
    (11.40, 13.70, "pan", dict(dx0=32, dx1=-18, s=1.07)),
    (13.70, 17.80, "dolly", dict(cx=540, cy=900, s0=1.02, s1=1.09)),
    (17.80, 24.10, "push", dict(cx=540, cy=960, s0=1.07, s1=1.00)),
]
FOREGROUND = True
# bunting off on the two death beats and the sober memory/title section
SOBER = [(8.45, 11.40), (13.70, 24.10)]
PAGE_WIPE = True

# ---------------------------------------------------------------- captions (VO verbatim, <=30 chars/line)
CAPTIONS = [
    dict(t0=0.25, t1=4.42, size=54, lines=["In 1764, a *REMOTE REGION*", "in southern France"]),
    dict(t0=4.46, t1=7.82, size=54, lines=["was stalked by something", "nobody could *IDENTIFY*"]),
    dict(t0=8.48, t1=9.82, size=58, lines=["It killed *SHEPHERDS*"]),
    dict(t0=10.08, t1=11.24, size=58, lines=["It killed *CHILDREN*"]),
    dict(t0=11.42, t1=13.30, size=56, lines=["It attacked in", "*BROAD DAYLIGHT*"]),
    dict(t0=13.79, t1=17.32, size=46, lines=["By the time it was over,", "it had struck more than", "*ONE HUNDRED* times"]),
    dict(t0=17.88, t1=20.93, size=48, lines=["This is the true story of", "the Beast of *GÉVAUDAN* — and why,"]),
    dict(t0=21.14, t1=24.06, size=54, lines=["More than *250 YEARS* later,"]),
    dict(t0=24.10, t1=26.72, size=54, lines=["nobody can say for sure", "*WHAT IT WAS*"]),
]

# no shake at t=0 (loop seam); none on the sober death beats either
SHAKES = [(4.45, 6), (13.80, 10), (15.72, 12)]

# ================================================================ fast VO cut (31 Dec 2026)
# Shorts VO re-synthesised with Kokoro am_onyx at speed 1.2 (22.091 s instead of
# the old 27.000 s am_liam 0.73 cut).  The design-time layout above (CUTS, S*,
# CAM, SOBER, SHAKES, LOOP_PERIOD) is kept unchanged; at render time warp() maps
# the new VO timeline onto it, piecewise linear and frame-exact at every cut, so
# scenes, camera, wipes, shakes and the periodic loop hook still land on the cuts.
# Captions get the new windows below.
OUT_DUR = 22.091
OUT_NFRAMES = 530
OUT_CUTS = {1: 0.0, 2: 3.93, 3: 6.58, 4: 8.00, 5: 9.59, 6: 11.33, 7: 14.53, 8: 19.83}
_WARP_T = [0.0, 3.93, 6.58, 8.00, 9.59, 11.33, 14.53, 19.83, (OUT_NFRAMES - 1) / FPS]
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
_WIN_OUT = [(0.12, 3.91), (3.99, 6.54), (6.64, 7.98), (8.06, 9.57), (9.65, 11.29),
            (11.39, 14.49), (14.59, 17.48), (17.56, 19.73), (19.83, 21.88)]
CAPTIONS_OUT = [dict(c, t0=a, t1=b) for c, (a, b) in zip(CAPTIONS, _WIN_OUT)]
