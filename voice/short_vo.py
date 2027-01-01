#!/usr/bin/env python3
"""Shorts VO synthesis (Kokoro v1.0) — one clip per cue, real timings.

Reads voice/shorts_cues/*.json (each file = one Short in one language: metadata +
list of cue texts), synthesises every cue with Kokoro, trims head/tail silence,
joins the clips with a short fixed gap, writes:

  <outdir>/<slug>.wav         24 kHz mono 16-bit full VO
  <outdir>/<slug>_cues.json   {duration, voice, speed, lang, cues:[{start,end,text}]}
  <outdir>/report.txt         run summary + per-cue start/end/duration

Example:
  python voice/short_vo.py --cues-dir voice/shorts_cues --outdir out \
      --voice-en am_onyx --speed-en 1.2 --voice-hi hm_omega --speed-hi 1.2 --only all
"""
import argparse
import json
import os
import time
import wave

import numpy as np
from kokoro_onnx import Kokoro

MODEL = os.environ.get("KOKORO_MODEL", os.path.join(os.getcwd(), "kokoro-v1.0.onnx"))
VOICES = os.environ.get("KOKORO_VOICES", os.path.join(os.getcwd(), "voices-v1.0.bin"))
SR = 24000


def write_wav(path, samples, sr=SR):
    pcm = np.clip(np.asarray(samples, dtype=np.float32), -1.0, 1.0)
    data = (pcm * 32767.0).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(data.tobytes())


def trim_silence(x, thresh=0.006, pad_head=0.02, pad_tail=0.05):
    """Cut leading/trailing near-silence from one Kokoro clip (keeps speech intact)."""
    idx = np.where(np.abs(x) > thresh)[0]
    if len(idx) == 0:
        return x
    i0 = max(0, int(idx[0]) - int(pad_head * SR))
    i1 = min(len(x), int(idx[-1]) + int(pad_tail * SR))
    return x[i0:i1]


def build_one(k, cfg, outdir, voice, speed):
    slug = cfg["slug"]
    lang = cfg["lang"]
    lead = np.zeros(int(round(cfg.get("lead", 0.14) * SR)), dtype=np.float32)
    gap = np.zeros(int(round(cfg.get("gap", 0.16) * SR)), dtype=np.float32)
    tail = np.zeros(int(round(cfg.get("tail", 0.30) * SR)), dtype=np.float32)
    parts = [lead]
    cur = len(lead) / SR
    cues = []
    rows = []
    for i, item in enumerate(cfg["cues"], 1):
        text = item if isinstance(item, str) else item["text"]
        t0 = time.time()
        samples, sr = k.create(text, voice=voice, speed=speed, lang=lang)
        samples = np.asarray(samples, dtype=np.float32)
        if sr != SR:
            n = int(round(len(samples) * SR / sr))
            samples = np.interp(np.linspace(0, len(samples) - 1, n), np.arange(len(samples)), samples).astype(np.float32)
        clip = trim_silence(samples)
        start = cur
        dur = len(clip) / SR
        end = start + dur
        cues.append({"start": round(start, 3), "end": round(end, 3), "text": text})
        rows.append((i, start, end, dur, len(text.split()), time.time() - t0, text))
        parts.append(clip)
        cur = end
        if i != len(cfg["cues"]):
            parts.append(gap)
            cur += len(gap) / SR
    parts.append(tail)
    full = np.concatenate(parts)
    peak = float(np.max(np.abs(full))) if len(full) else 0.0
    gain = 1.0
    if peak > 0.95:
        gain = 0.95 / peak
    full = full * gain
    wav_path = os.path.join(outdir, f"{slug}.wav")
    write_wav(wav_path, full)
    total = len(full) / SR
    meta = {
        "slug": slug,
        "short": cfg.get("short"),
        "lang": lang,
        "voice": voice,
        "speed": speed,
        "duration": round(total, 4),
        "peak": round(float(np.max(np.abs(full))), 4),
        "gain": round(gain, 4),
        "cues": cues,
    }
    with open(os.path.join(outdir, f"{slug}_cues.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
        f.write("\n")
    lines = [f"=== {slug}  voice={voice} lang={lang} speed={speed} cues={len(cues)} total={total:.2f}s peak={meta['peak']} gain={gain:.3f} ==="]
    lines.append("  n   start    end     dur   words   gen  text")
    for (i, start, end, dur, words, gen, text) in rows:
        lines.append(f"  {i:2d} {start:6.2f} {end:6.2f} {dur:6.2f} {words:5d} {gen:5.1f}s  {text}")
    print("\n".join(lines), flush=True)
    return total, lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cues-dir", default="voice/shorts_cues")
    ap.add_argument("--outdir", default="out")
    ap.add_argument("--voice-en", default="am_onyx")
    ap.add_argument("--speed-en", type=float, default=1.2)
    ap.add_argument("--voice-hi", default="hm_omega")
    ap.add_argument("--speed-hi", type=float, default=1.2)
    ap.add_argument("--only", default="all", choices=["all", "en", "hi"])
    a = ap.parse_args()

    os.makedirs(a.outdir, exist_ok=True)
    import glob, re
    files = sorted(glob.glob(os.path.join(a.cues_dir, "short*_*.json")),
                   key=lambda p: (int(re.search(r"short(\d+)", os.path.basename(p)).group(1)),
                                  os.path.basename(p)))
    names = [os.path.splitext(os.path.basename(p))[0] for p in files]
    if a.only != "all":
        names = [n for n in names if n.endswith("_" + a.only)]
    k = Kokoro(MODEL, VOICES)
    report = ["Shorts VO (Kokoro v1.0) — one clip per cue, fixed gap, real timings"]
    for name in names:
        path = os.path.join(a.cues_dir, name + ".json")
        cfg = json.load(open(path, encoding="utf-8"))
        if cfg["lang"].startswith("hi"):
            voice, speed = a.voice_hi, a.speed_hi
        else:
            voice, speed = a.voice_en, a.speed_en
        total, lines = build_one(k, cfg, a.outdir, voice, speed)
        report.extend(lines)
    with open(os.path.join(a.outdir, "report.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(report) + "\n")
    print("done")


if __name__ == "__main__":
    main()
