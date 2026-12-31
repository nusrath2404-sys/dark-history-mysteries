#!/usr/bin/env python3
"""Beast of Gevaudan Shorts — procedural music/SFX bed + VO mix, mastered to -14 LUFS.

  python short_audio.py --short 1 --out audio/short1.wav

Reads vo/short<N>_vo.wav (locked am_liam cut), synthesises a deterministic dark
drone + heartbeat + impacts/risers keyed to the on-screen beat cuts, mixes under
the VO, then measures with ffmpeg ebur128 and applies gain + limiter to land at
-14 LUFS integrated / true peak <= -1.0 dBFS (48 kHz stereo s16 output).
"""
import argparse, json, math, os, re, subprocess, sys, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000

# beat cuts mirror SHORT_CUTS in short_render.py
BEATS = {
    1: dict(dur=27.00,
            cuts=[4.45, 8.45, 10.10, 11.40, 13.70, 17.80, 24.10],
            impacts=[(0.04, 1.00), (4.45, 0.70), (8.45, 1.00), (10.10, 1.00), (11.45, 0.65),
                     (13.70, 0.85), (17.80, 0.90), (24.10, 0.65)],
            risers=[4.45, 8.45, 10.10, 11.40, 13.70, 17.80, 24.10],
            ticks=dict(start=13.95, count=14, step=0.099),
            heart=[(0.0, 4.4, 0.86), (4.5, 8.4, 0.95), (8.5, 13.6, 1.00), (13.8, 17.7, 0.82),
                   (17.9, 24.0, 0.95), (24.2, 27.0, 1.15)],
            drone=dict(base=1.0)),
    2: dict(dur=24.1666667,
            cuts=[4.10, 6.48, 10.35, 14.00, 17.45, 20.20],
            impacts=[(0.04, 0.95), (4.10, 0.65), (6.48, 0.75), (10.35, 0.80), (14.00, 0.55),
                     (17.45, 1.25), (18.04, 1.00), (18.66, 0.85), (20.20, 0.80)],
            risers=[4.10, 6.48, 10.35, 14.00, 17.45, 20.20],
            ticks=None,
            stamp=(18.04, 1.0),
            heart=[(0.0, 10.2, 0.90), (10.4, 13.9, 0.95), (14.0, 17.4, 1.20),
                   (17.5, 20.1, 1.10), (20.3, 24.2, 0.86)],
            drone=dict(base=1.0)),
}


def read_wav(path):
    with wave.open(path, "rb") as w:
        assert w.getsampwidth() == 2, "expects 16-bit PCM"
        n = w.getnframes(); sr = w.getframerate(); ch = w.getnchannels()
        x = np.frombuffer(w.readframes(n), dtype="<i2").astype(np.float32) / 32768.0
        if ch > 1:
            x = x.reshape(-1, ch).mean(axis=1)
    if sr != SR:
        idx = np.linspace(0, len(x) - 1, int(round(len(x) * SR / sr)))
        x = np.interp(idx, np.arange(len(x)), x).astype(np.float32)
    return x


def write_wav(path, x, sr=SR):
    x = np.clip(x, -0.999, 0.999)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((x * 32767.0).astype("<i2").tobytes())


def add(buf, y, at):
    i0 = int(round(at * SR))
    if i0 >= len(buf):
        return
    n = min(len(y), len(buf) - i0)
    buf[i0:i0 + n] += y[:n]


def noise_band(n, rng, f_lo, f_hi):
    w = rng.standard_normal(n).astype(np.float32)
    W = np.fft.rfft(w)
    f = np.fft.rfftfreq(n, 1.0 / SR)
    mask = 1.0 / (1.0 + (f / f_hi) ** 4) * (1.0 - 1.0 / (1.0 + (f / max(40.0, f_lo)) ** 4))
    y = np.fft.irfft(W * mask, n).astype(np.float32)
    return y / (np.abs(y).max() + 1e-9)


def boom(amp, rng, f0=74.0, f1=36.0, dur=0.60, decay=7.0, click=0.35):
    L = int(dur * SR); tt = np.arange(L, dtype=np.float32) / SR
    freq = f1 + (f0 - f1) * np.exp(-tt * 16.0)
    ph = 2 * np.pi * np.cumsum(freq) / SR
    y = np.sin(ph) * np.exp(-tt * decay)
    c = int(0.02 * SR)
    y[:c] += click * noise_band(c, rng, 800, 4500) * np.exp(-np.arange(c) / (0.004 * SR))
    return (amp * y).astype(np.float32)


def riser(dur, rng, amp=1.0):
    L = int(dur * SR); tt = np.arange(L, dtype=np.float32) / SR
    n = noise_band(L, rng, 350, 2400)
    env = (tt / dur) ** 2.6
    tone = np.sin(2 * np.pi * np.cumsum(140 + 240 * (tt / dur) ** 1.6) / SR).astype(np.float32)
    return (amp * (0.75 * n + 0.25 * tone) * env).astype(np.float32)


def tick(amp, rng, f=1900.0, dur=0.045):
    L = int(dur * SR); tt = np.arange(L, dtype=np.float32) / SR
    y = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 95.0)
    y[:60] += 0.5 * rng.standard_normal(60).astype(np.float32) * np.linspace(1, 0, 60)
    return (amp * y).astype(np.float32)


