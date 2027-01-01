# Optional licensed real-SFX accents (v2 hook)

The v2 mixer supports hero real recordings without changing the code-only default build:

```
python3 mix_bloodmotion.py --voice VO.wav --out out/ --cues audio/short3_en.json \
  --mode short --accents accents/manifest.json
```

- `manifest.json` is a list of `{"time": seconds, "file": "name.wav", "gain": 0.0-1.0}` relative to this folder.
- Every WAV must be licensed (e.g. Mixkit Free License / Wikimedia Commons CC0-CC-BY), and its source, author, licence and URL must be logged here in `SOURCES.md` before use.
- The mixer writes `ACCENTS_USED.txt` listing every file, timestamp and gain actually mixed.
- Default builds pass no `--accents`, so the soundtrack remains 100% deterministic code synthesis with no external assets.
