#!/usr/bin/env python3
"""Word-synced karaoke caption cards for a VO-led toon.

Reads word timings produced by align_words.py (word_timings.json: words with
w / t0 / t1 / line) and draws the cream torn-paper caption card with the active
word popping in RUST + underline, spoken words in INKC and upcoming words muted.
The caption card window auto-syncs to each word group's first/last timestamp.

promo_timings.CAPTIONS entry fields (all existing fields still honored):
  line    VO line id (defaults to caption index)
  until   split point — keep words before the first occurrence of this word
  from_   split point — start at the first occurrence of this word
"""
import math
import os
from promo_lib import (W, H, clamp01, eob, eio, font, P_fill, stroke,
                       draw_torn_panel, draw_tape, PLAY_B, PLAY_XB, INKC, RUST)

SIZE = 48.0
MAXW = 900.0
ROW_H = 56.0
EMPH = {"1518", "death", "bled", "troffea", "july", "fourteenth", "music", "thirty",
        "hundred", "doctors", "blood", "council", "stages", "musicians", "drums",
        "fiddles", "pipes", "horns", "fifteen", "deaths", "recorded", "worse"}


def _clean(w):
    return w.lower().strip(".,?!:;'\"")


def caption_groups(caps, words):
    """Group aligned words per caption entry and compute auto-synced card windows."""
    out = []
    for i, cap in enumerate(caps):
        lid = cap.get("line", i)
        ws = [w for w in words if w.get("line", i) == lid]
        if "until" in cap:
            k = next((j for j, w in enumerate(ws) if _clean(w["w"]) == _clean(cap["until"])), len(ws))
            ws = ws[:k]
        if "from_" in cap:
            k = next((j for j, w in enumerate(ws) if _clean(w["w"]) == _clean(cap["from_"])), 0)
            ws = ws[k:]
        if not ws:
            continue
        out.append(dict(cap=cap, words=ws,
                        t0=max(0.0, ws[0]["t0"] - 0.10), t1=ws[-1]["t1"] + 0.20))
    for i in range(len(out) - 1):
        out[i]["t1"] = min(out[i]["t1"], max(out[i]["t0"] + 0.4, out[i + 1]["t0"] - 0.04))
    return out


def word_rows(words, size=SIZE, maxw=MAXW):
    # A word is drawn in PLAY_B (upcoming), PLAY_XB (spoken/active) or bold RUST
    # (emphasized), so reserve the widest of the two weights plus a little air.
    fb = font(PLAY_B, size)
    fx = font(PLAY_XB, size)
    # Playfair Display's space glyph is ~0.23 em; give it a comfortable word gap.
    sp = max(fb.measureText(" "), fx.measureText(" "), size * 0.36)
    rows, row, ww = [], [], 0.0
    for w in words:
        tw = max(fb.measureText(w["w"]), fx.measureText(w["w"])) + 2.0
        extra = sp if row else 0.0
        if row and ww + extra + tw > maxw:
            rows.append((row, ww))
            row, ww = [], 0.0
            extra = 0.0
        row.append((w, tw, ww + extra))
        ww += extra + tw
    if row:
        rows.append((row, ww))
    return rows


def draw_captions(cv, t, caps, words, dur=None, groups=None):
    """Karaoke caption card: exact spoken words, highlighted on real VO timestamps."""
    groups = groups if groups is not None else caption_groups(caps, words)
    active = None
    for g in groups:
        if g["t0"] <= t < g["t1"]:
            active = g
            break
    if active is None:
        return
    ws = active["words"]
    rows = word_rows(ws)
    maxw = max(rw for _, rw in rows)
    p = clamp01((t - active["t0"]) / 0.14)
    q = clamp01((active["t1"] - t) / 0.10)
    s = (0.84 + 0.16 * eob(p, 1.9)) * (0.94 + 0.06 * eio(q))
    al = int(255 * min(1.0, q * 3.0))
    n = len(rows)
    pad_x, pad_y = 46, 22
    w = min(1000.0, maxw + 2 * pad_x)
    h = ROW_H * n + 2 * pad_y
    cx, cy = 540.0, 1628.0 + (1 - eio(p)) * 14
    age = t - active["t0"]
    rot = -1.0 + math.sin(age * 16) * 1.3 * math.exp(-age * 9) if p >= 1 else -1.0
    seed = 31 + (int(active["t0"] * 7) % 5)
    draw_torn_panel(cv, cx + 8, cy + 12, w, h, rot, seed=seed, scale=s, fill=(244, 234, 208),
                    fill2=(222, 206, 170), alpha=al, shadow=False, amp=5.0, outline=INKC, ow=5.0)
    draw_torn_panel(cv, cx, cy, w, h, rot, seed=seed, scale=s, fill=(244, 234, 208),
                    fill2=(222, 206, 170), alpha=al, shadow=False, amp=5.0, outline=INKC, ow=5.5)
    if al > 200:
        draw_tape(cv, cx - w * .40 * s, cy - h * .46 * s, -17, 108 * s, 28 * s, 160)
    cv.save(); cv.translate(cx, cy); cv.rotate(rot); cv.scale(s, s)
    y0 = -(n - 1) * ROW_H / 2 + SIZE * 0.34
    fb = font(PLAY_B, SIZE)
    fx = font(PLAY_XB, SIZE)
    for ri, (row, rw) in enumerate(rows):
        x0 = -rw / 2.0
        y = y0 + ri * ROW_H
        for wd, tw, wx in row:
            x = x0 + wx
            txt = wd["w"]
            if wd["t0"] <= t < wd["t1"]:
                u = clamp01((t - wd["t0"]) / max(0.08, wd["t1"] - wd["t0"]))
                bump = 1.0 + 0.09 * math.sin(u * math.pi)
                cv.save(); cv.translate(x + tw / 2, y - 3 * math.sin(u * math.pi))
                cv.scale(bump, bump)
                cv.drawString(txt, -tw / 2, 0, fx, P_fill(RUST, al))
                cv.restore()
                stroke(cv, [(x, y + 11), (x + tw, y + 11)], RUST, 4, int(180 * al / 255))
            elif wd["t1"] <= t:
                col = RUST if _clean(txt) in EMPH else INKC
                cv.drawString(txt, x, y, fx if col == RUST else fb, P_fill(col, al))
            else:
                cv.drawString(txt, x, y, fb, P_fill((126, 112, 94), al))
    cv.restore()


# ---------------------------------------------------------------- project hook
_WORD_CACHE = {}


def available(word_file=None, toon_dir=None):
    """True when a word_timings.json exists for this project."""
    return os.path.exists(word_path(word_file, toon_dir))


def word_path(word_file=None, toon_dir=None):
    if word_file:
        return word_file
    base = toon_dir or os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, "word_timings.json")


def load_words(word_file=None, toon_dir=None):
    p = word_path(word_file, toon_dir)
    if p not in _WORD_CACHE:
        import json
        with open(p, encoding="utf-8") as f:
            _WORD_CACHE[p] = json.load(f)["words"]
    return _WORD_CACHE[p]


def draw_auto(cv, t, caps, word_file=None, toon_dir=None):
    """Draw karaoke captions from word_timings.json + caps (returns False if unavailable)."""
    try:
        words = load_words(word_file, toon_dir)
    except (OSError, KeyError, ValueError):
        return False
    groups = caption_groups(caps, words)
    draw_captions(cv, t, caps, words, groups=groups)
    return True
