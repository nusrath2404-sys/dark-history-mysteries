#!/usr/bin/env python3
"""DHM cartoon rig + shared props (rubber-hose style, coded with Skia).

Approved look from dhm-cartoon-test: pivoted monk rig (two-bone IK arms, squash &
stretch, blinks, pupils, mouth shapes, on twos), devil rig, candle-lit study,
aged-paper tags and captions. Everything here is deterministic f(t).
"""
import math, os, random
import skia

W, H, FPS = 1920, 1080, 24
ROOT = os.path.dirname(os.path.abspath(__file__))
# Fonts live next to the rig in a fresh project (toon/fonts), under toon/kit/fonts
# in projects scaffolded before this fix, or under kit/fonts in the skill itself.
# Never silently fall back to the system font if one is missing.
FONT_DIRS = [os.path.join(ROOT, "fonts"),
             os.path.join(ROOT, "kit", "fonts"),
             os.path.join(ROOT, "kit")]
FDIR = next((d for d in FONT_DIRS
             if os.path.isdir(d) and any(n.lower().endswith((".ttf", ".otf")) for n in os.listdir(d))),
            FONT_DIRS[0])
FL = 930.0                     # stage floor for the 42s build

INKC = (36, 29, 22)
INK = INKC
SKIN = (242, 200, 148); SKIN_SH = (214, 166, 112)
ROBE = (107, 74, 47); ROBE_SH = (80, 53, 32); HOOD = (84, 59, 36)
WOOD = (122, 82, 48); WOOD_DK = (92, 60, 35); WOOD_LT = (146, 102, 62)
DEVIL_R = (194, 59, 42); DEVIL_SH = (158, 43, 30); BELLY = (238, 205, 160)
WALL_T = (56, 68, 84); WALL_B = (34, 42, 54)
PAGE = (240, 230, 200); PAGE_DK = (214, 198, 160)
GOLD = (217, 169, 79); GOLD_LT = (240, 205, 126); TEAL = (46, 74, 79); TEAL_DK = (32, 54, 58)
RUST = (176, 81, 47); ICE = (159, 180, 196); CREAM = (244, 236, 214)
STONE = (86, 96, 112); STONE_DK = (62, 72, 88); STONE_LT = (108, 118, 134)
MORTAR = (46, 54, 68)

ELITE = "special-elite-v20-latin-regular.ttf"
PLAY_B = "playfair-display-v40-latin-700.ttf"
PLAY_XB = "playfair-display-v40-latin-900.ttf"
PLAY_R = "playfair-display-v40-latin-regular.ttf"
PLAY_I = "playfair-display-v40-latin-italic.ttf"
BANGERS = "bangers-v25-latin-regular.ttf"
CAVEAT_B = "caveat-v23-latin-700.ttf"
CAVEAT_R = "caveat-v23-latin-regular.ttf"

# ---------------- math / colour helpers ----------------
def C(rgb, a=255): return skia.Color(int(rgb[0]), int(rgb[1]), int(rgb[2]), int(a))
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, t): return a + (b - a) * t
def sstep(x): x = clamp01(x); return x * x * (3 - 2 * x)
def eio(x):
    x = clamp01(x)
    return x * x * (3 - 2 * x) if x < .5 else 1 - ((-2 * x + 2) ** 2) / 2
def eob(x, s=1.5):
    x = clamp01(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
def ein(x): x = clamp01(x); return x * x
def win(t, a, b): return sstep((t - a) / (b - a)) if b != a else (1.0 if t >= b else 0.0)
def pulse(t, c, w): return math.exp(-(((t - c) / w) ** 2))
def rot2(x, y, deg):
    r = math.radians(deg); c, s = math.cos(r), math.sin(r)
    return (x * c - y * s, x * s + y * c)
def blend_keys(keys, t):
    for i in range(len(keys) - 1):
        t0, v0 = keys[i]; t1, v1 = keys[i + 1]
        if t0 <= t <= t1:
            p = eio((t - t0) / max(.001, t1 - t0))
            if isinstance(v0, tuple):
                return tuple(lerp(a, b, p) for a, b in zip(v0, v1))
            return lerp(v0, v1, p)
    return keys[-1][1] if t > keys[-1][0] else keys[0][1]

# ---------------- paint / text helpers ----------------
_fonts = {}
_typefaces = {}
def _font_path(name):
    if os.path.isabs(name) and os.path.exists(name):
        return name
    for d in FONT_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    raise FileNotFoundError(
        "font %r not found in %s (copy skills/rubber-hose-toon/kit/fonts into toon/fonts)"
        % (name, ", ".join(FONT_DIRS)))

def font(name, size):
    k = (name, size)
    if k not in _fonts:
        if name not in _typefaces:
            tf = skia.Typeface.MakeFromFile(_font_path(name))
            if tf is None:
                raise RuntimeError("Skia could not load font %r" % _font_path(name))
            _typefaces[name] = tf
        _fonts[k] = skia.Font(_typefaces[name], size)
    return _fonts[k]

def P_fill(rgb, a=255): return skia.Paint(AntiAlias=True, Color=C(rgb, a))

def text_w(text, fname, size):
    return font(fname, size).measureText(text)

def draw_text(cv, text, fname, size, x, y, rgb, a=255, align="left"):
    f = font(fname, size)
    w = f.measureText(text)
    if align == "center": x -= w / 2
    elif align == "right": x -= w
    cv.drawString(text, x, y, f, P_fill(rgb, a))
    return w

def draw_tracked(cv, text, fname, size, x, y, rgb, a=255, track=4.0, align="left"):
    f = font(fname, size)
    widths = [f.measureText(ch) for ch in text]
    total = sum(widths) + track * max(0, len(text) - 1)
    if align == "center": x -= total / 2
    elif align == "right": x -= total
    for ch, wd in zip(text, widths):
        cv.drawString(ch, x, y, f, P_fill(rgb, a)); x += wd + track
    return total

def path_fill(cv, path, rgb, a=255, outline=None, ow=5):
    cv.drawPath(path, P_fill(rgb, a))
    if outline:
        p = P_fill(outline, a); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(ow)
        p.setStrokeJoin(skia.Paint.kRound_Join); cv.drawPath(path, p)

def stroke(cv, pts, rgb, wd, a=255):
    path = skia.Path(); path.moveTo(*pts[0])
    for pt in pts[1:]: path.lineTo(*pt)
    p = P_fill(rgb, a); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(wd)
    p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    cv.drawPath(path, p); return path

def curve_stroke(cv, p0, pc, p1, rgb, wd, a=255):
    path = skia.Path(); path.moveTo(*p0); path.quadTo(pc[0], pc[1], p1[0], p1[1])
    p = P_fill(rgb, a); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(wd)
    p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    cv.drawPath(path, p); return path

def circle(cv, x, y, r, rgb, a=255, outline=None, ow=4):
    p = skia.Path(); p.addOval(skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r))
    path_fill(cv, p, rgb, a, outline, ow)

