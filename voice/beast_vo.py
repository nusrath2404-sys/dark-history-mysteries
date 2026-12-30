#!/usr/bin/env python3
"""Full narration VO for @dark-history-mysteries on a GitHub Actions runner.

Reads a VO text file (one paragraph per section, blank line separated; leading
emotion tags like [serious] are ignored by TTS), synthesises each section with
Kokoro v1.0, writes per-section WAVs + one continuous full VO WAV, and a
report.txt / chapters.json with REAL section durations and timestamps.

Example:
  python voice/beast_vo.py --voice am_onyx --lang en-us \
      --in projects/beast-gevaudan/vo/beast-gevaudan-en.vo.txt \
      --outdir out --slug beast-gevaudan-en
"""
import argparse
import json
import os
import re
import time
import wave

import numpy as np
from kokoro_onnx import Kokoro

MODEL = os.environ.get("KOKORO_MODEL", os.path.join(os.getcwd(), "kokoro-v1.0.onnx"))
VOICES = os.environ.get("KOKORO_VOICES", os.path.join(os.getcwd(), "voices-v1.0.bin"))
SR = 24000

SECTION_NAMES = [
    "Hook",
    "Promise",
    "The Land of Wolves",
    "What Witnesses Saw",
    "The Panic",
    "The King's Hunter",
    "The Last Shot",
    "The Theories",
    "Payoff",
    "CTA + next-video tease",
]


def write_wav(path, samples, sr=SR):
    pcm = np.clip(np.asarray(samples, dtype=np.float32), -1.0, 1.0)
    data = (pcm * 32767.0).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(data.tobytes())


def parse_sections(path):
    raw = open(path, encoding="utf-8").read().replace("\r\n", "\n")
    paras = [p.strip() for p in re.split(r"\n\s*\n", raw) if p.strip()]
    out = []
    for p in paras:
        text = re.sub(r"^\[[a-zA-Z ,]+\]\s*", "", p.replace("\n", " "))
        text = re.sub(r"\s+", " ", text).strip()
        if text:
            out.append(text)
    return out


def ts(seconds):
    s = int(round(seconds))
    return f"{s // 60}:{s % 60:02d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice", default="am_onyx")
    ap.add_argument("--lang", default="en-us")
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--outdir", default="out")
    ap.add_argument("--slug", default="beast-gevaudan-en")
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--gap", type=float, default=0.55, help="silence between sections (s)")
    ap.add_argument("--lead", type=float, default=0.25)
    ap.add_argument("--tail", type=float, default=0.75)
    ap.add_argument("--enhance", action="store_true", help="apply expressive_narration.enhance (disabled by default on CI)")
    a = ap.parse_args()

    os.makedirs(a.outdir, exist_ok=True)
    sec_dir = os.path.join(a.outdir, "sections")
    os.makedirs(sec_dir, exist_ok=True)

    sections = parse_sections(a.inp)
    k = Kokoro(MODEL, VOICES)
    lead = np.zeros(int(a.lead * SR), dtype=np.float32)
    gap = np.zeros(int(a.gap * SR), dtype=np.float32)
    tail = np.zeros(int(a.tail * SR), dtype=np.float32)

    parts = [lead]
    cur = a.lead
    rows = []
    clips = []
    for i, text in enumerate(sections, 1):
        t0 = time.time()
        samples, sr = k.create(text, voice=a.voice, speed=a.speed, lang=a.lang)
        samples = np.asarray(samples, dtype=np.float32)
        clips.append(samples)
        dur = len(samples) / sr
        name = SECTION_NAMES[i - 1] if i - 1 < len(SECTION_NAMES) else f"Section {i}"
        rows.append({
            "n": i,
            "name": name,
            "file": f"sections/s{i:02d}.wav",
            "words": len(text.split()),
            "start": round(cur, 2),
            "end": round(cur + dur, 2),
            "duration": round(dur, 2),
        })
        print(f"s{i:02d} {dur:6.2f}s  start {ts(cur):>6s}  words={len(text.split()):3d}  gen={time.time()-t0:.1f}s  {name}", flush=True)
        parts.append(samples)
        cur += dur
        if i != len(sections):
            parts.append(gap)
            cur += a.gap
        else:
            parts.append(tail)
            cur += a.tail

    full = np.concatenate(parts)
    raw_peak = float(np.max(np.abs(full))) if len(full) else 0.0
    gain = 1.0
    if raw_peak > 0.95:  # Kokoro voices like am_onyx can exceed 0 dBFS -> scale whole VO
        gain = 0.95 / raw_peak
    full = full * gain
    for i, samples in enumerate(clips, 1):
        write_wav(os.path.join(sec_dir, f"s{i:02d}.wav"), samples * gain)
    full_path = os.path.join(a.outdir, f"{a.slug}_{a.voice}.wav")
    write_wav(full_path, full)
    total = len(full) / SR
    speech = sum(r["duration"] for r in rows)
    peak = float(np.max(np.abs(full))) if len(full) else 0.0
    rms = float(np.sqrt(np.mean(np.square(full)))) if len(full) else 0.0
    print(f"raw_peak={raw_peak:.3f} gain={gain:.3f} -> peak={peak:.3f}", flush=True)

    report = []
    report.append(f"Beast VO — voice={a.voice} lang={a.lang} speed={a.speed}")
    report.append(f"sections={len(sections)} words={sum(r['words'] for r in rows)} speech={speech:.2f}s total={total:.2f}s ({ts(total)}) peak={peak:.3f} rms={rms:.4f} raw_peak={raw_peak:.3f} gain={gain:.3f}")
    report.append("")
    report.append("n   start    end      dur     words  section")
    for r in rows:
        report.append(f"{r['n']:02d}  {ts(r['start']):>6s}  {ts(r['end']):>6s}  {r['duration']:6.2f}s  {r['words']:4d}  {r['name']}")
    txt = "\n".join(report) + "\n"
    open(os.path.join(a.outdir, "report.txt"), "w", encoding="utf-8").write(txt)
    json.dump({
        "voice": a.voice, "lang": a.lang, "speed": a.speed,
        "words": sum(r["words"] for r in rows),
        "speech_seconds": round(speech, 2), "total_seconds": round(total, 2),
        "file": os.path.basename(full_path), "sections": rows,
    }, open(os.path.join(a.outdir, "chapters.json"), "w", encoding="utf-8"), indent=2)
    print(txt)


if __name__ == "__main__":
    main()
