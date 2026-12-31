#!/usr/bin/env python3
"""Camera move track, rubber-hose physics, depth foreground and story-payoff overlays.

Project-driven and fully optional — a project opts in by defining in promo_timings.py:
  CAM    = [(t0, t1, kind, params), ...]   kind in push/pull/pan/dolly/dutch/whip
  METER  = dict(show, hide, x, y, w, h, label, red_label, redline, levels=[(t, value), ...])
  SPLIT  = dict(show, hide, left_label, left_val, right_label, right_val, right_q)
  TEASE  = dict(text1, text2)              optional end-card debate prompt
  EC["tease"] = seconds                    when the tease pops in
  SOBER  = [(t0, t1), ...]                 intervals that suppress festive bunting
  FOREGROUND = True                        draw the parallax foreground layer
If CAM is absent/empty the camera is a pure no-op (V1-style projects keep working).

render_promo.py wraps the scene with camera_apply()/camera_end(), draws the
parallax foreground_layer(), the screen-locked HUD overlays and the torn-paper
page_wipe() on scene cuts, so captions/bug stay inside Shorts safe zones.

Every transform is auto-overscanned by cover_scale() so rotation/shake/pan can
never expose a world edge; `python camera_rig.py --audit` checks every frame.
"""
import argparse
import math
import random
import skia
from promo_lib import *          # W, H, INKC, GOLD_LT, CREAM, RUST, PAGE, WOOD, WOOD_DK, ...

try:                             # importable standalone (e.g. studio_engine check)
    import promo_timings as TM
except ImportError:              # pragma: no cover
    TM = None


def _tm(name, default):
    return getattr(TM, name, default) if TM is not None else default


CAM = list(_tm("CAM", []) or [])
_LAST_CAM = [0.0, 0.0, "push", dict(cx=W / 2, cy=H / 2, s0=1.0, s1=1.0)]


def is_sober(t):
    """True inside a declared sober interval (no festive bunting in the foreground)."""
    return any(a <= t < b for a, b in _tm("SOBER", []))


def _ease(u):
    u = clamp01(u)
    return u * u * (3.0 - 2.0 * u)


def _pop(t, t0, dur=0.26):
    if t < t0:
        return 0.0
    return 0.35 + 0.65 * eob(clamp01((t - t0) / dur), 1.8)


def cover_scale(dx=0.0, dy=0.0, rot=0.0, pad=1.006):
    """Minimum uniform scale so the rotated/shaken world still fills the 1080x1920 viewport."""
    th = math.radians(rot)
    c, s = math.cos(th), math.sin(th)
    a = (W * abs(c) + H * abs(s)) / 2.0
    b = (H * abs(c) + W * abs(s)) / 2.0
    rx = dx * c + dy * s          # R(-rot) . (dx, dy)
    ry = -dx * s + dy * c
    need = max((a + abs(rx)) / (W / 2.0), (b + abs(ry)) / (H / 2.0))
    return max(1.0, need * pad)


def camera_state(t):
    """Return (dx, dy, scale, rot_deg) for time t (identity when no CAM defined)."""
    if not CAM:
        return 0.0, 0.0, 1.0, 0.0
    dx, dy, sc, rot = 0.0, 0.0, 1.0, 0.0
    last_t0, last_t1, last_kind, last_p = CAM[-1]
    for t0, t1, kind, p in CAM:
        if t0 <= t < t1 or (t >= last_t1 and (t0, t1, kind, p) == (last_t0, last_t1, last_kind, last_p)):
            u = _ease((t - t0) / max(1e-6, t1 - t0))
            if kind in ("push", "pull"):
                a, b = (p["s0"], p["s1"]) if kind == "push" else (p["s1"], p["s0"])
                sc = a + (b - a) * u
                dx = (p.get("cx", W / 2) - W / 2) * (sc - 1)
                dy = (p.get("cy", H / 2) - H / 2) * (sc - 1)
            elif kind == "pan":
                sc = p["s"]
                dx = p["dx0"] + (p["dx1"] - p["dx0"]) * u
            elif kind == "dolly":
                sc = p["s0"] + (p["s1"] - p["s0"]) * u
                dx = (p.get("cx", W / 2) - W / 2) * (sc - 1)
                dy = (p.get("cy", H / 2) - H / 2) * (sc - 1)
                rot = 2.4 * math.sin(math.pi * u)      # gentle out-and-back Dutch sway, 0 at both ends
            elif kind == "dutch":
                sc = p["s"]
                rot = p["tilt0"] + (p["tilt1"] - p["tilt0"]) * u
            elif kind == "whip":
                sc = p["s"]
                # quick flick that starts and returns to centre: 0 -> dx0 -> 0 in 0.24 s
                dx = p.get("dx0", 0.0) * math.sin(math.pi * min(1.0, (t - t0) / 0.24))
            break
    # impact shake from the shared beat sheet (centralised; scenes do not double-shake)
    for t0, amp in _tm("SHAKES", []):
        if t0 <= t < t0 + 0.22:
            q = (t - t0) / 0.22
            a = amp * (1 - q)
            dx += math.sin(t * 190) * a
            dy += math.cos(t * 160) * a * 0.7
    # auto-overscan: never expose a world edge after rotation / pan / shake
    sc = max(sc, cover_scale(dx, dy, rot))
    return dx, dy, sc, rot