def ellipse(cv, x, y, rx, ry, rgb, a=255, outline=None, ow=4):
    p = skia.Path(); p.addOval(skia.Rect.MakeXYWH(x - rx, y - ry, 2 * rx, 2 * ry))
    path_fill(cv, p, rgb, a, outline, ow)

def rect(cv, x, y, w, h, rgb, a=255, outline=None, ow=4):
    p = skia.Path(); p.addRect(skia.Rect.MakeXYWH(x, y, w, h))
    path_fill(cv, p, rgb, a, outline, ow)

def rrect(cv, x, y, w, h, r, rgb, a=255, outline=None, ow=4):
    p = skia.Path(); p.addRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r)
    path_fill(cv, p, rgb, a, outline, ow)

def poly(pts):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    p.close(); return p

def grad_rect(cv, x, y, w, h, c1, c2, a=255, horizontal=False):
    if horizontal:
        sh = skia.GradientShader.MakeLinear([skia.Point(x, y), skia.Point(x + w, y)], [C(c1, a), C(c2, a)], None, skia.TileMode.kClamp)
    else:
        sh = skia.GradientShader.MakeLinear([skia.Point(x, y), skia.Point(x, y + h)], [C(c1, a), C(c2, a)], None, skia.TileMode.kClamp)
    cv.drawRect(skia.Rect.MakeXYWH(x, y, w, h), skia.Paint(AntiAlias=True, Shader=sh))

def glow(cv, x, y, r, rgb, a):
    sh = skia.GradientShader.MakeRadial(skia.Point(x, y), r, [C(rgb, a), C(rgb, 0)], None, skia.TileMode.kClamp)
    cv.drawRect(skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), skia.Paint(AntiAlias=True, Shader=sh))

def eclipse(x, y, x2, y2, l1, l2, bend=+1):
    """two-bone IK: elbow for shoulder (x,y) -> hand (x2,y2)."""
    dx, dy = x2 - x, y2 - y; dd = math.hypot(dx, dy) or 1.0
    d = max(20.0, min(dd, l1 + l2 - 4))
    ux, uy = dx / dd, dy / dd
    a = (l1 * l1 - l2 * l2 + d * d) / (2 * d); h = math.sqrt(max(0.0, l1 * l1 - a * a))
    px, py = -uy * bend, ux * bend
    return (x + ux * a + px * h, y + uy * a + py * h)

def star_path(cx, cy, r_out, r_in, n=5, rot=0.0):
    p = skia.Path()
    for i in range(2 * n):
        aa = i * math.pi / n + rot; rr = r_out if i % 2 == 0 else r_in
        x, y = cx + math.cos(aa) * rr, cy + math.sin(aa) * rr
        if i == 0: p.moveTo(x, y)
        else: p.lineTo(x, y)
    p.close(); return p

# ---------------- aged paper panels / tags ----------------
def torn_local(w, h, seed, amp=7.0, step=30):
    rng = random.Random(seed)
    x0, x1, y0, y1 = -w / 2, w / 2, -h / 2, h / 2
    pts = []
    n = max(2, int(w / step))
    for i in range(n + 1):
        x = x0 + w * i / n
        y = y0 + rng.uniform(-amp, amp) + (rng.uniform(-amp * 1.6, amp * 1.6) if 0 < i < n else 0)
        pts.append((x, y))
    n = max(2, int(h / step))
    for i in range(1, n + 1):
        y = y0 + h * i / n
        pts.append((x1 + rng.uniform(-amp, amp) + rng.uniform(-amp * 1.2, amp * 1.2), y))
    n = max(2, int(w / step))
    for i in range(1, n + 1):
        x = x1 - w * i / n
        y = y1 + rng.uniform(-amp, amp) + (rng.uniform(-amp * 1.6, amp * 1.6) if 0 < i < n else 0)
        pts.append((x, y))
    n = max(2, int(h / step))
    for i in range(1, n):
        y = y1 - h * i / n
        pts.append((x0 + rng.uniform(-amp, amp) + rng.uniform(-amp * 1.2, amp * 1.2), y))
    return pts

def draw_torn_panel(cv, cx, cy, w, h, rot=0.0, seed=1, scale=1.0, fill=PAGE, fill2=PAGE_DK,
                    alpha=255, shadow=True, amp=7.0, outline=INKC, ow=4.0, speckle=True):
    if scale <= 0.01 or alpha <= 0: return
    pts = torn_local(w, h, seed, amp)
    cv.save(); cv.translate(cx, cy); cv.rotate(rot); cv.scale(scale, scale)
    path = poly(pts)
    if shadow:
        cv.save(); cv.translate(11, 15); cv.drawPath(path, P_fill((6, 8, 11), int(alpha * .42))); cv.restore()
    sh = skia.GradientShader.MakeLinear([skia.Point(0, -h / 2), skia.Point(0, h / 2)], [C(fill, alpha), C(fill2, alpha)], None, skia.TileMode.kClamp)
    cv.drawPath(path, skia.Paint(AntiAlias=True, Shader=sh))
    if speckle:
        rng = random.Random(seed * 7 + 3)
        cv.save(); cv.clipPath(path, skia.ClipOp.kIntersect, True)
        for _ in range(int(w * h / 2400)):
            cv.drawRect(skia.Rect.MakeXYWH(rng.uniform(-w / 2, w / 2), rng.uniform(-h / 2, h / 2), 2.4, 2.4),
                        P_fill((120, 96, 60), rng.randint(14, 40)))
        cv.restore()
    if outline and ow:
        p = P_fill(outline, alpha); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(ow)
        p.setStrokeJoin(skia.Paint.kRound_Join); cv.drawPath(path, p)
    cv.restore()

