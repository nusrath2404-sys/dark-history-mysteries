#!/usr/bin/env python3
"""Bloodmotion Beast soundtrack mixer (VO 100%, music 50%, SFX 75% of speech RMS).

Synthesizes a deterministic 1930s rubber-hose jazz bed + spot SFX from the real
scene/cue timings, sidechain-ducks both stems -62% under the voice envelope, applies
tanh glue + 4x-oversampled true-peak limiting at 0.70, and writes a 48 kHz stereo
final_audio.wav.  The final MP4 is loudness-normalised to -14.1 LUFS / TP <= -1.0 dBFS
by the encode script (ffmpeg two-pass ebur128).

Usage:
  python mix_bloodmotion.py --voice VO.wav --out out/ --cues cues.json [--mode short|long]
"""
import argparse, json, math, os, wave
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from scipy.ndimage import maximum_filter1d, uniform_filter1d

SR = 48000
MUSIC_GAIN, SFX_GAIN, DUCK_DEPTH = 0.50, 0.75, 0.62
TP_CEIL = 0.70


def rng(seed):
    return np.random.default_rng(seed)


def env_decay(n, tau):
    return np.exp(-np.arange(n) / max(1.0, tau * SR))


def add(buf, t, sig):
    i = int(round(t * SR))
    if i >= len(buf) or i + len(sig) <= 0:
        return
    a, b = max(0, i), min(len(buf), i + len(sig))
    buf[a:b] += sig[a - i:b - i]


def tone(freq, dur, tau=0.35, amp=0.25, harm=(1.0, 0.32, 0.12), detune=0.0):
    n = int(round(dur * SR))
    t = np.arange(n) / SR
    sig = np.zeros(n)
    for k, h in enumerate(harm, 1):
        sig += h * np.sin(2 * np.pi * freq * k * (1 + detune) * t)
    return (sig * amp * env_decay(n, tau)).astype(np.float64)


def pluck(freq, dur=0.55, amp=0.22):
    n = int(round(dur * SR))
    t = np.arange(n) / SR
    sig = (np.sin(2 * np.pi * freq * t) + 0.45 * np.sin(2 * np.pi * 2 * freq * t) +
           0.18 * np.sin(2 * np.pi * 3 * freq * t)) * amp * np.exp(-t / 0.13)
    return sig


def bell(freq, dur=1.2, amp=0.14):
    n = int(round(dur * SR))
    t = np.arange(n) / SR
    sig = (np.sin(2 * np.pi * freq * t) + 0.5 * np.sin(2 * np.pi * freq * 2.01 * t) +
           0.25 * np.sin(2 * np.pi * freq * 3.98 * t)) * amp * np.exp(-t / 0.42)
    return sig


def noise_hit(dur, tau, amp, r, lp=0.0):
    n = int(round(dur * SR))
    x = r.standard_normal(n) * amp * env_decay(n, tau)
    if lp > 0:
        k = int(lp)
        x = np.convolve(x, np.ones(k) / k, mode="same")
    return x


def whoosh(dur, amp, r):
    n = int(round(dur * SR))
    t = np.arange(n) / SR
    x = r.standard_normal(n)
    x = np.convolve(x, np.ones(15) / 15, mode="same")
    shape = np.sin(np.pi * t / dur) ** 1.6
    return x * shape * amp


def sfx_whoosh(buf, t, r, amp=0.28):
    add(buf, t, whoosh(0.42, amp, r))


def sfx_thud(buf, t, r, amp=0.42):
    n = int(round(0.26 * SR))
    tt = np.arange(n) / SR
    sig = np.sin(2 * np.pi * (95 - 45 * tt / 0.26) * tt) * np.exp(-tt / 0.075) * amp
    add(buf, t, sig)
    add(buf, t, noise_hit(0.18, 0.035, amp * 0.32, r, 9))


def sfx_ping(buf, t, r, amp=0.30, freq=1320):
    add(buf, t, bell(freq, 0.9, amp))


def sfx_paper(buf, t, r, amp=0.26):
    add(buf, t, noise_hit(0.28, 0.065, amp, r, 3))


def sfx_boing(buf, t, r, amp=0.26):
    n = int(round(0.45 * SR))
    tt = np.arange(n) / SR
    f = 190 + 110 * np.sin(2 * np.pi * 11 * tt) * np.exp(-tt / 0.20)
    sig = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.18) * amp
    add(buf, t, sig)


def sfx_rumble(buf, t, r, amp=0.35, dur=1.4):
    n = int(round(dur * SR))
    tt = np.arange(n) / SR
    x = np.convolve(r.standard_normal(n), np.ones(60) / 60, mode="same")
    env = np.minimum(1, tt / 0.2) * np.minimum(1, (dur - tt) / 0.35)
    add(buf, t, (x * 0.7 + 0.35 * np.sin(2 * np.pi * 52 * tt)) * env * amp)