def camera_apply(cv, t):
    dx, dy, sc, rot = camera_state(t)
    cv.save()
    cv.translate(W / 2 + dx, H / 2 + dy)
    if abs(rot) > 0.01:
        cv.rotate(rot)
    cv.scale(sc, sc)
    cv.translate(-W / 2, -H / 2)
    return dx, dy, sc, rot


def camera_end(cv):
    cv.restore()


def camera_margins(t):
    """World-space margins (left, top, right, bottom) visible inside the viewport at time t."""
    dx, dy, sc, rot = camera_state(t)
    th = math.radians(-rot)
    c, s = math.cos(th), math.sin(th)
    xs, ys = [], []
    for px, py in ((0, 0), (W, 0), (W, H), (0, H)):
        x, y = px - (W / 2 + dx), py - (H / 2 + dy)
        x, y = x * c - y * s, x * s + y * c
        xs.append(x / sc + W / 2)
        ys.append(y / sc + H / 2)
    return min(xs), min(ys), W - max(xs), H - max(ys)


def audit_camera(t0=0.0, t1=None, fps=None, sub=2, min_margin=-0.5):
    """Check every frame (and sub-samples) that the world still covers the viewport."""
    fps = fps or _tm("FPS", 24)
    if t1 is None:
        t1 = _tm("DUR", 0.0) or 0.0
    n = int(round((t1 - t0) * fps * sub))
    worst_m, worst_t = 1e9, t0
    margins_at_worst = None
    bad = []
    for i in range(max(1, n)):
        t = t0 + i / (fps * sub)
        m = min(camera_margins(t))
        if m < worst_m:
            worst_m, worst_t, margins_at_worst = m, t, camera_margins(t)
        if m < min_margin:
            bad.append((round(t, 3), round(m, 1)))
    return dict(ok=not bad, frames=len(range(0, max(1, n), sub)), samples=max(1, n),
                cam_segments=len(CAM), min_margin_px=round(worst_m, 2), worst_t=round(worst_t, 3),
                margins_at_worst=[round(v, 1) for v in (margins_at_worst or (0, 0, 0, 0))],
                violations=bad[:12], violation_count=len(bad))


def _print_audit(a):
    info = audit_camera(t0=a.t0, t1=a.t1, fps=a.fps, sub=a.sub)
    if info["ok"]:
        print("[camera audit] PASS — %d segments, %d samples (%.3fs), worst margin %.1f px at t=%.3fs"
              % (info["cam_segments"], info["samples"], (a.t1 if a.t1 is not None else _tm("DUR", 0.0)),
                 info["min_margin_px"], info["worst_t"]))
    else:
        print("[camera audit] FAIL — %d exposed sample(s); worst margin %.1f px at t=%.3fs; margins %s"
              % (info["violation_count"], info["min_margin_px"], info["worst_t"], info["margins_at_worst"]))
        for t, m in info["violations"]:
            print("  t=%.3f margin=%.1f px" % (t, m))
    return info


# ============================================================ rubber-hose physics
def squash_scale(t, t0, dur=0.26, amp=0.24):
    """Springy impact squash/stretch factor (sx, sy), conserving approximate area."""
    if t < t0 or t > t0 + dur:
        return 1.0, 1.0
    q = (t - t0) / dur
    s = amp * math.exp(-5.0 * q) * math.cos(q * math.pi * 2.4)
    return 1.0 - s, 1.0 + s