def draw_tape(cv, x, y, rot, w=150, h=36, a=150):
    cv.save(); cv.translate(x, y); cv.rotate(rot)
    rrect(cv, -w / 2, -h / 2, w, h, 3, (234, 222, 190), a, (120, 100, 70), 2)
    cv.restore()

def draw_tag(cv, text, cx, cy, size=46, rot=0.0, t=0.0, t0=0.0, fg=None, fill=PAGE, fill2=PAGE_DK,
             fname=None, seed=1, pad_x=36, pad_y=20, tape=False, appear=0.22, over=1.7, shadow=True,
             amp=6.0, ow=4.0, alpha=255, scale_mul=1.0, bounce=True):
    """Aged-paper tag popping in at t0 with easeOutBack."""
    if t < t0: return 0.0
    p = clamp01((t - t0) / appear)
    s = (0.55 + 0.45 * eob(p, over)) if bounce else 0.55 + 0.45 * eio(p)
    fname = fname or ELITE; fg = fg or INKC
    tw = text_w(text, fname, size)
    w = tw + 2 * pad_x; h = size * 1.28 + 2 * pad_y
    # tiny settle wobble after landing
    wob = math.sin((t - t0) * 15) * 2.2 * math.exp(-(t - t0) * 7) if p >= 1 else 0.0
    draw_torn_panel(cv, cx, cy, w, h, rot + wob, seed, s * scale_mul, fill, fill2, alpha, shadow, amp, INKC, ow)
    if tape:
        draw_tape(cv, cx + (w * .34), cy - h * .42, 16, 120, 32, int(140 * alpha / 255))
    cv.save(); cv.translate(cx, cy); cv.rotate(rot + wob); cv.scale(s * scale_mul, s * scale_mul)
    draw_text(cv, text, fname, size, 0, size * 0.34, fg, alpha, "center")
    cv.restore()
    return p

# ---------------- study background ----------------
def draw_study_bg(cv, t, floor=FL, dawn=0.0, dark=0.0, window=(95, 150, 250, 330)):
    par = math.sin(t * .3) * 5
    grad_rect(cv, 0, 0, W, floor, WALL_T, WALL_B)
    cv.save(); cv.translate(par * .4, 0)
    wx, wy, ww, wh = window
    winp = skia.Path(); winp.moveTo(wx, wy + wh); winp.lineTo(wx, wy + 90)
    winp.quadTo(wx + ww / 2, wy - 46, wx + ww, wy + 90); winp.lineTo(wx + ww, wy + wh); winp.close()
    # sky: night -> dawn
    path_fill(cv, winp, (22, 30, 46), 255, INKC, 7)
    cv.save(); cv.clipPath(winp, skia.ClipOp.kIntersect, True)
    if dawn > 0:
        grad_rect(cv, wx - 10, wy - 60, ww + 20, wh + 80, (247, 196, 98), (233, 132, 74), int(255 * dawn))
    srng = random.Random(3)
    for _ in range(26):
        cv.drawCircle(srng.uniform(wx, wx + ww), srng.uniform(wy, wy + wh), srng.uniform(1.2, 2.6), P_fill((235, 240, 250), int(200 * (1 - dawn))))
    mx, my = wx + 158, wy + 108
    if dawn < 0.95:
        circle(cv, mx, my, 42, (238, 232, 200), int(255 * (1 - dawn)), INKC, 4)
        circle(cv, mx + 20, my - 12, 36, (22, 30, 46), int(255 * (1 - dawn)), None)
        glow(cv, mx, my, 110, (240, 230, 180), int(60 * (1 - dawn)))
    if dawn > 0.05:
        sx, sy = wx + 168, wy + 230 - 150 * dawn
        circle(cv, sx, sy, 50, (252, 226, 140), int(255 * dawn), None)
        glow(cv, sx, sy, 160, (255, 214, 120), int(120 * dawn))
    cxoff = ((t * 14) % 340) - 60
    for (ccx, ccy, cr) in [(cxoff, 300, 34), (cxoff + 44, 312, 26), (cxoff - 40, 314, 24)]:
        circle(cv, wx + ccx, wy + ccy - 180, cr, (58, 68, 92), int(220 * (1 - dawn)), None)
    stroke(cv, [(wx + ww / 2, wy - 10), (wx + ww / 2, wy + wh)], INKC, 8)
    stroke(cv, [(wx, wy + 170), (wx + ww, wy + 170)], INKC, 8)
    cv.restore()
    # shelf with books upper-right
    sx0, sy0 = 660, 230
    rect(cv, sx0 - 16, sy0 + 196, 330, 16, WOOD_DK, 255, INKC, 4)
    brng = random.Random(9); bx = sx0
    bcols = [(150, 84, 52), (92, 110, 96), (170, 140, 84), (110, 76, 110), (64, 96, 124), (178, 104, 62), (86, 128, 116)]
    for bi in range(7):
        bw2 = brng.uniform(30, 46); bh2 = brng.uniform(130, 184)
        rect(cv, bx, sy0 + 196 - bh2, bw2, bh2, bcols[bi % len(bcols)], 255, INKC, 4)
        rect(cv, bx + 5, sy0 + 196 - bh2 + 12, bw2 - 10, 8, GOLD, 160, None)
        bx += bw2 + 8
    ellipse(cv, bx + 18, sy0 + 168, 24, 30, (120, 140, 150), 255, INKC, 4)
    glow(cv, 540, 980, 760, (150, 175, 210), int(34 * (1 - dawn)))
    cv.restore()
    # floor
    if dawn > 0:
        c1 = tuple(int(lerp(a, b, dawn)) for a, b in zip((74, 58, 44), (128, 90, 58)))
        c2 = tuple(int(lerp(a, b, dawn)) for a, b in zip((48, 38, 30), (82, 58, 42)))
    else:
        c1, c2 = (74, 58, 44), (48, 38, 30)
    grad_rect(cv, 0, floor - 70, W, H - floor + 70, c1, c2)
    stroke(cv, [(0, floor - 70), (W, floor - 70)], INKC, 6)
    for fy in (floor + 40, floor + 120, floor + 210):
        stroke(cv, [(0, fy), (W, fy)], (40, 32, 26), 4, 160)
    for fx in (180, 480, 780):
        stroke(cv, [(fx, floor - 66), (fx - 40, H)], (40, 32, 26), 4, 130)
    ellipse(cv, 540, floor + 80, 400, 74, (122, 58, 44), 235, INKC, 5)
    ellipse(cv, 540, floor + 80, 330, 52, (150, 78, 58), 255, None)
    ellipse(cv, 540, floor + 80, 200, 30, (172, 100, 70), 255, None)
    if dark > 0:
        cv.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), P_fill((8, 12, 20), int(255 * dark)))

