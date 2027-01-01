# Bloodmotion v2 Upgrade — Beast of Gévaudan

All v2 artefacts live in `/sdcard/Download/Antigem/projects/beast-gevaudan-bloodmotion/v2/`.
**No v1 final MP4 was overwritten or deleted. Nothing was published.**

## What changed (code, audio, captions and QA)

### A. Art direction / world
- `rubber.js` v2 primitives: `spring()`, `onTwos()`, `arcPoint()`, `camera()` (pan/zoom/roll/shake), `lightWash()`, `contactShadow()`, `grainOverlay()`, `dustPuff()`, `blink()`, `parallaxForest()` (3 depth planes + moon + stars + drifting mist), `imp()` (red devil reaction host), `finalGrade()` (grain + vignette + film borders).
- Character model sheet rendered to PNG: `v2/final/character-model-sheet.png` (6 characters + v2 gag primitives strip; `bloodmotion check` → `ok`, 0 errors, 0 warnings).
- `gags.js`: `gagPhase()`, `impactSquash()` (volume-preserving `sx*sy≈1`), `slamCard()`, `flipCard()`, `stampGag()`, `boingArc()`, `windupZip()`, `chaseRun()`, `impactStar()`, `powWord()`, `inkTear()`.
- All six character draw functions accept `{sx, sy}` for squash-and-stretch; tail/hood/follow-through via phase-delayed `wob(t - lag, ...)`.
- Transition vocabulary: ink tear (`inkTear`), beat wipe, dust/impact star; scripted lighting per scene (`lightWash`), contact shadows on every figure.
- Guardrail intact: no gags on death/illness/tragedy beats; `imp()` only on myth/legend/literature reaction beats; code-only deterministic (`Math.random`/`Date.now` never used); no AI images or stock assets.

### B. Captions / typography
- Word-level emphasis: `captionBarV2()` wraps highlighted words in `<em>` (gold glow) from `em` arrays auto-derived from the script keyword set; max 2 lines, dark high-contrast caption band.
- `bloodmotion check` warnings cut from 10 → 1 on both Shorts (`canvas_content_at_edge` only, caused by intentional full-bleed ink background); 0 errors. Long: 0 errors, 1 warning.
- Separate uploadable SRTs generated from the single timing source: `captions/long_en.srt` (167), `captions/short3_en_en.srt` (10), `captions/short3_hi_en.srt` (10, English text for the Hinglish-VO cut).
- Long-form captions verified 100% verbatim against `scripts/01-beast-gevaudan-en.md` (0 mismatches); Short 3 captions identical to the approved `short3_audio.json` cue texts.
- Numerals rule: no Bangers digits anywhere; used font families declared in `.t` and `#caption` CSS.

### C. Audio / sound design
- `mix_bloodmotion.py` v2 adds character leitmotifs (hunter low brass, beast sub-drone + minor second, imp pizzicato on non-tragedy beats) and a deterministic ambience bed (night wind swell + distant cricket chirps).
- Optional licensed real-SFX hook `--accents <manifest.json>` with `ACCENTS_USED.txt` log. No external WAVs were downloaded or used, keeping the build 100% code-only; drop licensed files + `SOURCES.md` into a folder and pass `--accents` to enable hero accents later.
- Mix contract unchanged: VO 100%, music 50%, SFX 75% of speech RMS, stems ducked −62% under voice, 4× oversampled lookahead limiter at 0.70 WAV peak; final MP4 loudness-normalised to −14.0 ± 0.5 LUFS, TP ≤ −1.0 dBFS, AAC-LC 192k 48 kHz stereo `-aac_coder fast`.

### D. Story / pacing / QA
- `timings.json` is now the single source of truth for picture beats, audio cues, caption timing and SRTs; `build_all.py` regenerates all of them, eliminating drift.
- Hook at 0:00, 30 fps Shorts with loop-end return to the silver bullet, 30–40 s target satisfied (34.13 s EN, 44.63 s HI with slower Hinglish VO).
- `qa_v2.py` statistical frame-change audit (4 fps luma diff, static-stretch scan, caption-band luma): v2 has higher motion than v1 with **0.00 s static stretch** on both Shorts.

### E. Engineering / quality pipeline
- Shorts: **30 fps + `portrait-1440p` supersample → Lanczos 1080×1920** single locked encode (`finalize_v2.sh`: H.264 High CRF 18 `veryfast` yuv420p `+faststart`, AAC-LC 192k `-aac_coder fast`, `ebur128=peak=true`, SHA256).
- Long: 1080p 24 fps (phone CPU budget) with v2 caption emphasis, atmosphere grain, leitmotifs and ambience; same locked encode. Final: 421.083 s, 46.54 MB, −14.2 LUFS, LRA 4.5 LU, TP −2.4 dBFS, 10106 frames in 950.7 s, SHA256 `b0745ea4279bc6a8af40b745d119396616fdc7ed7cdd8a65a70ca715b175e20f`. Scene choreography is deliberately unchanged (4 fps luma diff 49.88 v1 vs 49.88 v2); Short 3 is the v2 gag/rig test bed — selective long-form beat upgrades can follow after you review the contact sheets.
- `snapshot --review` contact sheets generated for every v2 film (`review-beats.jpg`, `review-phone.jpg`) for visual sign-off.

## A/B numbers (Short 3 EN)

| Metric | v1 | v2 |
|---|---|---|
| Resolution / fps | 1080×1920 / 24 | 1440p supersample → 1080×1920 / 30 |
| `bloodmotion check` warnings | 10 | 1 |
| Mean frame change (4 fps luma) | 49.04 | 52.62 |
| Static stretch max | 0.00 s | 0.00 s |
| Integrated loudness | −14.0 LUFS | −14.0 LUFS |
| True peak | −2.9 dBFS | −2.9 dBFS |
| Visual motion features | sine wob + ink wipe | anticipation, squash/stretch, smear, impact star, dust, parallax, camera, lighting, grain, word-emphasis captions, imp reaction |

## Files
- Sources (committed): `rubber.js`, `gags.js`, `timings.json`, `build_all.py`, `build_films_v2.py`, `film-short3-v2.template.html`, `film-short3-v2/`, `film-short3-hi-v2/`, `film-long-v2/`, `model-sheet/`, `mix_bloodmotion.py`, `finalize_v2.sh`, `qa_v2.py`, `captions/`, `audio/`, `V2_UPGRADE.md`.
- Deliverables (local only): `v2/final/beast-gevaudan-short3-silver-bullet-en-bloodmotion-v2.mp4`, `v2/final/beast-gevaudan-short3-silver-bullet-hi-bloodmotion-v2.mp4`, `v2/final/beast-gevaudan-long-en-bloodmotion-v2.mp4`, `v2/final/character-model-sheet.png`.

## Not changed (deliberate / needs your call)
- Thumbnail A/B, titles, upload cadence and any publishing: untouched; existing `thumb_A`/`thumb_B` still stand and nothing was uploaded.
- Real licensed SFX recordings: hook ready (`--accents`), no external files downloaded, since the channel's code-only rule forbids external assets unless you supply licensed WAVs.
- Old v1 final MP4s and deleted short folders: untouched / not restored.

Skill by @virexoai
