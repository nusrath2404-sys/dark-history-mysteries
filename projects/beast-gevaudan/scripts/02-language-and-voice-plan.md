# Language + Voice Plan — @dark-history-mysteries

**Date:** 30 Dec 2026 · **Repo:** https://github.com/aleenz1102/dark-history-mysteries (public)

## 1) Recommendation — English + Hinglish (not shudh Hindi)

| Track | Who it is for | What goes in it |
|---|---|---|
| **English (main upload)** | US / global + India English-first | English VO, English title/thumb/description, **English SRT** (manual, not ASR) |
| **Hinglish (2nd audio)** | Indian audience | Natural spoken Hindi with everyday English words (the existing HI script is already this flavour), Devanagari for TTS, Roman Hinglish for captions/metadata |

- Spoken Hindi and "Hinglish" are nearly the same audio — the difference is word choice (conversational, fewer shudh words, English nouns kept as-is) and caption script (Roman).
- Delivery: if YouTube Studio offers **multi-language audio tracks** on the channel, add Hinglish as an audio track on the same video (keeps all views on one video). If not, upload the Hinglish version as a companion video (Hinglish title + same thumbnail art, different text line) on a separate day.
- Do NOT make a third full audio (pure shudh Hindi) — 2 languages is enough for a 1-sub channel; extra versions split effort with no proven demand.

## 2) Hindi voice tests — 3/4 test → final 2 voices

Kokoro v1.0 has exactly 4 Hindi voices: `hf_alpha`, `hf_beta` (female), `hm_omega`, `hm_psi` (male).
We test all 4 on the same ~25 s hook (hi + hinglish) via GitHub Actions, then keep **2 final**:

- **Voice 1 — main long-form narrator** (male, deeper: `hm_omega` / `hm_psi` candidates)
- **Voice 2 — Shorts / hook / second voice** (female `hf_alpha` / `hf_beta` or the other male, whichever pairs better)

Pick after listening: pronunciation of "जेवोदाँ / फ्रांस्वा आंत्वान", even pacing, no robotic breaks.
Test files land in `/sdcard/Download/Antigem/projects/dhm-beast-voice-tests/voice-tests/` (from Actions artifact `voice-tests`).

## 3) Engine — what makes the DHM videos

| Stage | Engine |
|---|---|
| Animation | Custom Python + **Skia** (`skia-python`), 1920×1080 @ 24 fps, code-drawn collage + line-art toon rig (same as Devil's Bible / Malskat fresco) |
| Voice | **Kokoro v1.0 ONNX** (`kokoro-onnx`) — EN narrator `am_liam`, alt `am_puck`; Hindi `hf_*`/`hm_*` |
| Music/SFX | Synthesised + mixed in Python |
| Master | **ffmpeg** H.264 High CRF 18 / AAC 192k, −14 LUFS, TP ≤ −1 dBTP |
| Thumbnails | ffmpeg (drawtext + overlay) on public-domain Wikimedia Commons engravings |
| CI | **GitHub Actions** on the public repo (free unmetered standard runners) |

Local Antigem runtime (`~/.antigem-runtime/ubuntu`, Skia + Kokoro deps) is still missing on this phone — Actions is the workaround for voice tests; the final video render will need the runtime restored (or port the renderer to Actions).

## 4) Next steps
1. Listen to the voice tests → pick 2 final Hindi voices.
2. Lock Hinglish script wording (existing HI script as base) + Roman Hinglish captions if separate upload.
3. Generate English VO (`am_liam` or `bm_george`) + Hinglish VO with the chosen voice, re-time SRTs, lock chapters.
4. Schedule: Mon 12:00 PM ET long · Wed 11:00 AM ET Short 1 · Fri 11:00 AM ET Short 2.