# ---------------- desk / props ----------------
def draw_desk_back(cv, top=1210, floor=FL):
    rect(cv, 160, top - 8, 760, 30, WOOD_LT, 255, INKC, 5)
    for lx in (196, 884):
        rect(cv, lx, top + 22, 30, floor - top - 22, WOOD_DK, 255, INKC, 4)

def draw_desk_front(cv, top=1210, floor=FL):
    rect(cv, 186, top + 22, 708, floor - top - 46, WOOD, 255, INKC, 6)
    rect(cv, 216, top + 52, 648, 112, WOOD_DK, 255, INKC, 5)
    circle(cv, 540, top + 108, 13, GOLD, 255, INKC, 4)
    rect(cv, 216, top + 184, 648, 8, WOOD_DK, 180, None)
    rect(cv, 186, top + 22, 708, 18, WOOD_LT, 255, None)

def candle(cv, x, base_y, gust, t, s=1.0, h=70.0):
    rect(cv, x - 26 * s, base_y - 10 * s, 52 * s, 12 * s, (150, 122, 74), 255, INKC, 3)
    if h > 3:
        rect(cv, x - 10 * s, base_y - h * s, 20 * s, (h - 8) * s, (238, 226, 196), 255, INKC, 3)
    fl = 1 + .16 * math.sin(t * 11 + x)
    lean = gust * -46 * s; stretch = 1 + gust * 1.3
    fx, fy = x + lean, base_y - h * s
    flame = skia.Path(); flame.moveTo(fx - 13 * s * (1 + gust * .7), fy)
    flame.quadTo(fx - 16 * s, fy - 44 * s * fl * stretch, fx + lean * .4, fy - 62 * s * fl * stretch)
    flame.quadTo(fx + 16 * s, fy - 40 * s * fl, fx + 12 * s, fy); flame.close()
    path_fill(cv, flame, (246, 178, 84), 255, INKC, 3)
    glow(cv, fx, fy - 26 * s, 105 * s * fl, (246, 190, 100), 72)

def draw_quill(cv, hx, hy, ang_deg, a=255, s=1.0):
    cv.save(); cv.translate(hx, hy); cv.rotate(ang_deg); cv.scale(s, s)
    feather = skia.Path(); feather.moveTo(0, 0); feather.quadTo(34, -44, 72, -58); feather.quadTo(44, -14, 5, 5); feather.close()
    path_fill(cv, feather, (244, 240, 228), a, INKC, 3)
    stroke(cv, [(0, 0), (24, -22), (64, -52)], (120, 100, 70), 3, a)
    cv.restore()

def draw_inkpot(cv, x, y):
    rect(cv, x - 28, y - 26, 56, 40, (40, 36, 34), 255, INKC, 4)
    ellipse(cv, x, y - 24, 24, 9, (24, 22, 30), 255, INKC, 3)
    glow(cv, x, y - 26, 44, GOLD_LT, 40)