def smear(cv, x, y, w, h, ang, col=GOLD_LT, a=170):
    """Motion smear oval + trailing speed lines for fast limb / prop travel."""
    cv.save(); cv.translate(x, y); cv.rotate(ang)
    ellipse(cv, 0, 0, w, h, col, a, None)
    for k in (-1, 0, 1):
        stroke(cv, [(-w * 1.5, k * h * 0.6), (-w * 0.5, k * h * 0.4)], col, 4, int(a * 0.6))
    cv.restore()


def dust_puff(cv, x, y, t, t0, sc=1.0, n=6, col=(214, 204, 182)):
    if t < t0 or t > t0 + 0.55:
        return
    q = (t - t0) / 0.55
    for k in range(n):
        a = -2.8 + k * 0.42
        r = (18 + 90 * q) * sc
        px = x + math.cos(a) * r
        py = y + math.sin(a) * r * 0.45 - 22 * q * sc
        circle(cv, px, py, (16 + 22 * q) * sc * (1 - 0.35 * q), col, int(150 * (1 - q)), None)


def sweat_arc(cv, x, y, t, phase=0.0, n=3):
    for k in range(n):
        q = ((t * 1.6 + phase + k * 0.33) % 1.0)
        px = x + (q - 0.5) * 240
        py = y - 110 * math.sin(q * math.pi) + 60 * q
        ellipse(cv, px, py, 7, 12, (164, 205, 222), int(200 * math.sin(q * math.pi)), None)


def whip_lines(cv, t, cuts=None, col=CREAM, a=130):
    """Radial speed lines on each hard scene cut (first 0.16 s)."""
    cuts = cuts or [c for k, c in sorted(_tm("CUTS", {}).items()) if k >= 2]
    for c in cuts:
        if c <= t < c + 0.16:
            q = (t - c) / 0.16
            for k in range(14):
                ang = k * math.pi * 2 / 14 + 0.17
                r0, r1 = 340 + 90 * q, 760 + 140 * q
                stroke(cv, [(W / 2 + math.cos(ang) * r0, H / 2 + math.sin(ang) * r0),
                            (W / 2 + math.cos(ang) * r1, H / 2 + math.sin(ang) * r1)],
                       col, 5, int(a * (1 - q)))
            break


# ============================================================ set pieces + broadsheet
def strasbourg_street(cv, t, drift=0.0):
    """Half-timbered houses + cathedral spire silhouette, deterministic and parallax-safe."""
    cv.save(); cv.translate(drift * 0.35, 0)
    path_fill(cv, poly([(430, 1130), (470, 1130), (470, 700), (500, 620),
                        (530, 700), (570, 700), (610, 620), (640, 700),
                        (640, 1130)]), (44, 52, 72), 210, INKC, 5)
    path_fill(cv, poly([(475, 700), (540, 220), (605, 700)]), (52, 62, 84), 230, INKC, 5)
    rect(cv, 532, 150, 16, 90, (52, 62, 84), 230, INKC, 4)
    circle(cv, 540, 142, 12, GOLD_LT, 170, None)
    cv.restore()
    for side in (-1, 1):
        cv.save(); cv.translate(drift * (0.8 if side < 0 else 0.55), 0)
        x0 = -40 if side < 0 else 790
        w = 330
        y0 = 470 + (60 if side > 0 else 0)
        rect(cv, x0, y0, w, 1130 - y0, (206, 190, 158), 220, INKC, 6)
        for row in range(4):
            yy = y0 + 120 + row * 140
            stroke(cv, [(x0, yy), (x0 + w, yy)], WOOD_DK, 12, 240)
            for c in range(3):
                xx = x0 + 30 + c * 110
                stroke(cv, [(xx, yy), (xx + 80, yy + 140)], WOOD_DK, 8, 220)
                stroke(cv, [(xx + 80, yy), (xx, yy + 140)], WOOD_DK, 8, 220)
        path_fill(cv, poly([(x0 - 30, y0 + 4), (x0 + w / 2, y0 - 170), (x0 + w + 30, y0 + 4)]),
                  (110, 62, 50), 240, INKC, 6)
        for k in range(2):
            wx = x0 + 70 + k * 150
            rrect(cv, wx, y0 + 230, 70, 96, 8, (238, 196, 116), 200, INKC, 5)
            stroke(cv, [(wx + 35, y0 + 230), (wx + 35, y0 + 326)], WOOD_DK, 5, 230)
        cv.restore()