def sfx_shot(buf, t, r, amp=0.48):
    add(buf, t, noise_hit(0.60, 0.095, amp, r, 2))
    add(buf, t, tone(78, 0.45, 0.12, amp * 0.55))


def make_ambience(N, mode):
    """Deterministic low-level bed: night wind + distant forest crickets."""
    r = rng(4411)
    x = np.convolve(r.standard_normal(N), np.ones(240) / 240, mode="same")
    tt = np.arange(N) / SR
    swell = 0.55 + 0.45 * np.sin(2 * np.pi * tt / (11.0 if mode == "long" else 6.0))
    out = x * 0.14 * swell
    t = 0.7
    while t < N / SR:
        for k in range(3):
            add(out, t + k * 0.07, tone(3850 + 90 * k, 0.055, 0.018, 0.010, (1.0,)))
        t += 1.4
    return out


def motif_brass(buf, t, root, amp=0.10):
    """Hunter leitmotif: low muted brass triad."""
    for i, k in enumerate((1.0, 1.25, 1.5)):
        add(buf, t + i * 0.19, tone(root * k, 0.65, 0.26, amp, (1.0, 0.38, 0.15)))


def motif_beast(buf, t, amp=0.12):
    """Beast leitmotif: sub-drone + rising minor second."""
    add(buf, t, tone(55.0, 1.5, 0.65, amp, (1.0, 0.30, 0.10)))
    add(buf, t + 0.35, tone(58.27, 1.2, 0.55, amp * 0.8, (1.0, 0.22, 0.06)))


def motif_imp(buf, t, amp=0.08):
    """Devil-imp pizzicato tag (non-tragedy beats only)."""
    for i, f in enumerate((392.0, 466.16, 587.33, 466.16)):
        add(buf, t + i * 0.13, pluck(f, 0.30, amp))