def draw_giant_book(cv, cx, cy, w=400, h=520, rot=0.0, sx=1.0, sy=1.0, t=0.0, glow_a=0.0, show_title=True):
    """Closed hero book (Codex Gigas / Devil's Bible) facing camera."""
    cv.save(); cv.translate(cx, cy); cv.rotate(rot); cv.scale(sx, sy)
    x0, y0 = -w / 2, -h / 2
    if glow_a > 0: glow(cv, 0, 0, w * 0.95, GOLD_LT, int(glow_a))
    # page block edge right + bottom
    rect(cv, x0 + 26, y0 + 10, w - 12, h - 8, PAGE, 255, INKC, 6)
    for i in range(4):
        stroke(cv, [(x0 + w + 4, y0 + 26 + i * h * .22), (x0 + w + 4, y0 + 52 + i * h * .22)], (150, 132, 96), 3)
    # spine (left)
    rrect(cv, x0 - 4, y0 + 4, 52, h - 2, 14, TEAL_DK, 255, INKC, 6)
    for ry in (-h * .3, -h * .08, h * .14, h * .36):
        rect(cv, x0 + 2, ry, 40, 14, GOLD, 230, INKC, 3)
        rect(cv, x0 + 2, ry + 20, 40, 8, GOLD, 140, None)
    # cover
    rrect(cv, x0 + 40, y0, w - 40, h, 14, TEAL, 255, INKC, 7)
    grad_rect(cv, x0 + 46, y0 + 6, (w - 40) * .55, h - 12, (255, 255, 255), TEAL, 1)  # no-op tint guard
    cv.save()
    cover = skia.Path(); cover.addRoundRect(skia.Rect.MakeXYWH(x0 + 40, y0, w - 40, h), 14, 14)
    cv.clipPath(cover, skia.ClipOp.kIntersect, True)
    grad_rect(cv, x0 + 40, y0, w - 40, h, (76, 108, 110), (28, 48, 52), 120, horizontal=True)
    grad_rect(cv, x0 + 40, y0, w - 40, h, (0, 0, 0), (0, 0, 0), 0)
    cv.restore()
    # gold frame
    p = P_fill(GOLD, 240); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(6); p.setStrokeJoin(skia.Paint.kRound_Join)
    cv.drawRoundRect(skia.Rect.MakeXYWH(x0 + 62, y0 + 22, w - 84, h - 44), 8, 8, p)
    p2 = P_fill(GOLD, 130); p2.setStyle(skia.Paint.kStroke_Style); p2.setStrokeWidth(2.5)
    cv.drawRoundRect(skia.Rect.MakeXYWH(x0 + 74, y0 + 34, w - 108, h - 68), 6, 6, p2)
    # corner studs
    for (qx, qy) in [(x0 + 80, y0 + 40), (x0 + w - 64, y0 + 40), (x0 + 80, y0 + h - 40), (x0 + w - 64, y0 + h - 40)]:
        circle(cv, qx, qy, 9, GOLD, 255, INKC, 3)
    # gold devil emblem (horns + grin) top
    ecx, ecy = x0 + 40 + (w - 40) / 2, y0 + h * .27
    er = w * .155
    circle(cv, ecx, ecy, er * 1.25, (26, 44, 48), 230, GOLD, 4)
    for sgn in (-1, 1):
        horn = skia.Path(); horn.moveTo(ecx + sgn * er * .5, ecy - er * .45)
        horn.quadTo(ecx + sgn * er * 1.15, ecy - er * 1.15, ecx + sgn * er * 1.0, ecy - er * 1.3)
        horn.quadTo(ecx + sgn * er * .95, ecy - er * .5, ecx + sgn * er * .78, ecy - er * .2); horn.close()
        path_fill(cv, horn, GOLD_LT, 255, INKC, 3)
    fhead = skia.Path(); fhead.addOval(skia.Rect.MakeXYWH(ecx - er * .72, ecy - er * .55, er * 1.44, er * 1.35))
    path_fill(cv, fhead, GOLD, 255, INKC, 3)
    grin = skia.Path(); grin.moveTo(ecx - er * .45, ecy + er * .12); grin.quadTo(ecx, ecy + er * .62, ecx + er * .45, ecy + er * .12); grin.close()
    path_fill(cv, grin, (26, 44, 48), 255, INKC, 2.5)
    for sgn in (-1, 1):
        ellipse(cv, ecx + sgn * er * .3, ecy - er * .08, er * .14, er * .2, (26, 44, 48), 255, None)
    if show_title:
        draw_text(cv, "THE DEVIL'S", ELITE, w * .135, ecx, y0 + h * .60, GOLD_LT, 255, "center")
        draw_text(cv, "BIBLE", PLAY_XB, w * .225, ecx, y0 + h * .745, GOLD_LT, 255, "center")
        stroke(cv, [(ecx - w * .2, y0 + h * .78), (ecx + w * .2, y0 + h * .78)], GOLD, 4)
        draw_text(cv, "CODEX GIGAS", ELITE, w * .075, ecx, y0 + h * .85, GOLD, 230, "center")
    cv.restore()

# ---------------- MONK RIG ----------------
def monk_stand_state(x=540.0, base=FL, **kw):
    S = dict(x=x, base=base, hip=-268.0, hem=268.0, walk=0.0, bob=0.0, jump=0.0,
             sy=1.0, sx=1.0, lean=0.0, head_tilt=0.0, look_x=0.0, look_y=0.0, wide=.35,
             mouth='smile', eyes_closed=False, faint_rot=0.0, sweat=False)
    if 'sy' in kw and 'sx' not in kw:
        S['sy'] = kw['sy']; kw['sx'] = 1 + (1 - S['sy']) * .55
    S.update(kw)
    return S

def hands_local(S, R, L):
    """Convert local feet-relative hand offsets -> world targets."""
    ry = S['base'] + S['bob'] + S.get('jump', 0)
    return (S['x'] + R[0], ry + R[1]), (S['x'] + L[0], ry + L[1])

def draw_arm(cv, S_pt, H_pt, sleeve_w=34):
    ex, ey = eclipse(S_pt[0], S_pt[1], H_pt[0], H_pt[1], 152, 152, bend=+1 if H_pt[0] >= S_pt[0] else -1)
    if ey < min(S_pt[1], H_pt[1]) - 12 and S_pt[0] < H_pt[0]:
        ex, ey = eclipse(S_pt[0], S_pt[1], H_pt[0], H_pt[1], 152, 152, bend=-1)
    curve_stroke(cv, S_pt, (ex, ey), H_pt, ROBE, sleeve_w)
    fx = lerp(ex, H_pt[0], .55); fy = lerp(ey, H_pt[1], .55)
    curve_stroke(cv, (fx, fy), (lerp(ex, H_pt[0], .8), lerp(ey, H_pt[1], .8)), H_pt, SKIN, 19)
    circle(cv, H_pt[0], H_pt[1], 19, SKIN, 255, INKC, 4)
    circle(cv, H_pt[0] + (-10 if H_pt[0] > S_pt[0] else 10), H_pt[1] + 8, 9, SKIN, 255, INKC, 3)

