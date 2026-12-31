#!/usr/bin/env python3
"""Instruments + SFX synthesis for Rubber-Hose Toon soundtracks (48 kHz mono stems).

Imported by score_music.py and score_sfx.py, which draw into the shared `music` and
`sfx` buffers. All timings come from promo_timings.py. Everything is numpy synthesis
(no samples, no licences): pluck, upright bass, bell, pad, muted plunger brass,
stride/oom-pah, bass_line, melody, hat, handclap, snap; SFX thud, pop, boing, whoosh,
slide, snip, stamp_thud, paper_flap, clang, slap, splat, zipw, roll, crash_cym, gobble,
bonk, slurp, gulp, toot, punch_hit, pat, springy, sparkle, ding, tick, tock, twinkle.
"""
import os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from promo_timings import DUR, FPS  # noqa: E402

SR = 48000
N = int(round(DUR * SR))
rng = np.random.default_rng(2424)
music = np.zeros(N)
sfx = np.zeros(N)

NOTE = {"C2": 65.41, "C#2": 69.30, "D2": 73.42, "Eb2": 77.78, "E2": 82.41, "F2": 87.31, "F#2": 92.50,
        "G2": 98.00, "G#2": 103.83, "A2": 110.00, "Bb2": 116.54, "B2": 123.47,
        "C3": 130.81, "C#3": 138.59, "D3": 146.83, "Eb3": 155.56, "E3": 164.81, "F3": 174.61, "F#3": 185.00,
        "G3": 196.00, "G#3": 207.65, "Ab3": 207.65, "A3": 220.00, "Bb3": 233.08, "B3": 246.94,
        "C4": 261.63, "C#4": 277.18, "D4": 293.66, "Eb4": 311.13, "E4": 329.63, "F4": 349.23, "F#4": 369.99,
        "G4": 392.00, "G#4": 415.30, "Ab4": 415.30, "A4": 440.00, "Bb4": 466.16, "B4": 493.88,
        "C5": 523.25, "C#5": 554.37, "D5": 587.33, "Eb5": 622.25, "E5": 659.25, "F5": 698.46, "F#5": 739.99,
        "G5": 783.99, "G#5": 830.61, "Ab5": 830.61, "A5": 880.00, "Bb5": 932.33, "B5": 987.77,
        "C6": 1046.50, "C#6": 1108.73, "D6": 1174.66, "Eb6": 1244.51, "E6": 1318.51, "F6": 1396.91, "F#6": 1479.98,
        "G6": 1567.98, "Ab6": 1661.22, "A6": 1760.00, "Bb6": 1864.66, "B6": 1975.53,
        "C7": 2093.00, "D7": 2349.32, "E7": 2637.02, "F#7": 2959.96, "A7": 3520.00}

B8 = 60.0 / 126.0 / 2.0      # eighth note @126 bpm (0.238095 s)
BEAT = B8 * 2


def P(name):
    return NOTE[name]


def lowpass(x, k):
    c = np.cumsum(np.concatenate([[0], x]))
    c = (c[k:] - c[:-k]) / k
    return np.concatenate([np.full(k - 1, c[0]), c])[:len(x)]


def highpass(x, k):
    return x - lowpass(x, k)


def place(buf, sig, t0, gain=1.0):
    i0 = int(round(t0 * SR))
    if i0 < 0:
        sig = sig[-i0:]
        i0 = 0
    n = min(len(sig), N - i0)
    if n > 0:
        buf[i0:i0 + n] += sig[:n] * gain


# ================================================================== pitched instruments
def pluck(f, dur=.22, gain=.16, bright=.35, dec=15.0):
    ta = np.arange(int(dur * SR)) / SR
    s = np.sin(2 * np.pi * f * ta) + bright * np.sin(4 * np.pi * f * ta) + bright * .4 * np.sin(6 * np.pi * f * ta)
    return s * np.exp(-ta * dec) * gain


