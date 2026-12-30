# Captions — The Beast Behind 100+ Attacks in France

| File | Language | Cues | Length | Notes |
|---|---|---|---|---|
| `beast-gevaudan-en.srt` | English | 186 | 0:00 → 11:40 | Primary captions (must be uploaded — not ASR) |
| `beast-gevaudan-hi.srt` | हिंदी (Devanagari) | 196 | 0:00 → 11:40 | For the separate Hindi audio version |

## Important — timings are a DRAFT
Ye SRTs **script + section timing map** se bane hain (section durations ke andar word-length ke hisaab se time divide kiya gaya hai). Asli VO record hone ke baad:
1. Har cue ka start/end VO se match karna hoga — YouTube Studio → Subtitles → English → **Sync** ya kisi forced-align tool se.
2. Ya VO ke saath `beast-gevaudan-en.srt` ko re-time karke final karein; cue text same rahega.
3. File format: UTF-8, `HH:MM:SS,mmm`, max 2 lines/cue, ≤42 chars/line (EN) / ≤38 (HI), min cue ~1.0 s, koi gap/overlap nahi.

## Rules followed
- Sentence-level cues (no mid-phrase breaks), commas/dashes par split jab sentence 2 lines se lamba ho.
- Numbers/names script ke hisaab se: `1764`, `Louis XV`, `Gévaudan`, `François Antoine`, `Jean Chastel`, `d'Enneval`.
- Em-dash (—) script ki tarah rakha gaya hai; agar upload mein makhraj chahiye toh `-` kar sakte hain.
- Rebuild script: section map + VO copy block se regenerate kiya gaya hai (script file badle toh dobara banao).

## Upload order (per video)
1. Long video (Mon 12:00 PM ET) → Subtitles → Upload file → **English** → `beast-gevaudan-en.srt` (NOT auto-generated).
2. Hindi audio version → Subtitles → Hindi → `beast-gevaudan-hi.srt`.
3. Shorts 1 & 2 → burned-in captions (ffmpeg `subtitles` filter, see `output/shorts/01-beast-gevaudan-shorts.md`).
