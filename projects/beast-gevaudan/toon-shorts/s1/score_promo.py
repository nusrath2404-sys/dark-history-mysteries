#!/usr/bin/env python3
"""Build both sound stems for a Rubber-Hose Toon video -> music.wav + sfx.wav (48 kHz stereo).

Usage: python score_promo.py
"""
import os, sys, time
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import score_lib as LI
import score_music as MU
import score_sfx as SF
from promo_timings import DUR, CAPTIONS, CUTS, OUT_CUTS, OUT_DUR

try:                              # licensed real foley is summed into the SFX stem if present
    import score_foley as FO
except Exception:                 # pragma: no cover
    FO = None


def _foley():
    if FO is None:
        return None
    if not (os.path.exists(os.path.join(HERE, "foley", "MANIFEST.json"))
            or getattr(__import__("promo_timings"), "FOLEY_CUES", None)):
        return None
    f = FO.build_foley()
    sf.write(os.path.join(HERE, "foley.wav"), np.column_stack([f, f]), LI.SR, subtype="PCM_16")
    return f


def main():
    t0 = time.time()
    MU.build_music()
    SF.build_sfx()
    foley = _foley()
    mus = np.tanh(LI.music * 1.05)
    sx = np.tanh((LI.sfx + (foley if foley is not None else 0.0)) * 1.02)
    N = LI.N
    SR = LI.SR
    env = np.ones(N)
    f_in = int(.02 * SR)
    env[:f_in] = np.linspace(0, 1, f_in)
    f_out = int(.26 * SR)
    env[-f_out:] = np.linspace(1, 0, f_out) ** 1.4
    mus *= env
    sx *= env
    for name, arr in (("music.wav", mus), ("sfx.wav", sx)):
        p = os.path.join(HERE, name)
        sf.write(p, np.column_stack([arr, arr]), SR, subtype="PCM_16")
        print("wrote %-10s dur %.3fs rms %.2f dB peak %.3f" % (
            name, len(arr) / SR, 20 * np.log10(np.sqrt(np.mean(arr ** 2)) + 1e-9), float(np.max(np.abs(arr)))), flush=True)
    # quick per-scene RMS summary of the raw stems
    for k in sorted(OUT_CUTS):
        a, b = int(OUT_CUTS[k] * SR), int(OUT_CUTS.get(k + 1, OUT_DUR) * SR)
        print("  S%d %.2f-%.2f  music %.1f dB  sfx %.1f dB" % (
            k, a / SR, b / SR,
            20 * np.log10(np.sqrt(np.mean(mus[a:b] ** 2)) + 1e-9),
            20 * np.log10(np.sqrt(np.mean(sx[a:b] ** 2)) + 1e-9)), flush=True)
    print("done in %.1fs" % (time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