def upright(f, dur=.36, gain=.2, dec=7.0):
    """Pizzicato upright bass: round fundamental + woody click."""
    ta = np.arange(int(dur * SR)) / SR
    s = (np.sin(2 * np.pi * f * ta) + .38 * np.sin(4 * np.pi * f * ta) * np.exp(-ta * 9) +
         .14 * np.sin(6 * np.pi * f * ta) * np.exp(-ta * 18)) * np.exp(-ta * dec)
    click = lowpass(rng.standard_normal(len(ta)), 22) * np.exp(-ta * 55) * .55
    return (s + click) * gain


def bell(f, dur=1.2, gain=.2, dec=4.5):
    ta = np.arange(int(dur * SR)) / SR
    s = (np.sin(2 * np.pi * f * ta) + .42 * np.sin(2 * np.pi * f * 2.01 * ta) + .22 * np.sin(2 * np.pi * f * 3.02 * ta)
         + .1 * np.sin(2 * np.pi * f * 4.1 * ta))
    s *= (1 - np.exp(-ta * 400)) * np.exp(-ta * dec)
    return s * gain


def pad(buf, freqs, t0, t1, gain=.1, fade=0.4, detune=.004):
    i0, i1 = int(t0 * SR), min(N, int(t1 * SR))
    if i1 <= i0:
        return
    ta = np.arange(i1 - i0) / SR
    s = np.zeros(i1 - i0)
    for f in freqs:
        for d in (-detune, 0.0, detune):
            s += np.sin(2 * np.pi * f * (1 + d) * ta + rng.uniform(0, 6)) + .3 * np.sin(4 * np.pi * f * (1 + d) * ta)
    s *= gain / (3 * len(freqs))
    m = np.ones(i1 - i0)
    f_n = int(fade * SR)
    if len(m) > 2 * f_n:
        m[:f_n] = np.linspace(0, 1, f_n) ** 1.5
        m[-f_n:] = np.linspace(1, 0, f_n) ** 1.5
    buf[i0:i1] += s * m


def brass(f, dur=.28, gain=.2, bright0=.14, open_amt=.55, open_at=.55, vib=0.0, fall=0.0, attack=.028, release=.06):
    """Muted cartoon brass (trombone-ish): additive saw with a plunger 'wah' brightness arc."""
    n = int(dur * SR)
    if n <= 16:
        return None
    tt = np.arange(n) / SR
    u = np.clip(tt / dur, 0, 1)
    fm = 2 ** (-fall / 12.0 * u ** 1.6)
    if vib > 0:
        ramp = np.clip((tt - 0.08) / 0.12, 0, 1)
        fm = fm * (1 + 0.014 * vib * ramp * np.sin(2 * np.pi * 5.6 * tt))
    ph = 2 * np.pi * np.cumsum(f * fm) / SR
    c = open_at * dur
    w = 0.34 * dur + 0.012
    br = bright0 + open_amt * np.exp(-((tt - c) / w) ** 2)
    s = np.zeros(n)
    for k in range(1, 11):
        s += (1.0 / k) * np.exp(-(k - 1) * (br + 0.08)) * np.sin(k * ph + 0.2 * k)
    env = np.minimum(1.0, tt / attack) * np.minimum(1.0, (dur - tt) / max(0.02, release))
    env = np.clip(env, 0, 1) * (0.86 + 0.14 * np.exp(-tt * 2.5))
    nz = lowpass(rng.standard_normal(n), 28) * 0.12
    return (s * env + nz * np.minimum(1.0, tt / .02) * np.exp(-tt * 6)) * gain


def brass_at(buf, t0, f, dur=.28, gain=.2, **kw):
    sig = brass(f, dur, gain, **kw)
    if sig is not None:
        place(buf, sig, t0)


def stab(buf, t0, names, gain=.06, dur=.18, bright=.48, dec=15.0):
    """Honky-tonk / pizzicato chord stab."""
    for i, nm in enumerate(names):
        place(buf, pluck(NOTE[nm], dur, gain, bright, dec), t0 + i * 0.008)


