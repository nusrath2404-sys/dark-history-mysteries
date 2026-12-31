#!/usr/bin/env python3
"""Final mix for a Rubber-Hose Toon Short (no-VO caption cards OR a supplied voiceover).

Shorts rule, no narrator (caption cards carry the story):
  reference speech RMS = -16.5 dBFS RMS
  music stem  -> 50 % of reference RMS
  SFX stem    -> 75 % of reference RMS
  both sidechain-ducked -62 % under caption-card intervals (`CAPTIONS` t0..t1),
  full level in the gaps; un-ducked end card is eased down by --endtrim dB
  (ramp from 0.30 s before END_T = CUTS[6] to END_T) so it does not jump over captions.
Then tanh glue, soft normalize to --target (WAV RMS dBFS), 4x-oversampled true-peak
limiter ceiling --tp, 0.24 s tail fade.  Output: final_audio.wav (stereo 48 kHz PCM_16).

Tuned defaults: --target -16.3 --tp 0.70 --endtrim 6.0  -> WAV RMS -16.3 dBFS, est TP
-3.1 dBTP; after AAC the MP4 measures about -14.1 LUFS / TP -2.0 dBFS.
Re-measure the MP4 (not the WAV) with ebur128=peak=true; keep TP after AAC >= -1.0 dBFS.

Usage: mix_promo.py [--target -16.3] [--tp 0.70] [--endtrim 6.0] [--voice voice.wav]

With --voice: voice 100 %, music 50 % and SFX 75 % of the voice's speech RMS,
both sidechain-ducked -62 % under the voice-derived envelope (never edits or
re-times the VO); writes music_ducked.wav + sfx_ducked.wav for loudness_check.py.
"""
import os, sys
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from scipy.ndimage import maximum_filter1d, uniform_filter1d

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import promo_timings as _TM
CAPTIONS, CUTS, DUR = _TM.CAPTIONS, _TM.CUTS, _TM.DUR
OUT_CUTS, OUT_DUR = _TM.OUT_CUTS, _TM.OUT_DUR

SR = 48000
REF_RMS = 10 ** (-16.5 / 20.0)
MUSIC_GAIN, SFX_GAIN = 0.50, 0.75
DUCK_DEPTH = 0.62

args = sys.argv[1:]
TARGET_DB = -16.3
TP_CEIL = 0.70
END_TRIM_DB = 6.0      # master-fader ride on the un-ducked end card so it does not jump over captions
VOICE_FILE = None
i = 0
while i < len(args):
    if args[i] == "--target":
        TARGET_DB = float(args[i + 1]); i += 2
    elif args[i] == "--tp":
        TP_CEIL = float(args[i + 1]); i += 2
    elif args[i] == "--endtrim":
        END_TRIM_DB = float(args[i + 1]); i += 2
    elif args[i] == "--voice":
        VOICE_FILE = args[i + 1]; i += 2
    else:
        i += 1


def true_peak(x):
    return float(np.max(np.abs(resample_poly(x, 4, 1))))


def tp_limit(x, ceil, win_ms=4.0, iters=4):
    win4 = int(win_ms * SR * 4 / 1000) | 1
    for _ in range(iters):
        x4 = resample_poly(x, 4, 1)
        e4 = maximum_filter1d(np.abs(x4), size=win4, mode="nearest")
        if e4.max() <= ceil:
            break
        g4 = np.minimum(1.0, ceil / np.maximum(e4, 1e-9))
        g4 = uniform_filter1d(g4, size=win4, mode="nearest")
        g = resample_poly(g4, 1, 4)[:len(x)]
        g = np.minimum(g, 1.0)
        x = x * g
        sp = np.max(np.abs(x))
        if sp > ceil:
            x *= ceil / sp
    return x