def draw_head(cv, hc, tilt, S, t):
    cv.save(); cv.translate(hc[0], hc[1]); cv.rotate(tilt)
    SK = SKIN
    circle(cv, -62, 16, 16, SK, 255, INKC, 4); circle(cv, 64, 16, 16, SK, 255, INKC, 4)
    hood = skia.Path(); hood.moveTo(-88, 78); hood.quadTo(-104, -58, -34, -104)
    hood.quadTo(0, -132, 30, -108); hood.quadTo(102, -62, 90, 78); hood.quadTo(0, 108, -88, 78); hood.close()
    path_fill(cv, hood, HOOD, 255, INKC, 6)
    face = skia.Path(); face.addOval(skia.Rect.MakeXYWH(-58, -72, 124, 140))
    path_fill(cv, face, SK, 255, INKC, 5)
    sh = skia.Path(); sh.addOval(skia.Rect.MakeXYWH(-58, -72, 124, 84))
    cv.save(); cv.clipPath(face, skia.ClipOp.kIntersect, True)
    cv.drawPath(sh, P_fill((150, 110, 70), 90))
    circle(cv, -36, 30, 13, (233, 158, 126), 110, None); circle(cv, 40, 30, 13, (233, 158, 126), 110, None)
    cv.restore()
    wide = S['wide']; brow_ang = {'worry': -1, 'o': .4}.get(S['mouth'], 0)
    for sgn in (-1, 1):
        by = -44 - wide * 6
        if S['mouth'] == 'worry': pts = [(sgn * 8, by - 8), (sgn * 44, by + 6)]
        elif S['mouth'] == 'o': pts = [(sgn * 8, by + 2), (sgn * 44, by - 6)]
        else: pts = [(sgn * 8, by), (sgn * 44, by + 2)]
        stroke(cv, pts, INKC, 6)
    if S['eyes_closed']:
        for sgn in (-1, 1):
            ec = skia.Path(); ec.moveTo(sgn * 24 - 15, -12); ec.quadTo(sgn * 24, 2, sgn * 24 + 15, -12)
            p = P_fill(INKC); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(5); p.setStrokeCap(skia.Paint.kRound_Cap)
            cv.drawPath(ec, p)
    else:
        blink = (t % 2.7) < .11 and wide < .8 and S['mouth'] != 'o'
        for sgn in (-1, 1):
            ex_, ey_ = sgn * 24, -12
            ry = 3 if blink else lerp(15, 27, wide)
            ellipse(cv, ex_, ey_, 16, ry, (250, 248, 242), 255, INKC, 4)
            if not blink:
                px = ex_ + S['look_x'] * 8; py = ey_ + S['look_y'] * 8
                circle(cv, px, py, 7, INKC, 255, None)
                circle(cv, px + 2.5, py - 2.5, 2.2, (255, 255, 255), 255, None)
    nose = skia.Path(); nose.moveTo(4, 2); nose.quadTo(12, 16, 0, 20)
    p = P_fill(INKC); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(4); p.setStrokeCap(skia.Paint.kRound_Cap)
    cv.drawPath(nose, p)
    m = S['mouth']
    if m == 'flat':
        stroke(cv, [(-14, 46), (18, 46)], INKC, 5)
    elif m == 'smile':
        mp = skia.Path(); mp.moveTo(-20, 40); mp.quadTo(2, 58, 24, 40)
        p2 = P_fill(INKC); p2.setStyle(skia.Paint.kStroke_Style); p2.setStrokeWidth(5); p2.setStrokeCap(skia.Paint.kRound_Cap); cv.drawPath(mp, p2)
    elif m == 'o':
        ellipse(cv, 2, 48, 13, 16, (74, 38, 28), 255, INKC, 4)
        ellipse(cv, 2, 54, 7, 6, (196, 110, 110), 255, None)
    elif m == 'tongue':
        mp = skia.Path(); mp.moveTo(-18, 40); mp.quadTo(2, 56, 22, 40)
        p2 = P_fill(INKC); p2.setStyle(skia.Paint.kStroke_Style); p2.setStrokeWidth(5); p2.setStrokeCap(skia.Paint.kRound_Cap); cv.drawPath(mp, p2)
        tg = skia.Path(); tg.addRoundRect(skia.Rect.MakeXYWH(-6, 48, 18, 26), 8, 8)
        path_fill(cv, tg, (232, 140, 140), 255, INKC, 3)
        stroke(cv, [(3, 54), (3, 68)], (190, 100, 100), 3)
    elif m == 'worry':
        mp = skia.Path(); x0 = -22; mp.moveTo(x0, 48)
        for k in range(4):
            mp.quadTo(x0 + 7 + k * 12, 40 if k % 2 == 0 else 54, x0 + 14 + k * 12, 48)
        p2 = P_fill(INKC); p2.setStyle(skia.Paint.kStroke_Style); p2.setStrokeWidth(4.5); p2.setStrokeCap(skia.Paint.kRound_Cap); cv.drawPath(mp, p2)
    cv.restore()

def monk_root_y(S):
    return S['base'] + S.get('bob', 0) + S.get('jump', 0)

def monk_transform(cv, S):
    cv.translate(S['x'], monk_root_y(S)); cv.rotate(S.get('faint_rot', 0.0)); cv.scale(S['sx'], S['sy'])

def draw_monk_body(cv, S, t):
    """Robes/shoes in local coords (feet origin)."""
    hip_y = S['hip']; lean = S['lean']
    def TP(x, y):
        rx, ry = rot2(x, y, lean); return (rx, ry + hip_y)
    hem_y = hip_y + S['hem']
    sway = math.sin((S['x'] + 70) / 24.0) * 12 * S.get('walk', 0)
    if S.get('walk', 0) > .15:
        ph = (S['x'] + 70) / 24.0
        s1 = math.sin(ph) * 30 * S['walk']; s2 = math.sin(ph + math.pi) * 30 * S['walk']
        ellipse(cv, -44 + s1, -10 - max(0, math.sin(ph)) * 16 * S['walk'], 34, 15, (52, 38, 28), 255, INKC, 4)
        ellipse(cv, 44 + s2, -10 - max(0, math.sin(ph + math.pi)) * 16 * S['walk'], 34, 15, (52, 38, 28), 255, INKC, 4)
    else:
        ellipse(cv, -46, -10, 34, 15, (52, 38, 28), 255, INKC, 4)
        ellipse(cv, 46, -10, 34, 15, (52, 38, 28), 255, INKC, 4)
    robe = skia.Path()
    shL = TP(-84, -262); shR = TP(84, -262)
    waL = TP(-98, -110); waR = TP(98, -110)
    robe.moveTo(*shL); robe.quadTo(waL[0] - 14, waL[1] + 40, -128 + sway, hem_y)
    robe.lineTo(128 + sway, hem_y); robe.quadTo(waR[0] + 14, waR[1] + 40, *shR)
    robe.quadTo(0, -292 + hip_y, *shL); robe.close()
    path_fill(cv, robe, ROBE, 255, INKC, 6)
    shade = skia.Path(); shade.moveTo(*TP(10, -262)); shade.quadTo(waR[0] + 20, waR[1] + 60, 128 + sway, hem_y)
    shade.lineTo(40, hem_y); shade.quadTo(*TP(30, -120), *TP(10, -262)); shade.close()
    cv.drawPath(shade, P_fill(ROBE_SH, 110))
    bL = TP(-100, -128); bR = TP(100, -128)
    stroke(cv, [bL, (lerp(bL[0], bR[0], .5), lerp(bL[1], bR[1], .5) + 12), bR], GOLD, 9)
    tail_sway = math.sin(t * 6) * 8 * (0.4 + S.get('walk', 0))
    stroke(cv, [TP(16, -122), TP(26 + tail_sway, -84)], GOLD, 8)
    cL = TP(-52, -268); cR = TP(52, -268); cB = TP(0, -196)
    stroke(cv, [cL, cB, cR], ROBE_SH, 10)
    stroke(cv, [(-128 + sway, hem_y - 18), (128 + sway, hem_y - 18)], ROBE_SH, 4, 170)