def broadsheet_frame(cv, t, col=GOLD):
    """Woodcut broadsheet corner flourishes + hatched border for the sober S5 / end card."""
    for sx in (1, -1):
        for sy in (1, -1):
            cv.save(); cv.translate(W / 2, H / 2); cv.scale(sx, sy); cv.translate(-W / 2, -H / 2)
            stroke(cv, [(46, 220), (46, 150), (116, 150)], col, 6, 190)
            circle(cv, 46, 150, 9, col, 190, None)
            stroke(cv, [(64, 224), (64, 168), (120, 168)], col, 2, 120)
            for k in range(5):
                cx, cy = 74 + k * 10, 190 - k * 10
                stroke(cv, [(cx, cy), (cx + 16, cy - 16)], col, 2, 80)
            cv.restore()
    for k in range(9):
        yy = 360 + k * 120
        stroke(cv, [(26, yy), (58, yy - 26)], col, 2, 50)
        stroke(cv, [(W - 26, yy), (W - 58, yy - 26)], col, 2, 50)


def woodcut_grain(cv, seed=5, a=24):
    """Faint deterministic paper/woodcut hatching for the sober scenes."""
    rng = random.Random(seed)
    for k in range(150):
        x = rng.randint(12, W - 40)
        y = rng.randint(140, 1780)
        l = rng.randint(14, 46)
        dx, dy = ((l, 0), (0, l), (l, l), (l, -l))[rng.randrange(4)]
        stroke(cv, [(x, y), (x + dx, y + dy)], (210, 200, 176), a, 2)


def ground_shadow(cv, x, y, rx, ry, a=85):
    """Soft contact shadow ellipse beneath characters/props to seat them on the street."""
    ellipse(cv, x, y + ry * 0.15, rx * 1.08, ry, (8, 8, 14), int(a * 0.45), None)
    ellipse(cv, x, y, rx, ry, (8, 8, 14), a, None)


# ============================================================ transitions + depth
def page_wipe(cv, t, cuts=None, dur=0.16):
    """Torn-paper page wipe centred on each scene cut.

    Pre-cut (tc-dur .. tc): a cream broadsheet page slides in from the left until it
    covers the frame. Post-cut (tc .. tc+dur): the page slides off to the right,
    revealing the new scene behind it. Total cover = 2*dur, fully hides the cut.
    """
    cuts = cuts or [c for k, c in sorted(_tm("CUTS", {}).items()) if k >= 2]
    for tc in cuts:
        if tc - dur <= t < tc:
            q = (t - (tc - dur)) / dur
            edge = -60.0 + (W + 120.0) * eio(clamp01(q))       # leading (right) torn edge
            pth = skia.Path(); pth.moveTo(-14, -14)
            pth.lineTo(edge + 28, -14)
            for yy in range(0, 1961, 80):
                jag = 24 * math.sin(yy * 0.045 + tc * 9.0) + 10 * math.sin(yy * 0.11)
                pth.lineTo(edge + jag, yy)
            pth.lineTo(-14, 1934); pth.close()
            path_fill(cv, pth, (244, 234, 208), 255, INKC, 6)
            for yy in range(130, 1900, 150):
                if yy < edge - 10:
                    stroke(cv, [(20, yy), (max(24.0, min(edge - 24, W)), yy)], (206, 192, 162), 3, 150)
            stroke(cv, [(edge + 4, 0), (edge - 10, H)], (120, 96, 64), 4, 80)
            return
        elif tc <= t < tc + dur:
            q = (t - tc) / dur
            edge = -60.0 + (W + 120.0) * eio(clamp01(q))       # trailing (left) torn edge
            pth = skia.Path(); pth.moveTo(W + 14, -14)
            pth.lineTo(edge + 28, -14)
            for yy in range(0, 1961, 80):
                jag = 24 * math.sin(yy * 0.045 + tc * 9.0) + 10 * math.sin(yy * 0.11)
                pth.lineTo(edge + jag, yy)
            pth.lineTo(W + 14, 1934); pth.close()
            path_fill(cv, pth, (244, 234, 208), 255, INKC, 6)
            for yy in range(130, 1900, 150):
                if yy > edge + 100:
                    stroke(cv, [(max(20.0, min(edge + 120, W - 20)), yy), (W - 20, yy)],
                           (206, 192, 162), 3, 150)
            stroke(cv, [(edge + 4, 0), (edge - 10, H)], (120, 96, 64), 4, 80)
            return