def main():
    music, sr = sf.read(os.path.join(HERE, "music.wav"))
    sfx, _ = sf.read(os.path.join(HERE, "sfx.wav"))
    if music.ndim > 1:
        music = music[:, 0]
    if sfx.ndim > 1:
        sfx = sfx[:, 0]
    voice = None
    if VOICE_FILE:
        vp = VOICE_FILE if os.path.isabs(VOICE_FILE) else os.path.join(HERE, VOICE_FILE)
        v, vsr = sf.read(vp)
        if v.ndim > 1:
            v = v.mean(axis=1)
        if vsr != SR:
            from math import gcd
            g = gcd(vsr, SR)
            v = resample_poly(v, SR // g, vsr // g)
        voice = v.astype(np.float64)
    N = len(voice) if voice is not None else int(round(DUR * SR))
    music = music[:N].astype(np.float64)
    sfx = sfx[:N].astype(np.float64)
    if len(music) < N:
        music = np.pad(music, (0, N - len(music)))
    if len(sfx) < N:
        sfx = np.pad(sfx, (0, N - len(sfx)))

    if voice is not None:
        kv = int(.02 * SR)
        venv = np.convolve(np.abs(voice), np.ones(kv) / kv, mode="same")
        active = venv > 0.008
        speech_rms = float(np.sqrt(np.mean(voice[active] ** 2))) if active.any() else REF_RMS
        ref = speech_rms
    else:
        ref = REF_RMS
    music *= (MUSIC_GAIN * ref) / (np.sqrt(np.mean(music ** 2)) + 1e-9)
    sfx *= (SFX_GAIN * ref) / (np.sqrt(np.mean(sfx ** 2)) + 1e-9)
    pre = {k: float(20 * np.log10(np.sqrt(np.mean(a ** 2)) + 1e-9)) for k, a in (("music", music), ("sfx", sfx))}

    # duck key = voice envelope (VO mode) or caption "speech" beats (no-VO mode), smoothed
    key = np.zeros(N)
    if voice is not None:
        key[active] = 1.0
    else:
        for c in CAPTIONS:
            a, b = int(round(c["t0"] * SR)), int(round(c["t1"] * SR))
            key[max(0, a):min(N, b)] = 1.0
    k = int(.03 * SR)
    env = np.convolve(key, np.ones(k) / k, mode="same")
    env = maximum_filter1d(env, size=int(.05 * SR) | 1, mode="nearest")
    k2 = int(.05 * SR)
    env = np.convolve(env, np.ones(k2) / k2, mode="same")
    env = np.clip(env, 0, 1)
    duck = 1.0 - DUCK_DEPTH * env
    music *= duck
    sfx *= duck
    if voice is not None:
        sf.write(os.path.join(HERE, "music_ducked.wav"), music.astype(np.float32), SR)
        sf.write(os.path.join(HERE, "sfx_ducked.wav"), sfx.astype(np.float32), SR)
    print("promo dur %.3fs | pre-duck RMS music %.2f sfx %.2f (ref %.2f => ratios %.2f / %.2f)" % (
        N / SR, pre["music"], pre["sfx"], 20 * np.log10(ref),
        pre["music"] - 20 * np.log10(ref), pre["sfx"] - 20 * np.log10(ref)), flush=True)
    print("  duck min %.2f (%.1f dB), ducked fraction %.1f%% of time" % (
        duck.min(), 20 * np.log10(max(duck.min(), 1e-9)), 100.0 * np.mean(env > 0.5)), flush=True)

    mix0 = (voice if voice is not None else 0.0) + music + sfx
    for j in sorted(OUT_CUTS):
        label, a, b = "S%d" % j, OUT_CUTS[j], OUT_CUTS.get(j + 1, OUT_DUR)
        seg = mix0[int(a * SR):int(b * SR)]
        print("  pre-normalize %s %.2f-%.2f rms %.2f dBFS peak %.3f" % (
            label, a, b, 20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9), float(np.max(np.abs(seg)))), flush=True)

    # master-fader ride (no-VO only): ease the un-ducked end card down by END_TRIM_DB.
    # Ramp starts 0.30 s before END_T (last cut = end-card start; 36.0 s in the 42 s example).
    master = 1.0
    if voice is None:
        end_t = float(CUTS[max(CUTS)])
        tt = np.arange(N) / SR
        u = np.clip((tt - (end_t - 0.30)) / 0.32, 0, 1)
        u = u * u * (3 - 2 * u)
        master = 10 ** (-END_TRIM_DB * u / 20.0)
        print("  master end-card trim %.1f dB (ramp %.2f-%.2f)" % (END_TRIM_DB, end_t - 0.30, end_t + 0.02), flush=True)
    mix = np.tanh(mix0 * 1.04) * master
    for _ in range(6):
        rms = np.sqrt(np.mean(mix ** 2))
        mix *= (10 ** (TARGET_DB / 20.0)) / (rms + 1e-9)
        mix = tp_limit(mix, TP_CEIL)
    fade = int(.24 * SR)
    mix[-fade:] *= np.linspace(1, 0, fade) ** 1.3
    mix = mix.astype(np.float32)
    out = os.path.join(HERE, "final_audio.wav")
    sf.write(out, np.column_stack([mix, mix]), SR, subtype="PCM_16")
    tp = true_peak(mix.astype(np.float64))
    print("  wrote final_audio.wav  target %.2f  rms %.2f dBFS  sample peak %.3f  est TP %.2f dBTP" % (
        TARGET_DB, 20 * np.log10(np.sqrt(np.mean(mix.astype(np.float64) ** 2)) + 1e-12),
        float(np.max(np.abs(mix))), 20 * np.log10(tp + 1e-12)), flush=True)
    # per-section post-normalize RMS (caption sections vs end card)
    for j in sorted(OUT_CUTS):
        label, a, b = "S%d" % j, OUT_CUTS[j], OUT_CUTS.get(j + 1, OUT_DUR)
        seg = mix.astype(np.float64)[int(a * SR):int(b * SR)]
        print("  final %s %.2f-%.2f rms %.2f dBFS peak %.2f dBFS" % (
            label, a, b, 20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-12),
            20 * np.log10(np.max(np.abs(seg)) + 1e-12)), flush=True)


if __name__ == "__main__":
    main()
