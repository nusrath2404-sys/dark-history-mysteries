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

## 2) FINAL voices (user decision, 30 Dec 2026) — "keep Liam and Omega"

| Track | Voice | Speed | Target length | Status |
|---|---|---|---|---|
| English main | **`am_liam`** (Liam) | 0.73 | 10:32 | ✅ done (631.6 s, peak 0.950) |
| Hindi / Hinglish | **`hm_omega`** (Omega, male) | 1.05 | 10:11 | ✅ done (611.3 s, peak 0.950) |

- Tested all 4 Hindi voices (`hf_alpha`, `hf_beta`, `hm_omega`, `hm_psi`) + `am_liam` / `bm_george` on the Beast hook → files in `/sdcard/Download/Antigem/projects/dhm-beast-voice-tests/voice-tests/`.
- `am_liam` @ 1.0 = ~217 wpm (4% faster than `am_onyx`); at 0.73 → ~10:20.
- `hm_omega` @ 1.0 = ~160 wpm; Hindi script is 1736 words → at 1.05 → ~10:20.
- Both VOs target the same ~10:21 length so the Hinglish audio fits the same 10:21 video (multi-language audio track) or a companion upload.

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

## 4) Status + next steps
- ✅ Final voices locked: EN `am_liam` @ 0.73 = **10:32** · HI/Hinglish `hm_omega` @ 1.05 = **10:11**
- ✅ Both SRTs re-timed to real VO section boundaries; chapters locked (EN 10 chapters, HI 10 chapters)
- ✅ Shorts 1 & 2 cuts locked to `am_liam` VO (0:00–0:26.9 and 5:38.0–6:06.2)
- ⚠️ EN vs HI length difference: 10:32 vs 10:11 (~21 s). Same video ke multi-language audio track ke liye exact match chahiye to `hm_omega` @ ~1.015 (→ ~10:32) ya `am_liam` @ ~0.754 (→ ~10:11) par ek rerun.
- ⏳ Visual render + schedule: Mon 12:00 PM ET long · Wed 11:00 AM ET Short 1 · Fri 11:00 AM ET Short 2.