def draw_monk_front(cv, S, t, handR, handL, quill_ang=None, quill_phase=0.0, sweat=False):
    """Arms + head in local coords; hand targets are WORLD."""
    ry = monk_root_y(S)
    LR = (handR[0] - S['x'], handR[1] - ry); LL = (handL[0] - S['x'], handL[1] - ry)
    hip_y = S['hip']; lean = S['lean']
    def TP(x, y):
        rx, ry2 = rot2(x, y, lean); return (rx, ry2 + hip_y)
    shR = TP(82, -250); shL = TP(-82, -250)
    draw_arm(cv, shL, LL, 32)
    hx, hy = rot2(0, -352, lean); head_c = (hx, hy + hip_y)
    rect(cv, head_c[0] - 20, head_c[1] + 52, 40, 44, SKIN, 255, INKC, 4)
    draw_head(cv, head_c, S['head_tilt'], S, t)
    draw_arm(cv, shR, LR, 36)
    if quill_ang is not None:
        draw_quill(cv, LR[0], LR[1], quill_ang + math.sin(t * 37) * 9 * quill_phase, s=1.15)
    if sweat or S.get('sweat'):
        cyc = (t * 1.3) % 1.0
        sx_ = head_c[0] + 70; sy_ = head_c[1] - 26 + cyc * 70
        drop = skia.Path(); drop.moveTo(sx_, sy_); drop.quadTo(sx_ + 9, sy_ + 14, sx_, sy_ + 20); drop.quadTo(sx_ - 9, sy_ + 14, sx_, sy_)
        path_fill(cv, drop, (150, 200, 235), int(230 * (1 - cyc * .55)), INKC, 2.5)

def draw_monk(cv, S, t, handR, handL, quill_ang=None, quill_phase=0.0, sweat=False):
    """Full monk in one go (no occlusion layers)."""
    cv.save(); monk_transform(cv, S)
    draw_monk_body(cv, S, t)
    draw_monk_front(cv, S, t, handR, handL, quill_ang, quill_phase, sweat)
    cv.restore()