def foreground_layer(cv, t, dx=0.0, dy=0.0, bunting=None):
    """Parallax foreground: top bunting garland + dark cobble edge, shifted faster than the world."""
    if bunting is None:
        bunting = not is_sober(t)
    cv.save(); cv.translate(dx * 0.28, dy * 0.20)
    if bunting:
        # In the hook scenes (open + loop) the garland sway is periodic in LOOP_PERIOD
        # so the loop's last frame matches frame 0 exactly.
        lp = getattr(TM, "LOOP_PERIOD", None) if TM is not None else None
        cuts = getattr(TM, "CUTS", {}) if TM is not None else {}
        hook_ph = None
        if lp and cuts and 2 in cuts and 8 in cuts and (t < cuts[2] or t >= cuts[8]):
            lt = t if t < cuts[2] else t - cuts[8]
            hook_ph = 2.0 * math.pi * lt / lp
        x0, x1 = 590, 1130
        pts = []
        for k in range(13):
            u = k / 12
            xx = x0 + (x1 - x0) * u
            if hook_ph is None:
                bob = 5 * math.sin(t * 2.2 + u * 5)
            else:
                bob = 5 * math.sin(2.0 * hook_ph + u * 5)
            yy = 128 + 46 * math.sin(u * math.pi) + bob
            pts.append((xx, yy))
        stroke(cv, pts, (32, 26, 24), 5, 235)
        cols = (RUST, GOLD_LT, (196, 186, 160), (96, 118, 150))
        for k in range(12):
            ax, ay = pts[k]
            bx, by = pts[k + 1]
            mx, my = (ax + bx) / 2, (ay + by) / 2
            if hook_ph is None:
                sway = 10 * math.sin(t * 2.6 + k * 0.8)
            else:
                sway = 10 * math.sin(2.0 * hook_ph + k * 0.8)
            path_fill(cv, poly([(ax + 4, ay), (bx - 4, by), (mx + sway, my + 58)]),
                      cols[k % 4], 240, INKC, 4)
    rng = random.Random(99)
    for k in range(8):
        bx = -40 + k * 158 + rng.randint(-18, 18)
        by = 1818 + rng.randint(-14, 26)
        rrect(cv, bx, by, 176, 70, 22, (18, 20, 28), 150, (8, 9, 14), 4)
        rrect(cv, bx + 8, by + 6, 100, 18, 8, (58, 62, 78), 70, None, 0)
    cv.restore()


# ============================================================ story-payoff overlays
def music_meter(cv, t):
    """Rising MUSIC pressure gauge; levels/labels come from TM.METER (no-op if absent)."""
    M = _tm("METER", None)
    if not M or not (M["show"] <= t < M["hide"]):
        return
    x, y, w, h = M["x"], M["y"], M["w"], M["h"]
    levels = M.get("levels") or [(M["show"], 0.02), (M["hide"] - 0.01, 1.0)]
    val = levels[0][1]
    for t0, v in levels:
        if t >= t0:
            val = v
    red_t = M.get("redline", levels[-1][0])
    red = t >= red_t
    rrect(cv, x - 8, y - 8, w + 16, h + 16, 14, (36, 40, 56), 235, INKC, 5)
    rrect(cv, x, y, w, h, 9, (18, 22, 34), 255, GOLD_D, 4)
    fh = max(8.0, (h - 16) * val)
    col = RUST if red else GOLD_LT
    q = clamp01((t - red_t) / 0.25) if red else 0.0
    if red:
        glow_ellipse(cv, x + w / 2, y + h - fh / 2, w * 1.5, fh * 0.75, (232, 92, 54), 55 + 45 * q)
    rrect(cv, x + 7, y + h - 8 - fh, w - 14, fh, 6, col, 235, None, 0)
    for k in range(1, 9):
        yy = y + 12 + (h - 24) * k / 9
        stroke(cv, [(x + 10, yy), (x + (34 if k % 2 else 52), yy)], CREAM, 3, 140)
    ry = y + h - 8 - (h - 16) * 0.90
    stroke(cv, [(x - 18, ry), (x + w + 18, ry)], RUST, 5, 235)
    draw_tracked(cv, M.get("label", "MUSIC"), ELITE, 26, x + w / 2, y - 28,
                 GOLD_LT if not red else RUST, 240, 4, "center")
    if red:
        s = 0.6 + 0.4 * _pop(t, red_t, 0.22)
        cv.save(); cv.translate(x + w / 2, y + h + 60); cv.scale(s, s)
        draw_torn_panel(cv, 0, 0, 190, 62, -4, seed=91, fill=RUST, fill2=(128, 48, 34),
                        outline=GOLD_LT, ow=4, amp=3.5)
        draw_tracked(cv, M.get("red_label", "REDLINE"), ELITE, 24, 0, 9, CREAM, 250, 3, "center")
        cv.restore()


