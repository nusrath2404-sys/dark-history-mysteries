#!/usr/bin/env python3
"""Generate v2 EN/HI Short 3 HTML from the v2 picture template + timings.json."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(HERE, "timings.json"), encoding="utf-8"))
TPL = open(os.path.join(HERE, "film-short3-v2.template.html"), encoding="utf-8").read()

for lang, folder in (("en", "film-short3-v2"), ("hi", "film-short3-hi-v2")):
    dur = "%.2f" % T["short3"][lang]["duration"]
    html = TPL.replace("__DUR__", dur).replace("__CUES_SRC__", "cues.js")
    out = os.path.join(HERE, folder, "index.html")
    open(out, "w", encoding="utf-8").write(html)
    print("wrote", out, "dur", dur)
