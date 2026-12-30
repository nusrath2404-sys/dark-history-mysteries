# Captions — The Beast Behind 100+ Attacks in France

| File | Language | Cues | Length | Locked to |
|---|---|---|---|---|
| `beast-gevaudan-en.srt` | English | 186 | ends 10:30.9 | **`am_liam` VO**, speed 0.73, total 10:31.6 |
| `beast-gevaudan-hi.srt` | हिंदी (Devanagari) | 196 | ends 10:10.6 | **`hm_omega` VO**, speed 1.05, total 10:11.3 |

## How they were timed
- Cue text = approved EN / HI script VO copy (verbatim; sentence-level cues, max 2 lines/cue, ≤42 chars/line EN · ≤38 HI).
- Timestamps come from the real VO `chapters.json` (`am_liam_speed073` / `hm_omega_speed105`): each of the 10 sections uses its **actual speech start/end** from the WAV; inside a section, cue time is proportional to cue length (+10 weight).
- EN: min/max cue 1.11 / 5.65 s · HI: 1.23 / 5.57 s · koi gap/overlap nahi · 0 bad blocks.
- Lead-in (0.25 s) and 0.55 s gaps between sections have no cues (VO silence).
- Sentence-level accuracy ~±1–2 s inside long sections. For frame-exact captions: YouTube Studio → Subtitles → **Sync** once with the final video (text same rehta hai).

Upload: YouTube Studio → Subtitles → language choose karke **Upload file** → ye SRT (**not** auto-generated ASR).

## Chapters (locked)
- **EN (`am_liam`, 10:32):** 0:00 · 0:27 · 0:51 · 2:07 · 3:22 · 4:38 · 6:02 · 7:29 · 9:13 · 10:13
- **HI (`hm_omega`, 10:11):** 0:00 · 0:31 · 0:52 · 2:05 · 3:08 · 4:19 · 5:40 · 7:06 · 8:45 · 9:51

## VO folders on phone
- EN: `/sdcard/Download/Antigem/projects/beast-gevaudan-vo/am_liam_speed073/beast-vo-am_liam/` → `beast-gevaudan-en_am_liam.wav`, `sections/s01..s10.wav`, `chapters.json`, `report.txt`
- HI: `/sdcard/Download/Antigem/projects/beast-gevaudan-vo/hm_omega_speed105/beast-vo-hm_omega/` → `beast-gevaudan-hi_hm_omega.wav`, `sections/`, `chapters.json`, `report.txt`
- MP3s (sunne ke liye): `/sdcard/Download/Antigem/projects/beast-gevaudan-vo/beast-gevaudan-en_am_liam.mp3` · `/sdcard/Download/Antigem/projects/beast-gevaudan-vo/beast-gevaudan-hi_hm_omega.mp3`
- Earlier alternates: `am_onyx_speed078/` (Onyx, 10:21) · `am_onyx/` (Onyx speed 1.0, 7:53 preview)
