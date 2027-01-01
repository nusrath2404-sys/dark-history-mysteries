#!/usr/bin/env python3
"""Single source of truth -> all v2 picture, audio and caption artefacts.

Reads timings.json and writes:
  film-short3-v2/cues.js, film-short3-hi-v2/cues.js, film-long-v2/data.js
  audio/short3_en.json, audio/short3_hi.json, audio/long.json
  captions/short3_en.srt, captions/short3_hi_en.srt, captions/long_en.srt
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(HERE, "timings.json"), encoding="utf-8"))
KEYS = set("""silver bullet legend beast evidence wolf wolves medals holy prayer priest abbot
surgeon boulanger report literature chastel hunter king france gevaudan 1764 1765 1766 1767
attacks victims panic murder myth real false centuries written later wolfdog incomplete
remains shot fired century twentieth eighteenth""".split())


def emphasis(text):
    words = re.findall(r"[A-Za-z0-9'-]+", text.lower())
    hits = []
    for w in words:
        if w in KEYS and w not in hits:
            hits.append(w)
        if len(hits) >= 2:
            break
    return hits


def srt_time(s):
    h = int(s // 3600)
    m = int((s % 3600) // 60)
    sec = s % 60
    return "%02d:%02d:%06.3f" % (h, m, sec)


def write_srt(path, cues):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for i, c in enumerate(cues, 1):
            f.write("%d\n%s --> %s\n%s\n\n" % (i, srt_time(c["a"]), srt_time(c["b"]), c["t"]))


def short_cues(lang):
    cfg = T["short3"][lang]
    cuts = cfg["cuts"]
    out = []
    for i, cut in enumerate(cuts):
        b = cuts[i + 1] if i + 1 < len(cuts) else cfg["duration"]
        # English caption text carried from EN cue list (English captions on every video)
        txt = T["short3"]["en"]["cues"][i]["text"]
        out.append({"a": round(float(cut), 3), "b": round(float(b), 3), "t": txt,
                    "em": emphasis(txt)})
    return out


def main():
    for d in ("film-short3-v2", "film-short3-hi-v2", "film-long-v2", "audio", "captions"):
        os.makedirs(os.path.join(HERE, d), exist_ok=True)

    for lang, folder in (("en", "film-short3-v2"), ("hi", "film-short3-hi-v2")):
        cues = short_cues(lang)
        js = "var CUES = [\n" + ",\n".join(
            "  {a:%.3f, b:%.3f, t:%s, em:%s}" %
            (c["a"], c["b"], json.dumps(c["t"], ensure_ascii=False), json.dumps(c["em"]))
            for c in cues) + "\n];\n"
        open(os.path.join(HERE, folder, "cues.js"), "w", encoding="utf-8").write(js)
        cfg = T["short3"][lang]
        acfg = {"duration": cfg["duration"], "cuts": cfg["cuts"],
                "cues": [{"start": c["start"], "end": c["end"],
                          "text": T["short3"]["en"]["cues"][i]["text"], "n": i + 1}
                         for i, c in enumerate(cfg["cues"])]}
        json.dump(acfg, open(os.path.join(HERE, "audio", "short3_%s.json" % lang), "w"), indent=1)
        write_srt(os.path.join(HERE, "captions", "short3_%s_en.srt" % lang), cues)

    longd = T["long"]
    caps = [dict(c, em=emphasis(c["t"])) for c in longd["caps"]]
    data = {"duration": longd["duration"], "voice": "am_onyx",
            "speed": 1.2, "words": 1563,
            "chapters": longd["chapters"], "caps": caps}
    open(os.path.join(HERE, "film-long-v2", "data.js"), "w", encoding="utf-8").write(
        "var FILM = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n")
    json.dump({"duration": longd["duration"], "cuts": longd["cuts"]},
              open(os.path.join(HERE, "audio", "long.json"), "w"), indent=1)
    write_srt(os.path.join(HERE, "captions", "long_en.srt"), caps)
    print("built v2 cues/data/audio/SRT from timings.json: short3=%d, hi=%d, long=%d caps" %
          (len(short_cues("en")), len(short_cues("hi")), len(caps)))


if __name__ == "__main__":
    main()