def build_stem(short, dur, rng):
    cfg = BEATS[short]
    n = int(round(dur * SR))
    t = np.arange(n, dtype=np.float32) / SR
    stem = np.zeros(n, dtype=np.float32)

    # --- dark drone bed -------------------------------------------------
    dr = (0.50 * np.sin(2 * np.pi * 55.00 * t) +
          0.36 * np.sin(2 * np.pi * 82.41 * t + 0.4) +
          0.26 * np.sin(2 * np.pi * 110.00 * t + 1.1) +
          0.14 * np.sin(2 * np.pi * 164.81 * t + 0.2)).astype(np.float32)
    lfo = (0.72 + 0.20 * np.sin(2 * np.pi * 0.09 * t) + 0.08 * np.sin(2 * np.pi * 0.31 * t + 1.0)).astype(np.float32)
    dr *= lfo
    wind = noise_band(n, rng, 60, 420) * (0.55 + 0.25 * np.sin(2 * np.pi * 0.13 * t + 0.7)).astype(np.float32)
    stem += 0.055 * dr + 0.050 * wind

    # --- heartbeat (lub-dub) -------------------------------------------
    for (a, b, period) in cfg["heart"]:
        tt = a
        while tt < b - 0.05:
            add(stem, boom(0.085, rng, f0=62, f1=38, dur=0.26, decay=13, click=0.05), tt)
            add(stem, boom(0.060, rng, f0=54, f1=34, dur=0.22, decay=15, click=0.03), tt + 0.155)
            tt += period

    # --- impacts on every cut ------------------------------------------
    for (tc, amp) in cfg["impacts"]:
        add(stem, boom(0.34 * amp, rng, f0=78, f1=34, dur=0.75, decay=6.5, click=0.30), tc)

    # --- risers into cuts ----------------------------------------------
    for tc in cfg["risers"]:
        r = riser(0.42, rng, amp=0.16)
        add(stem, r, tc - 0.42)

    # --- counter ticks (short 1: 100+) ---------------------------------
    if cfg.get("ticks"):
        tk = cfg["ticks"]
        for i in range(tk["count"]):
            f = 1500 + 28 * i
            add(stem, tick(0.075 * (0.6 + 0.4 * i / tk["count"]), rng, f=f), tk["start"] + i * tk["step"])

    # --- stamp slam (short 2: WRONG) -----------------------------------
    if cfg.get("stamp"):
        ts, amp = cfg["stamp"]
        add(stem, boom(0.36 * amp, rng, f0=95, f1=40, dur=0.5, decay=9, click=0.6), ts)
        add(stem, noise_band(int(0.09 * SR), rng, 900, 5000) * np.linspace(1, 0, int(0.09 * SR)) ** 2 * 0.16, ts)

    stem /= (np.abs(stem).max() + 1e-9)
    stem *= 0.32
    return stem


def analyze(path):
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    txt = p.stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", txt)[-1])
    TP = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", txt)[-1])
    LRA = float(re.findall(r"LRA:\s+(-?[\d.]+) LU", txt)[-1])
    return I, TP, LRA


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--short", type=int, choices=[1, 2], required=True)
    ap.add_argument("--vo", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--target", type=float, default=-14.0)
    a = ap.parse_args()
    dur = BEATS[a.short]["dur"]
    vo_path = a.vo or os.path.join(HERE, "vo", "short%d_vo.wav" % a.short)
    out_path = a.out or os.path.join(HERE, "audio", "short%d.wav" % a.short)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    os.makedirs(os.path.join(HERE, "audio"), exist_ok=True)

    vo = read_wav(vo_path)
    n = int(round(dur * SR))
    if len(vo) < n:
        vo = np.pad(vo, (0, n - len(vo)))
    vo = vo[:n]
    # tiny fades on the VO edges to kill clicks
    f = int(0.01 * SR)
    vo[:f] *= np.linspace(0, 1, f, dtype=np.float32)
    vo[-f:] *= np.linspace(1, 0, f, dtype=np.float32)
    rng = np.random.default_rng(1000 + a.short)
    stem = build_stem(a.short, dur, rng)[:n]
    mix = vo + stem

    # normalise mix into the raw file with headroom, measure, then linear gain + limiter
    peak = float(np.abs(mix).max())
    gain_pre = 0.85 / max(peak, 1e-6)
    raw = os.path.join(HERE, "audio", "short%d_raw.wav" % a.short)
    write_wav(raw, mix * gain_pre)
    I, TP, LRA = analyze(raw)
    gain = a.target - I
    af = "volume=%.3fdB,alimiter=limit=0.891:attack=5:release=60:level=disabled,aresample=48000" % gain
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", af, "-ac", "2", "-ar", "48000",
                    "-c:a", "pcm_s16le", out_path], check=True)
    I2, TP2, LRA2 = analyze(out_path)
    print(json.dumps({"short": a.short, "vo": vo_path, "out": out_path,
                      "dur": round(len(vo) / SR, 3),
                      "raw_I": I, "gain_db": round(gain, 2),
                      "final_I": I2, "final_TP": TP2, "LRA": LRA2}))


if __name__ == "__main__":
    main()