# ---------------- DEVIL RIG ----------------
def draw_devil_at(cv, x, y, sc, t, look=(-.5, .1), wink=False, pose='rest', flip=1, bob=True,
                  head_tilt=None, eye_closed=False, wing=True, tilt_brows=0.0, body_lean=0.0):
    """Devil at feet (x,y), local height ~ 440. pose: rest | wave | shrug | crossed | point | open | rub"""
    if sc <= 0.02: return
    by = (math.sin(t * 2.4) * 5 if bob else 0.0)
    cv.save(); cv.translate(x, y + by); cv.scale(sc * flip, sc); cv.rotate(body_lean)
    # tail
    wag = math.sin(t * 7) * 16
    tail = skia.Path(); tail.moveTo(-52, -64); tail.quadTo(120, -30 + wag, 128, -96 + wag)
    p = P_fill(DEVIL_R); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(13); p.setStrokeCap(skia.Paint.kRound_Cap)
    cv.drawPath(tail, p)
    tip = skia.Path(); tip.moveTo(128, -118 + wag); tip.lineTo(104, -84 + wag); tip.lineTo(146, -78 + wag); tip.close()
    path_fill(cv, tip, DEVIL_R, 255, INKC, 4)
    # wings
    if wing:
        flap = math.sin(t * 14) * 14
        for sgn in (-1, 1):
            wg = skia.Path(); wg.moveTo(44 * sgn, -190)
            wg.quadTo(150 * sgn, -236 + flap, 176 * sgn, -168 + flap)
            wg.quadTo(120 * sgn, -150 + flap, 128 * sgn, -104 + flap)
            wg.quadTo(84 * sgn, -128, 52 * sgn, -120); wg.close()
            path_fill(cv, wg, DEVIL_SH, 255, INKC, 5)
    # body
    body = skia.Path(); body.moveTo(-72, 0); body.quadTo(-88, -150, -40, -216)
    body.quadTo(0, -252, 40, -216); body.quadTo(88, -150, 72, 0); body.close()
    path_fill(cv, body, DEVIL_R, 255, INKC, 6)
    belly = skia.Path(); belly.addOval(skia.Rect.MakeXYWH(-42, -150, 84, 138))
    path_fill(cv, belly, BELLY, 255, INKC, 4)
    # far arm behind body for crossed
    def arm(sgn, hx, hy, sleeve=21, claws=True, bend=-1):
        shx, shy = 58 * sgn, -196
        ex, ey = eclipse(shx, shy, hx, hy, 74, 74, bend=bend)
        curve_stroke(cv, (shx, shy), (ex, ey), (hx, hy), DEVIL_R, sleeve)
        if claws:
            base_ang = math.atan2(hy - ey, hx - ex)
            for fi in (-1, 0, 1):
                fa = base_ang + fi * .55
                x2, y2 = hx + math.cos(fa) * 30, hy + math.sin(fa) * 30 - 4
                curve_stroke(cv, (hx, hy), ((hx + x2) / 2, hy - 10), (x2, y2), DEVIL_R, 11)
    if pose == 'crossed':
        arm(-1, 58, -150, bend=1); arm(1, -58, -150, bend=-1)
    elif pose == 'shrug':
        sw = math.sin(t * 7) * 5
        arm(-1, -178, -262 + sw, bend=1); arm(1, 178, -262 + sw, bend=-1)
    elif pose == 'open':
        sw = math.sin(t * 8) * 6
        arm(-1, -170, -210 + sw, bend=1); arm(1, 170, -210 - sw, bend=-1)
    elif pose == 'rub':
        sw = math.sin(t * 16) * 8
        arm(-1, -34 + sw, -140, bend=1); arm(1, 34 - sw, -140, bend=-1)
    elif pose == 'point':
        arm(-1, -122, -128, bend=1); arm(1, 150, -84 + math.sin(t * 8) * 6, bend=-1)
    elif pose == 'wave':
        arm(-1, -122, -128, bend=1)
        arm(1, 128, -270 + math.sin(t * 9) * 18, bend=-1)
    else:
        arm(-1, -122, -128, bend=1); arm(1, 122, -128, bend=-1)
    # head group
    cv.save(); cv.translate(0, -262); cv.rotate((math.sin(t * 3.1) * 4) if head_tilt is None else head_tilt)
    for sgn in (-1, 1):
        horn = skia.Path(); horn.moveTo(34 * sgn, -44); horn.quadTo(84 * sgn, -78, 92 * sgn, -28)
        horn.quadTo(64 * sgn, -52, 40 * sgn, -34); horn.close()
        path_fill(cv, horn, (240, 230, 204), 255, INKC, 4)
    for sgn in (-1, 1):
        ear = skia.Path(); ear.moveTo(58 * sgn, -6); ear.lineTo(102 * sgn, -26); ear.lineTo(64 * sgn, 16); ear.close()
        path_fill(cv, ear, DEVIL_R, 255, INKC, 4)
    face = skia.Path(); face.addOval(skia.Rect.MakeXYWH(-62, -56, 124, 122))
    path_fill(cv, face, DEVIL_R, 255, INKC, 6)
    muz = skia.Path(); muz.addOval(skia.Rect.MakeXYWH(-40, 8, 80, 54))
    path_fill(cv, muz, BELLY, 255, None)
    # brows (raised for shrug)
    byo = -6 if pose == 'shrug' else 0
    for sgn in (-1, 1):
        if pose == 'shrug':
            stroke(cv, [(sgn * 42, -34 + byo), (sgn * 12, -36 + byo)], INKC, 6)
        else:
            stroke(cv, [(sgn * 40, -22), (sgn * 10, -30 + sgn * 3)], INKC, 6)
    if pose == 'shrug':
        for sgn in (-1, 1):
            stroke(cv, [(sgn * 10, -30 + byo), (sgn * 44, -22 + byo)], INKC, 6)
    # eyes
    for sgn in (-1, 1):
        ex_, ey_ = sgn * 26, -12
        if (wink and sgn < 0) or eye_closed:
            ec = skia.Path(); ec.moveTo(ex_ - 15, ey_); ec.quadTo(ex_, ey_ + 10, ex_ + 15, ey_)
            pp = P_fill(INKC); pp.setStyle(skia.Paint.kStroke_Style); pp.setStrokeWidth(5); pp.setStrokeCap(skia.Paint.kRound_Cap); cv.drawPath(ec, pp)
        else:
            ellipse(cv, ex_, ey_, 16, 19, (250, 248, 242), 255, INKC, 4)
            circle(cv, ex_ + look[0] * 10, ey_ + look[1] * 10, 6.5, INKC, 255, None)
            circle(cv, ex_ + look[0] * 10 + 2, ey_ + look[1] * 10 - 2, 2, (255, 255, 255), 255, None)
    circle(cv, -8, 16, 5, DEVIL_SH, 255, None); circle(cv, 10, 16, 5, DEVIL_SH, 255, None)
    # grin
    if pose == 'shrug':
        stroke(cv, [(-19, 40), (21, 40)], INKC, 5)
        stroke(cv, [(-13, 43), (-11, 50)], (250, 246, 238), 4)
        stroke(cv, [(11, 43), (13, 50)], (250, 246, 238), 4)
    else:
        grin_w = 44 + 6 * math.sin(t * 5.2)
        grin = skia.Path(); grin.moveTo(-grin_w, 24); grin.quadTo(0, 66, grin_w, 24); grin.quadTo(0, 40, -grin_w, 24); grin.close()
        path_fill(cv, grin, (250, 246, 238), 255, INKC, 4)
        for k in (-2, -1, 0, 1):
            stroke(cv, [(k * 20, 30), (k * 20 + (6 if k % 2 else -4), 48)], INKC, 3.5)
        ellipse(cv, 14, 52, 12, 7, (220, 120, 120), 220, None)
    cv.restore()
    cv.restore()

def puff_ring(cv, cx, cy, p, rmax=86, n=6, rgb=(232, 222, 198)):
    """Dust / smoke puff; p in 0..1."""
    if p <= 0 or p >= 1: return
    for k in range(n):
        ang = k * (2 * math.pi / n) + .4
        ox, oy = math.cos(ang) * 52 * p, math.sin(ang) * 18 * p - 12 * p
        circle(cv, cx + ox, cy + oy, (10 + rmax * .45) * p + 6, rgb, int(180 * (1 - p)), INKC, 2)

def burst_lines(cv, cx, cy, r0, r1, t, t0, dur=.28, n=10, rgb=GOLD_LT, wd=6, rot=0.0):
    p = (t - t0) / dur
    if p <= 0 or p >= 1: return
    a = int(255 * (1 - p))
    for i in range(n):
        aa = i * 2 * math.pi / n + rot
        curve_stroke(cv, (cx + math.cos(aa) * lerp(r0, r1, p * .6), cy + math.sin(aa) * lerp(r0, r1, p * .6)),
                     (cx + math.cos(aa) * lerp(r0, r1, p), cy + math.sin(aa) * lerp(r0, r1, p)),
                     (cx + math.cos(aa) * lerp(r0, r1, p * 1.1), cy + math.sin(aa) * lerp(r0, r1, p * 1.1)), rgb, wd, a)

def speed_lines(cv, x0, y0, x1, y1, n=5, spread=40, rgb=(220, 228, 240), a=180, wd=5):
    for i in range(n):
        off = (i - (n - 1) / 2) * spread / max(1, n - 1)
        px, py = - (y1 - y0), (x1 - x0); L = math.hypot(px, py) or 1; px /= L; py /= L
        curve_stroke(cv, (x0 + px * off, y0 + py * off), ((x0 + x1) / 2 + px * off, (y0 + y1) / 2 + py * off),
                     (x1 + px * off, y1 + py * off), rgb, wd, int(a * (1 - abs(i - (n - 1) / 2) / n)))