def stride(buf, t0, t1, root, alt, chords, gain=.19, chord_gain=.052, step=B8, swing=0.0):
    """Oom-pah stride: bass root, chord, bass alt, chord."""
    k = 0
    tt = t0
    while tt < t1 - 0.02:
        pos = k % 4
        if pos == 0:
            place(buf, upright(NOTE[root], .36, gain * 1.2, 7.5), tt)
        elif pos == 2:
            place(buf, upright(NOTE[alt], .34, gain, 8.0), tt)
        else:
            ch = chords[(k // 4) % len(chords)]
            stab(buf, tt, ch, chord_gain, .17, .46)
        tt += step * (1 + (swing if k % 2 == 0 else -swing))
        k += 1


def bass_line(buf, t0, t1, root, alt=None, gain=.18, pattern=(1, 0, 1, 0, 1, 0, 1, 1), step=B8):
    k = 0
    tt = t0
    while tt < t1 - 0.02:
        if pattern[k % len(pattern)]:
            nm = root if (k // 8) % 2 == 0 or alt is None else alt
            place(buf, upright(NOTE[nm], .38, gain * 1.2, 7.5), tt)
        tt += step
        k += 1


def melody(buf, t0, seq, gain=.13, step=B8, bright=.42, dec=13.0, swing=0.0):
    tt = t0
    for i, nm in enumerate(seq):
        if nm:
            place(buf, pluck(NOTE[nm], .26, gain, bright, dec), tt)
        tt += step * (1 + (swing if i % 2 == 0 else -swing))
    return tt


def hat(buf, t0, t1, gain=.032, step=B8):
    tt = t0
    k = 0
    while tt < t1 - 0.02:
        if k % 2 == 1:
            dur = int(.055 * SR)
            ta = np.arange(dur) / SR
            nz = highpass(rng.standard_normal(dur), 3) * np.exp(-ta * 75) * gain
            place(buf, nz, tt)
        tt += step
        k += 1


# ================================================================== SFX one-shots
def noise(t0, dur, gain, lp=40, dec=None, hp=0, buf=None):
    ta = np.arange(int(dur * SR)) / SR
    nz = rng.standard_normal(len(ta))
    if lp:
        nz = lowpass(nz, lp) * 2.4
    if hp:
        nz = highpass(nz, hp)
    nz *= np.exp(-ta / (dec or dur * .4)) * gain
    place(sfx if buf is None else buf, nz, t0)


def thud(t0, gain=.5, f0=170, f1=52, dec=.16):
    dur = int(.60 * SR)
    ta = np.arange(dur) / SR
    freq = f1 + (f0 - f1) * np.exp(-ta * 14)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    sig = np.sin(phase) * np.exp(-ta / dec) * gain
    nz = lowpass(rng.standard_normal(dur), 60) * np.exp(-ta / .07) * gain * .65
    place(sfx, sig + nz, t0)


def pop(t0, f0=260, f1=70, dur=.16, gain=.5):
    ta = np.arange(int(dur * SR)) / SR
    freq = f1 + (f0 - f1) * np.exp(-ta * 18)
    place(sfx, np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-ta * 14) * gain, t0)


def boing(t0, gain=.36, base=170, span=500, wob=9.0, dur=.5):
    ta = np.arange(int(dur * SR)) / SR
    freq = base + span * np.exp(-ta * 3.2) * np.sin(2 * np.pi * wob * ta)
    sig = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-ta * 5.5) * gain
    place(sfx, sig, t0)


def whoosh(t0, dur=.5, gain=.3, lp=70, shape=.5):
    ta = np.arange(int(dur * SR)) / SR
    env = np.sin(np.pi * np.clip(ta / dur, 0, 1)) ** (2 * shape)
    nz = lowpass(rng.standard_normal(len(ta)), lp) * 2.0 * env * gain
    place(sfx, nz, t0)


def slide(t0, f0=900, f1=260, dur=.5, gain=.2, vib=0.0, vibf=12.0):
    ta = np.arange(int(dur * SR)) / SR
    u = np.clip(ta / dur, 0, 1)
    fr = f0 * (f1 / f0) ** (u ** 1.1)
    if vib:
        fr = fr * (1 + vib * np.sin(2 * np.pi * vibf * ta))
    ph = 2 * np.pi * np.cumsum(fr) / SR
    env = np.sin(np.pi * u) ** .55
    sig = (np.sin(ph) + .22 * np.sin(2 * ph)) * env * gain
    place(sfx, sig, t0)


def snip(t0, gain=.5, metal=2400):
    dur = int(.22 * SR)
    ta = np.arange(dur) / SR
    nz = np.diff(rng.standard_normal(dur + 1))
    s = nz * np.exp(-ta * 55) * gain
    ring = sum(np.sin(2 * np.pi * metal * k * ta) * np.exp(-ta * (30 + k * 10)) for k in (1, 1.47, 2.09)) * gain * .28
    place(sfx, s + ring, t0)


def pop_note(t0, name, gain=.28, dur=.3, dec=9.0, bright=.5):
    place(sfx, pluck(NOTE[name], dur, gain, bright, dec), t0)


def ding(t0, name="E6", gain=.3, dur=1.3, dec=4.2):
    place(sfx, bell(NOTE[name], dur, gain, dec), t0)


def sparkle(t0, names=("D6", "F6", "A6", "D6"), step=.055, gain=.16, dur=.7):
    for i, n in enumerate(names):
        place(sfx, bell(NOTE[n], dur, gain * (1 - i * .08), 7.0), t0 + i * step)


def tick(t0, gain=.1):
    dur = int(.05 * SR)
    ta = np.arange(dur) / SR
    nz = highpass(rng.standard_normal(dur), 3) * np.exp(-ta * 90) * gain
    place(sfx, nz, t0)
    place(sfx, np.sin(2 * np.pi * 2400 * ta) * np.exp(-ta * 120) * gain * .5, t0)


def tock(t0, f=820, gain=.12):
    dur = int(.07 * SR)
    ta = np.arange(dur) / SR
    s = (np.sin(2 * np.pi * f * ta) + .45 * np.sin(2 * np.pi * f * 1.6 * ta)) * np.exp(-ta * 75)
    nz = highpass(rng.standard_normal(dur), 4) * np.exp(-ta * 150) * .25
    place(sfx, (s + nz) * gain, t0)


def stamp_thud(t0, gain=.62):
    thud(t0, gain, 170, 50, .18)
    noise(t0, .16, gain * .45, lp=24, dec=.05)


def paper_flap(t0, gain=.28):
    dur = int(.11 * SR)
    ta = np.arange(dur) / SR
    nz = highpass(rng.standard_normal(dur), 8) * np.exp(-ta * 55) * gain
    place(sfx, nz, t0)


def brass_fx(t0, f, dur=.3, gain=.24, **kw):
    sig = brass(f, dur, gain, **kw)
    if sig is not None:
        place(sfx, sig, t0, 1.0)


def bomp(t0, f=NOTE["D3"], gain=.24, fall=9.0, dur=.42):
    brass_fx(t0, f, dur=dur, gain=gain, bright0=.1, open_amt=.32, open_at=.35, fall=fall, release=.12)


def clang(t0, base=620.0, gain=.4, dur=.9):
    """Metal bucket / gong-ish inharmonic clang."""
    n = int(dur * SR)
    ta = np.arange(n) / SR
    sig = np.zeros(n)
    for k, (ratio, amp, dec) in enumerate(((1.0, 1.0, 7), (2.32, .55, 9), (3.1, .42, 12), (4.7, .3, 15),
                                           (6.2, .22, 18), (8.4, .14, 24))):
        sig += amp * np.sin(2 * np.pi * base * ratio * ta + .4 * k) * np.exp(-ta * dec)
    hit = highpass(rng.standard_normal(n), 4) * np.exp(-ta * 80) * .8
    sig = sig * np.minimum(1.0, ta / .002) * .5 + hit
    place(sfx, sig * gain, t0)


def slap(t0, gain=.4, f=280.0):
    """Wet paint slap + splat."""
    dur = int(.16 * SR)
    ta = np.arange(dur) / SR
    nz = highpass(rng.standard_normal(dur), 3) * np.exp(-ta * 48)
    nz = lowpass(nz, 14) * 1.8
    body = np.sin(2 * np.pi * (f + 90 * np.exp(-ta * 30)) * ta) * np.exp(-ta * 26) * .7
    place(sfx, (nz + body) * gain, t0)


def splat(t0, gain=.24):
    dur = int(.17 * SR)
    ta = np.arange(dur) / SR
    nz = lowpass(rng.standard_normal(dur), 26) * 3.0 * np.exp(-ta * 34)
    blip = np.sin(2 * np.pi * (190 + 150 * np.exp(-ta * 22)) * ta) * np.exp(-ta * 22)
    place(sfx, (nz * .6 + blip) * gain, t0)


def zipw(t0, dur=.8, f0=180.0, f1=620.0, gain=.14, rate=11.0):
    """Accelerating wind-up whirr."""
    n = int(dur * SR)
    ta = np.arange(n) / SR
    u = np.clip(ta / dur, 0, 1)
    fr = f0 * (f1 / f0) ** (u ** 1.5) * (1 + .07 * np.sin(2 * np.pi * rate * ta))
    ph = 2 * np.pi * np.cumsum(fr) / SR
    env = (0.25 + 0.75 * u ** 1.3) * np.clip((dur - ta) / .03, 0, 1)
    sig = (np.sin(ph) + .35 * np.sin(2 * ph) + .18 * np.sin(3 * ph)) * env * gain
    nz = lowpass(rng.standard_normal(n), 20) * 1.2 * env * gain * .35
    place(sfx, sig + nz, t0)


def roll(t0, dur=.4, gain=.16, a0=.35, a1=1.0, step=.045):
    """Snare-ish drum roll."""
    k = 0
    tt = t0
    while tt < t0 + dur:
        u = (tt - t0) / dur
        d = int(.055 * SR)
        ta = np.arange(d) / SR
        nz = highpass(rng.standard_normal(d), 2) * np.exp(-ta * 70) * (a0 + (a1 - a0) * u) * gain
        place(sfx, nz, tt + (0.012 if k % 2 else 0.0))
        if k % 4 == 0:
            tock(tt, 190, gain * .55 * (a0 + (a1 - a0) * u))
        tt += step
        k += 1


def crash_cym(t0, dur=.8, gain=.28):
    n = int(dur * SR)
    ta = np.arange(n) / SR
    nz = highpass(rng.standard_normal(n), 1) * np.exp(-ta * (4.2 / dur)) * gain
    place(sfx, nz * np.minimum(1.0, ta / .004), t0)


def gobble(t0, n=3, gap=.085, f=270.0, gain=.22):
    for k in range(n):
        d = gap * 0.82
        ta = np.arange(int(d * SR)) / SR
        fr = f * (1.15 - .42 * ta / d) * (1 + .05 * np.sin(2 * np.pi * 42 * ta))
        ph = 2 * np.pi * np.cumsum(fr) / SR
        s = sum(np.sin(m * ph) / m for m in range(1, 7))
        env = np.sin(np.pi * np.clip(ta / d, 0, 1)) ** .5 * (0.7 + 0.3 * np.sin(2 * np.pi * 46 * ta))
        nz = lowpass(rng.standard_normal(len(ta)), 18) * .7
        place(sfx, np.tanh((s + nz * env) * 1.3) * env * gain * (1 - k * .12), t0 + k * gap)


def bonk(t0, gain=.5):
    """Cartoon bonk: hollow woodblock-metal tock + low knock."""
    tock(t0, 250, gain * .95)
    tock(t0 + .012, 430, gain * .55)
    thud(t0, gain * .55, 210, 78, .09)
    snip(t0, gain * .32, 1350)


def slurp(t0, dur=1.5, gain=.28):
    """Long cartoon slurp: rising suction + blubbery pulses."""
    n = int(dur * SR)
    ta = np.arange(n) / SR
    u = np.clip(ta / dur, 0, 1)
    # suction noise sweeping up
    nz = rng.standard_normal(n)
    frz = 300 * (9.0 ** (u ** 1.2))
    nz = lowpass(nz, 12) * 1.8
    env = np.sin(np.pi * u) ** .55 * (0.7 + 0.3 * u)
    # resonant sweep (tone)
    f0 = 240 * (5.5 ** (u ** 1.3))
    ph = 2 * np.pi * np.cumsum(f0) / SR
    tone = (np.sin(ph) + .3 * np.sin(2 * ph)) * env * .5
    place(sfx, (nz * env * .8 + tone) * gain, t0)
    # blubs along the way
    k = 0
    tt = t0 + .06
    while tt < t0 + dur - .05:
        uu = (tt - t0) / dur
        bf = 380 + 950 * uu
        d = .075
        tb = np.arange(int(d * SR)) / SR
        fb = bf * (1.2 - .55 * tb / d)
        phb = 2 * np.pi * np.cumsum(fb) / SR
        b = np.sin(phb) * np.exp(-tb * 26) * (0.20 + 0.14 * uu) * gain
        place(sfx, b, tt)
        tt += .12 - .04 * uu
        k += 1


def gulp(t0, gain=.42):
    slide(t0, 330, 95, .14, gain)
    pop(t0, 230, 70, .12, gain * .8)
    noise(t0, .1, gain * .25, lp=16, dec=.04)


def toot(t0, name="A4", gain=.3, dur=.17):
    brass_fx(t0, NOTE[name], dur=dur, gain=gain, bright0=.22, open_amt=.42, open_at=.45, vib=.8, release=.035)
    noise(t0, .05, gain * .35, lp=0, hp=6, dec=.02)
    ts = np.arange(int(.06 * SR)) / SR
    place(sfx, np.sin(2 * np.pi * NOTE[name] * 2 * ts) * np.exp(-ts * 55) * gain * .12, t0)


def punch_hit(t0, gain=.8):
    thud(t0, gain, 180, 42, .26)
    noise(t0, .22, gain * .8, lp=18, dec=.055, hp=2)
    clang(t0, 480, gain * .35, .7)
    pop(t0, 440, 64, .18, gain * .6)
    crash_cym(t0, .7, gain * .42)


def pat(t0, n, gap=.11, gain=.07, f0=460.0, f1=560.0):
    for k in range(n):
        tock(t0 + k * gap, f0 if k % 2 == 0 else f1, gain * (0.85 + 0.25 * ((k * 3) % 4) / 3.0))


def springy(t0, gain=.4):
    boing(t0, gain, 150, 520, 9.5, .55)
    slide(t0 + .02, 230, 560, .2, gain * .5, vib=.08, vibf=18)

def handclap(t0, gain=.3, seed=0):
    """Dry cartoon handclap / backbeat."""
    r = np.random.default_rng(100 + seed)
    dur = int(.19 * SR)
    ta = np.arange(dur) / SR
    sig = np.zeros(dur)
    for off in (0.0, 0.007, 0.015):
        k = int(off * SR)
        nz = highpass(r.standard_normal(dur), 2) * np.exp(-np.maximum(0.0, ta - off) * 55)
        sig += nz * (ta >= off)
    res = (np.sin(2 * np.pi * 1150 * ta) + .6 * np.sin(2 * np.pi * 1850 * ta)) * np.exp(-ta * 42)
    place(sfx, np.tanh((sig * 1.4 + res * 1.4) * gain * 1.25), t0)


def snap(t0, gain=.1):
    """Finger snap."""
    dur = int(.07 * SR)
    ta = np.arange(dur) / SR
    s = np.sin(2 * np.pi * 1750 * ta) * np.exp(-ta * 95) + .5 * np.sin(2 * np.pi * 2650 * ta) * np.exp(-ta * 130)
    nz = highpass(rng.standard_normal(dur), 3) * np.exp(-ta * 160) * .7
    place(sfx, (s + nz) * gain, t0)

