# Dark History Mysteries — production repo

Public workspace for **@dark-history-mysteries** (history / unsolved mysteries / horror).
English-first packaging, English captions on every video, separate Hindi/Hinglish audio.
Upload rhythm: **Mon · Wed · Fri** (US timing).

> Public repo on purpose: GitHub-hosted standard runners are **free and unmetered** here,
> so voice tests and future renders run in GitHub Actions instead of the phone.

## What is in here

```
.github/workflows/voice-tests.yml   Actions job: Kokoro v1.0 voice tests (hi / hinglish / en)
voice/voice_test.py                 test script (4 Hindi voices × hi + hinglish, 2 English refs)
voice/texts/                        same hook text in hi, hinglish and en
projects/beast-gevaudan/            Ep. topic #3 — The Beast Behind 100+ Attacks in France
  scripts/                          approved EN + HI (Hinglish) scripts, VO copy, fact-check
  captions/                         hand-built SRT drafts (EN 186 cues, HI 196 cues)
  seo/                              description, chapters, tags, hashtags, pinned comment
  titles/                           chosen title + title options
  shorts/                           5 Shorts plan (first 2 are the launch Shorts)
  thumbnails/                       A/B thumbnails 1280×720 + concept doc
  doctor/                           Video Doctor diagnosis from first-5-day Studio data
  ideas/                            trend slate (Studio top searches) + US upload plan
```

## Engine — how the DHM videos are made

| Stage | Engine |
|---|---|
| Animation | Custom Python + **Skia** (`skia-python`) frame renderer — 1920×1080 @ 24 fps, code-drawn "collage + line art" toon rig (same engine as the Devil's Bible and Malskat fresco videos) |
| Voice | **Kokoro v1.0 ONNX** (`kokoro-onnx`) — narrator `am_liam`, alt `am_puck`; exp. narration via `expressive_narration.py` |
| Music / SFX | Synthesised in Python (`music.py` / `score.py`), mixed in Python (voice + ducked bed + SFX) |
| Master | **ffmpeg** — H.264 High / CRF 18 / yuv420p / AAC 192k, loudness −14 LUFS, TP ≤ −1 dBTP |
| Thumbnails | ffmpeg (drawtext + overlay) over public-domain Wikimedia Commons engravings |
| CI | GitHub Actions (this repo) — free standard runners on public repos |

The old In This Town pipeline (three.js + headless Chrome WebGL, rendered on Actions) is a
different project and lives in its own repo.

## Voice tests

`voice-tests.yml` runs on every push that touches `voice/` (or manually via **Actions → Run workflow**).

```bash
gh workflow run voice-tests.yml -R nusrath2404-sys/dark-history-mysteries
gh run list -R nusrath2404-sys/dark-history-mysteries -L 3
gh run download <run-id> -R nusrath2404-sys/dark-history-mysteries -D /sdcard/Download/Antigem/projects/dhm-beast-voice-tests
```

Artifacts: `voice-tests` → `hi_<voice>.wav`, `hinglish_<voice>.wav`, `en_<voice>.wav`, `report.txt`.

Hindi voices in Kokoro v1.0: `hf_alpha`, `hf_beta` (female) · `hm_omega`, `hm_psi` (male).

## Shorts VO (fast cuts, EN + Hinglish)

`beast-shorts-vo.yml` synthesises the Shorts narration one cue at a time with Kokoro v1.0
(`voice/short_vo.py`), trims silence, joins with fixed gaps and writes real per-cue timings.

```bash
gh workflow run beast-shorts-vo.yml -R nusrath2404-sys/dark-history-mysteries \
  -f voice_en=am_onyx -f speed_en=1.2 -f voice_hi=hm_omega -f speed_hi=1.2 -f only=all
```

Artifact `beast-shorts-vo`: `short1_en.wav`, `short2_en.wav`, `short1_hi.wav`, `short2_hi.wav`,
each with `_cues.json`, plus `report.txt`. Files land in `projects/beast-gevaudan/shorts-vo/`;
the English pair is copied to `toon-shorts/s1|s2/vo/` as `short1_vo.wav` / `short2_vo.wav`.
The toon Shorts workflows then re-time and render to the fast cut (`beast-shorts-toon-short1.yml`,
`beast-shorts-toon-short2.yml`).

## Launch schedule — Beast of Gévaudan

| Slot | US time | IST | Item |
|---|---|---|---|
| Mon | 12:00 PM ET | 10:30 PM | Long video — "The Beast Behind 100+ Attacks in France" (thumb A vs B A/B) |
| Wed | 11:00 AM ET | 9:30 PM | Short 1 — "Beast of Gévaudan: Not a Wolf" |
| Fri | 11:00 AM ET | 9:30 PM | Short 2 — "The Beast of Gévaudan Fooled the King's Hunter" |

**Status (30 Dec 2026):**
- ✅ **FINAL voices (user picked): English = `am_liam` (Liam) · Hindi/Hinglish = `hm_omega` (Omega)**
- ✅ EN VO — `am_liam`, speed 0.73, **10:32** (631.6 s), peak 0.950. `vo/en_am_liam/` (report + chapters).
  WAV: `/sdcard/Download/Antigem/projects/beast-gevaudan-vo/am_liam_speed073/beast-vo-am_liam/`
- ✅ HI/Hinglish VO — `hm_omega`, speed 1.05, **10:11** (611.3 s), peak 0.950. `vo/hi_hm_omega/`.
  WAV: `/sdcard/Download/Antigem/projects/beast-gevaudan-vo/hm_omega_speed105/beast-vo-hm_omega/`
- ✅ EN SRT locked to am_liam (186 cues, 0:00→10:31) · HI SRT locked to hm_omega (196 cues, 0:00→10:11)
- ✅ EN chapters locked (0:00 · 0:27 · 0:51 · 2:07 · 3:22 · 4:38 · 6:02 · 7:29 · 9:13 · 10:13)
  · HI chapters locked (0:00 · 0:31 · 0:52 · 2:05 · 3:08 · 4:19 · 5:40 · 7:06 · 8:45 · 9:51)
- ✅ Shorts 1 & 2 cuts locked to am_liam VO: 0:00–0:26.9 (26.9 s) and 5:38.0–6:06.2 (~28.2 s)
- ℹ️ Earlier alternate kept: `am_onyx` speed 0.78 → 10:21 (`vo/en_am_onyx/`)
- ⏳ Final visual render (needs Skia runtime restored or port renderer to Actions) + schedule in Studio