def make_music(N, cuts, mode):
    """Dark-history 1930s rubber-hose stride bed + leitmotifs + ambience."""
    r = rng(1767)
    out = np.zeros(N)
    beat = 60.0 / 96.0
    notes = {"D2": 73.42, "A2": 110.0, "Bb2": 116.54, "C3": 130.81, "D3": 146.83,
             "E3": 164.81, "F3": 174.61, "G3": 196.0, "A3": 220.0, "Bb3": 233.08,
             "C4": 261.63, "D4": 293.66, "E4": 329.63, "F4": 349.23, "G4": 392.0,
             "A4": 440.0, "C5": 523.25, "D5": 587.33}
    bass_cycle = ["D2", "A2", "Bb2", "A2", "G3", "F3", "E3", "A2"]
    chords = [["D3", "F3", "A3"], ["Bb2", "D3", "F3"], ["G3", "Bb3", "D4"], ["A3", "C4", "E4"]]
    melody = [None, "A4", "F4", "D4", "E4", "F4", "A4", None,
              "G4", "F4", "E4", "D4", "C5", None, "A4", None]
    t = 0.0
    step = 0
    while t < N / SR:
        # upright bass on every beat
        b = notes[bass_cycle[step % len(bass_cycle)]]
        add(out, t, tone(b, beat * 0.95, 0.24, 0.18, (1.0, 0.22, 0.06)))
        # oom-pah piano chord on off-beats
        if step % 2 == 1:
            ch = chords[(step // 8) % len(chords)]
            for k, nm in enumerate(ch):
                add(out, t + 0.01 * k, pluck(notes[nm], 0.42, 0.075))
        # muted brass / music-box melody every 2 beats
        m = melody[step % len(melody)]
        if m and step % 2 == 0:
            add(out, t, bell(notes[m] * 0.5, 0.95, 0.055))
        # brush hat + soft snare
        add(out, t, noise_hit(0.06, 0.018, 0.045, r, 6))
        if step % 4 == 2:
            add(out, t, noise_hit(0.14, 0.038, 0.055, r, 4))
        t += beat
        step += 1
    # character leitmotifs anchored to real chapter/cue windows
    edges = ([(cuts[i], cuts[i + 1]) for i in range(len(cuts) - 1)]
             if cuts and isinstance(cuts[0], (int, float)) else cuts) or []
    if mode == "long":
        for i, (a, b) in enumerate(edges):
            if i in (0, 2, 4):
                motif_beast(out, max(0.0, a + 0.15), 0.11)
            if i in (5, 6):
                motif_brass(out, max(0.0, a + 0.25), 146.83, 0.09)
            if i == 8:
                motif_imp(out, max(0.0, b - 2.2), 0.07)
    else:
        for a, b in edges[:3]:
            motif_beast(out, max(0.0, a + 0.1), 0.09)
        if edges:
            motif_brass(out, min(N / SR - 1.5, edges[1][0] + 0.2), 146.83, 0.08)
    out += make_ambience(N, mode) * 0.55
    return out


def load_accents(N, manifest_path, log_path=None):
    """Optional real licensed WAV accents: manifest = [{time, file, gain}, ...]."""
    out = np.zeros(N)
    if not manifest_path or not os.path.exists(manifest_path):
        return out
    cfg = json.load(open(manifest_path, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(manifest_path))
    used = []
    for c in cfg if isinstance(cfg, list) else cfg.get("accents", []):
        p = os.path.join(base, c["file"])
        if not os.path.exists(p):
            continue
        v, vsr = sf.read(p)
        if v.ndim > 1:
            v = v.mean(axis=1)
        if vsr != SR:
            from math import gcd
            g = gcd(vsr, SR)
            v = resample_poly(v, SR // g, vsr // g)
        v = v.astype(np.float64)
        pk = np.max(np.abs(v)) + 1e-9
        v = v / pk * float(c.get("gain", 0.25))
        add(out, float(c["time"]), v)
        used.append("%s @ %.3fs gain %.3f" % (c["file"], float(c["time"]), float(c.get("gain", 0.25))))
    if log_path is not None:
        with open(log_path, "w", encoding="utf-8") as f:
            f.write("# Real SFX accents used (see SOURCES.md in the accent directory)\n")
            f.write("\n".join(used) + ("\n" if used else "(none)\n"))
    return out


def make_sfx(N, cues, cuts, mode):
    r = rng(1764)
    out = np.zeros(N)
    if mode == "short":
        for i, a, b, txt in cues:
            if i == 1:
                sfx_rumble(out, max(0.0, a - 0.15), r, 0.30, min(1.6, b - a + 0.4))
            elif any(w in txt.lower() for w in ("bullet", "medal", "holy", "silver", "fired", "prayed")):
                sfx_ping(out, a, r, 0.24, 1180 if "bullet" in txt.lower() or "silver" in txt.lower() else 880)
            elif any(w in txt.lower() for w in ("written", "literature", "report", "surgeon", "examined")):
                sfx_paper(out, a, r, 0.22)
            elif any(w in txt.lower() for w in ("legend", "no evidence", "wolf", "chastel", "1767")):
                sfx_thud(out, a, r, 0.26)
            else:
                sfx_whoosh(out, a, r, 0.16)
        # punctuation for the final beat
        if cues:
            sfx_ping(out, max(0, cues[-1][1] - 0.55), r, 0.22, 740)
    else:
        # chapter transitions + spot cues derived from the real chapter text
        desc = ["Hook", "Promise", "The Land of Wolves", "What Witnesses Saw", "The Panic",
                "The King's Hunter", "The Last Shot", "The Theories", "Payoff", "CTA + next-video tease"]
        pairs = ([(cuts[i], cuts[i + 1]) for i in range(len(cuts) - 1)]
                 if cuts and isinstance(cuts[0], (int, float)) else cuts)
        for i, (a, b) in enumerate(pairs):
            if i == 0:
                sfx_rumble(out, 0.05, r, 0.34, 2.0)
                sfx_ping(out, 0.4, r, 0.22, 620)
            elif i == 2:
                sfx_whoosh(out, a, r, 0.26)
            elif i == 3 or i == 4:
                sfx_rumble(out, a, r, 0.28, 1.4)
                sfx_thud(out, a + 0.2, r, 0.28)
            elif i == 5:
                sfx_boing(out, a, r, 0.20)
            elif i == 6:
                sfx_shot(out, a + 0.45, r, 0.36)
                sfx_ping(out, a + 1.1, r, 0.26, 1320)
            elif i == 7:
                sfx_paper(out, a, r, 0.28)
                sfx_ping(out, a + 1.2, r, 0.20, 880)
            elif i == 8:
                sfx_thud(out, a, r, 0.30)
                sfx_ping(out, a + 0.6, r, 0.24, 740)
            else:
                sfx_whoosh(out, a, r, 0.22)
    return out


def true_peak(x):
    """Chunked 4x-oversampled true peak (constant memory for long films)."""
    step = 1 << 18
    ov = 64
    peak = 0.0
    for s in range(0, len(x), step):
        lo, hi = max(0, s - ov), min(len(x), s + step + ov)
        seg = resample_poly(x[lo:hi], 4, 1)
        peak = max(peak, float(np.max(np.abs(seg))))
    return peak


def tp_limit(x, ceil, win_ms=4.0, iters=4):
    """Chunked 4x-oversampled lookahead limiter — constant memory."""
    x = x.astype(np.float32)
    win4 = int(win_ms * SR * 4 / 1000) | 1
    step = 1 << 18
    ov = int(win_ms * SR / 1000) + 512
    for _ in range(iters):
        gain = np.ones(len(x), dtype=np.float32)
        for s in range(0, len(x), step):
            lo, hi = max(0, s - ov), min(len(x), s + step + ov)
            seg4 = resample_poly(x[lo:hi].astype(np.float64), 4, 1).astype(np.float32)
            e4 = maximum_filter1d(np.abs(seg4), size=win4, mode="nearest")
            g4 = np.minimum(1.0, ceil / np.maximum(e4, 1e-9))
            g4 = uniform_filter1d(g4, size=win4, mode="nearest")
            g = np.clip(resample_poly(g4, 1, 4)[:hi - lo], 0, 1).astype(np.float32)
            end = min(len(x), s + step)
            gain[s:end] = np.minimum(gain[s:end], g[s - lo:end - lo])
        x *= gain
        sp = float(np.max(np.abs(x)))
        if sp > ceil:
            x *= ceil / sp
        if sp <= ceil * 0.999:
            break
    return x


def read_voice(path):
    v, vsr = sf.read(path)
    if v.ndim > 1:
        v = v.mean(axis=1)
    if vsr != SR:
        from math import gcd
        g = gcd(vsr, SR)
        v = resample_poly(v, SR // g, vsr // g)
    return v.astype(np.float64)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cues", required=True)
    ap.add_argument("--mode", default="short", choices=["short", "long"])
    ap.add_argument("--accents", default="", help="Optional JSON manifest of licensed real WAV SFX accents")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    voice = read_voice(a.voice)
    N = len(voice)
    cfg = json.load(open(a.cues, encoding="utf-8"))
    cuts = cfg["cuts"]
    cues = [(c["n"], c["start"], c["end"], c["text"]) for c in cfg["cues"]] if cfg.get("cues") else []
    music = make_music(N, cuts, a.mode)
    sfx = make_sfx(N, cues, cuts, a.mode)
    accents = load_accents(N, a.accents, os.path.join(a.out, "ACCENTS_USED.txt"))
    if accents.any():
        sfx += accents * 0.75
        print("real SFX accents loaded", flush=True)

    kv = int(0.02 * SR)
    venv = np.convolve(np.abs(voice), np.ones(kv) / kv, mode="same")
    active = venv > 0.008
    speech_rms = float(np.sqrt(np.mean(voice[active] ** 2))) if active.any() else 0.05
    ref = speech_rms
    music *= (MUSIC_GAIN * ref) / (np.sqrt(np.mean(music ** 2)) + 1e-9)
    sfx *= (SFX_GAIN * ref) / (np.sqrt(np.mean(sfx ** 2)) + 1e-9)

    key = active.astype(np.float64)
    env = np.convolve(key, np.ones(int(0.03 * SR)) / int(0.03 * SR), mode="same")
    env = maximum_filter1d(env, size=int(0.05 * SR) | 1, mode="nearest")
    env = np.convolve(env, np.ones(int(0.05 * SR)) / int(0.05 * SR), mode="same")
    env = np.clip(env, 0, 1)
    duck = 1.0 - DUCK_DEPTH * env
    music *= duck
    sfx *= duck
    sf.write(os.path.join(a.out, "music_ducked.wav"), music.astype(np.float32), SR)
    sf.write(os.path.join(a.out, "sfx_ducked.wav"), sfx.astype(np.float32), SR)

    mix = np.tanh((voice + music + sfx) * 1.04)
    for _ in range(6):
        rms = np.sqrt(np.mean(mix ** 2))
        mix *= (10 ** (-16.3 / 20.0)) / (rms + 1e-9)
        mix = tp_limit(mix, TP_CEIL)
    fade = int(0.24 * SR)
    mix[-fade:] *= np.linspace(1, 0, fade) ** 1.3
    mix = mix.astype(np.float32)
    sf.write(os.path.join(a.out, "final_audio.wav"), np.column_stack([mix, mix]), SR, subtype="PCM_16")
    print("dur %.3fs | speech RMS %.2f dBFS | music %.2f | sfx %.2f | duck min %.3f | WAV rms %.2f dBFS | sample peak %.3f | est TP %.2f dBTP" % (
        N / SR, 20 * math.log10(ref + 1e-9), 20 * math.log10(MUSIC_GAIN * ref + 1e-9),
        20 * math.log10(SFX_GAIN * ref + 1e-9), duck.min(),
        20 * math.log10(np.sqrt(np.mean(mix.astype(np.float64) ** 2)) + 1e-12),
        float(np.max(np.abs(mix))), 20 * math.log10(true_peak(mix.astype(np.float64)) + 1e-12)), flush=True)


if __name__ == "__main__":
    main()
