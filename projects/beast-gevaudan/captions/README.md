# Captions — The Beast Behind 100+ Attacks in France

| File | Language | Cues | Length | Timing status |
|---|---|---|---|---|
| `beast-gevaudan-en.srt` | English | 186 | 0:00 → 10:20 | **Section-locked to real `am_onyx` VO** (speed 0.78, total 10:21) |
| `beast-gevaudan-hi.srt` | हिंदी (Devanagari) | 196 | 0:00 → 11:40 | DRAFT — will be re-timed when Hindi VO is generated |

## English SRT — what was done
- Cue text = approved EN script VO copy (verbatim, sentence-level cues, max 2 lines/cue, ≤42 chars/line).
- Timestamps = generated from `chapters.json` of the real VO (`am_onyx`, speed 0.78): each of the 10 sections uses its **actual speech start/end** from the WAV; within a section, cue time is proportional to cue character length (+10 weight).
- Min cue 1.09 s · max cue 5.56 s · no gaps/overlaps inside a section · 0 bad blocks.
- 0.25 s lead-in and 0.55 s gaps between sections have no cues (silence in VO).
- Sentence-level accuracy is within ~±1–2 s of the spoken word inside long sections; if you want frame-exact captions, run YouTube Studio → Subtitles → English → **Sync** once with the final video. Text stays the same.

Suggested SRT upload: YouTube Studio → Subtitles → English → **Upload file** → `beast-gevaudan-en.srt` (**not** auto-generated ASR).

## Hindi SRT (draft)
- Built from the HI VO copy + the earlier section timing map (11:40 total). Will be regenerated with the same `chapters.json` method once the Hindi/Hinglish VO (final 2 voices) is generated.

## Related files
- VO folder on phone: `/sdcard/Download/Antigem/projects/beast-gevaudan-vo/am_onyx_speed078/beast-vo-am_onyx/` (`beast-gevaudan-en_am_onyx.wav`, `sections/s01..s10.wav`, `chapters.json`, `report.txt`)
- MP3 preview: `/sdcard/Download/Antigem/projects/beast-gevaudan-vo/beast-gevaudan-en_am_onyx_speed078.mp3`
- Real chapters (locked): 0:00 · 0:27 · 0:50 · 2:04 · 3:18 · 4:32 · 5:54 · 7:21 · 9:03 · 10:03