def myth_record_split(cv, t):
    """MYTH vs RECORD scoreboard for a sober S5; no-op if TM.SPLIT is absent."""
    S = _tm("SPLIT", None)
    if not S or not (S["show"] <= t < S["hide"]):
        return
    q = _pop(t, S["show"], 0.30)
    cv.save(); cv.translate(540, 1290); cv.scale(0.88 + 0.12 * q, 0.88 + 0.12 * q); cv.translate(-540, -1290)
    draw_torn_panel(cv, 270, 1290, 350, 186, -1.2, seed=61, fill=(56, 52, 60),
                    fill2=(38, 36, 44), outline=GOLD_D, ow=4, amp=3)
    draw_torn_panel(cv, 680, 1290, 350, 186, 1.2, seed=62, fill=(44, 54, 66),
                    fill2=(28, 36, 48), outline=GOLD_D, ow=4, amp=3)
    draw_tracked(cv, S.get("left_label", "LATER ACCOUNTS"), ELITE, 20, 270, 1230,
                 (226, 208, 172), 225, 3, "center")
    draw_tracked(cv, S.get("right_label", "1518 RECORDS"), ELITE, 20, 680, 1230,
                 (226, 208, 172), 225, 3, "center")
    stroke(cv, [(110, 1252), (430, 1252)], GOLD_D, 3, 150)
    stroke(cv, [(520, 1252), (840, 1252)], GOLD_D, 3, 150)
    out_text(cv, S.get("left_val", "15/DAY"), PLAY_XB, 52, 270, 1335, CREAM, INKC, 7, "center")
    out_text(cv, S.get("right_val", "0"), PLAY_XB, 72, 638, 1348, GOLD_LT, INKC, 8, "center")
    out_text(cv, S.get("right_q", "?"), PLAY_XB, 60, 726, 1342, RUST, INKC, 7, "center")
    cv.restore()


def end_tease(cv, t):
    """Debate prompt + next-case tease on the end card; no-op unless TM.EC['tease'] + TM.TEASE."""
    ec = _tm("EC", {})
    tt = ec.get("tease") if isinstance(ec, dict) else None
    T = _tm("TEASE", None)
    if tt is None or not T or t < tt:
        return
    q = _pop(t, tt, 0.30)
    if q <= 0.02:
        return
    cv.save(); cv.translate(540, 1510); cv.scale(0.82 + 0.18 * q, 0.82 + 0.18 * q); cv.translate(-540, -1510)
    draw_torn_panel(cv, 540, 1510, 720, 150, 1.2, seed=73, fill=(46, 50, 68),
                    fill2=(28, 32, 46), outline=GOLD, ow=5, amp=4)
    draw_tracked(cv, T.get("text1", "COMMENT YOUR THEORY"), PLAY_XB, 36, 540, 1480, GOLD_LT, 245, 4, "center")
    draw_text(cv, T.get("text2", "NEXT CASE COMING"), ELITE, 24, 540, 1535, CREAM, 225, "center")
    cv.restore()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Camera track audit (world coverage per frame)")
    ap.add_argument("--audit", action="store_true", help="sample every frame and check for exposed edges")
    ap.add_argument("--t0", type=float, default=0.0)
    ap.add_argument("--t1", type=float, default=None)
    ap.add_argument("--fps", type=int, default=None)
    ap.add_argument("--sub", type=int, default=2, help="sub-samples per frame")
    a = ap.parse_args()
    if a.audit:
        res = _print_audit(a)
        raise SystemExit(0 if res["ok"] else 1)
    ap.print_help()
