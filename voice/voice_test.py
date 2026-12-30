#!/usr/bin/env python3
"""Kokoro v1.0 voice tests for @dark-history-mysteries (GitHub Actions runner).

Generates, for the same Beast of Gévaudan hook text:
  - Hindi:    4 Kokoro v1.0 Hindi voices on hi_voice_test.txt
              hf_alpha, hf_beta (female) · hm_omega, hm_psi (male)
  - Hinglish: the same 4 voices on hinglish_voice_test.txt
  - English:  2 reference voices (am_liam = current channel narrator, bm_george)
Writes 16-bit mono WAVs + report.txt into out/.
"""
import os
import time
import wave

import numpy as np
from kokoro_onnx import Kokoro

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.getcwd(), "out")
MODEL = os.environ.get("KOKORO_MODEL", os.path.join(os.getcwd(), "kokoro-v1.0.onnx"))
VOICES = os.environ.get("KOKORO_VOICES", os.path.join(os.getcwd(), "voices-v1.0.bin"))
SR = 24000

HINDI_VOICES = ["hf_alpha", "hf_beta", "hm_omega", "hm_psi"]
ENGLISH_VOICES = ["am_liam", "bm_george"]

JOBS = []
for v in HINDI_VOICES:
    JOBS.append(("hi", "hi_voice_test.txt", v, "hi"))
for v in HINDI_VOICES:
    JOBS.append(("hinglish", "hinglish_voice_test.txt", v, "hi"))
for v in ENGLISH_VOICES:
    JOBS.append(("en", "en_voice_test.txt", v, "en-us"))


def write_wav(path, samples, sr):
    pcm = np.clip(np.asarray(samples, dtype=np.float32), -1.0, 1.0)
    data = (pcm * 32767.0).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(data.tobytes())


def main():
    os.makedirs(OUT, exist_ok=True)
    k = Kokoro(MODEL, VOICES)
    lines = []
    for tag, textfile, voice, lang in JOBS:
        text = open(os.path.join(HERE, "texts", textfile), encoding="utf-8").read().strip()
        t0 = time.time()
        samples, sr = k.create(text, voice=voice, speed=1.0, lang=lang)
        dur = len(samples) / sr
        name = f"{tag}_{voice}.wav"
        write_wav(os.path.join(OUT, name), samples, sr)
        peak = float(np.max(np.abs(samples))) if len(samples) else 0.0
        rms = float(np.sqrt(np.mean(np.square(samples)))) if len(samples) else 0.0
        line = f"{name:28s} lang={lang:5s} dur={dur:6.2f}s peak={peak:.3f} rms={rms:.4f} gen={time.time()-t0:5.1f}s"
        print(line, flush=True)
        lines.append(line)
    with open(os.path.join(OUT, "report.txt"), "w", encoding="utf-8") as f:
        f.write("Kokoro v1.0 voice tests — @dark-history-mysteries\n")
        f.write("model: kokoro-v1.0.onnx (v1.0) · sr=24000 · speed=1.0\n\n")
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
