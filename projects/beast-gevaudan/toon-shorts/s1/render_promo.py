#!/usr/bin/env python3
"""Frame renderer for a Rubber-Hose Toon video (1080x1920, 24 fps, DUR from promo_timings.py).

  python render_promo.py --stills 1.2 3.8 ...   -> stills/s_<t>.png (half-size previews)
  python render_promo.py --shot 3.8             -> stills/full_3.80.png (full 1080x1920)
  python render_promo.py --range 0 120          -> frames/f####.png (resume-safe, skips existing)
  python render_promo.py --full [--workers 4]   -> every frame / NFRAMES (resume-safe)
  python render_promo.py --sheet 0 42 1.0       -> qa/sheet_<t0>-<t1>.png contact sheet

Reads the beat sheet (promo_timings.py) + scenes (promo_scenes.py) + vertical kit
(promo_lib.py) from this folder. Run with: bash /sdcard/Download/Antigem/bin/antigem python render_promo.py ...
"""
import argparse, os, sys, time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import skia
import promo_lib as PL
import promo_scenes as SC
import promo_timings as TM
import camera_rig as CR
import karaoke_captions as KA

W, H, FPS = PL.W, PL.H, TM.FPS
FRAME_DIR = os.path.join(HERE, "frames")
STILL_DIR = os.path.join(HERE, "stills")
NF = TM.NFRAMES


def paint(cv, t):
    # V2 preset hooks (all optional): camera wrap, parallax foreground, page wipe,
    # story-payoff HUD (METER/SPLIT/TEASE) and karaoke captions from word_timings.json.
    # A plain V1 project (no TM.CAM / FOREGROUND / KARAOKE) renders exactly as before.
    cam = bool(CR.CAM)
    if cam:
        CR.camera_apply(cv, t)
    SC.scene_at(t)(cv, t)
    if cam:
        CR.whip_lines(cv, t)
        CR.camera_end(cv)
    if cam or getattr(TM, "FOREGROUND", False):
        cdx, cdy, _, _ = CR.camera_state(t)
        CR.foreground_layer(cv, t, cdx, cdy)
    if cam and getattr(TM, "PAGE_WIPE", True):
        CR.page_wipe(cv, t)
    CR.music_meter(cv, t)
    CR.myth_record_split(cv, t)
    CR.end_tease(cv, t)
    PL.edge_shades(cv, 170, 210)
    if t < TM.CUTS[6]:
        PL.header_bug(cv, t)
    if getattr(TM, "KARAOKE", False) and KA.available(toon_dir=HERE):
        KA.draw_auto(cv, t, TM.CAPTIONS, toon_dir=HERE)
    else:
        SC.draw_captions(cv, t, TM.CAPTIONS)
    # gentle fade in / out (frame 0 stays legible so layout QA never sees a blank hook)
    fin = 0.82 + 0.18 * PL.clamp01((t - 0.0) / 0.16)
    fout = PL.clamp01((TM.DUR - 0.02 - t) / 0.30)
    f = min(fin, fout)
    if f < 1.0:
        cv.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), PL.P_fill((4, 5, 9), int(255 * (1.0 - f))))


def render_image(fi):
    t = fi / FPS
    surface = skia.Surface(W, H)
    cv = surface.getCanvas()
    paint(cv, t)
    return surface.makeImageSnapshot()


def render_frame(fi):
    path = os.path.join(FRAME_DIR, "f%04d.png" % fi)
    render_image(fi).save(path, skia.kPNG)


def _worker(idxs):
    n = 0
    for fi in idxs:
        render_frame(fi)
        n += 1
    return n


def _preview(t, path, scale=0.5):
    img = render_image(int(round(t * FPS)))
    w, h = int(W * scale), int(H * scale)
    surf = skia.Surface(w, h)
    cv = surf.getCanvas()
    cv.drawImageRect(img, skia.Rect.MakeXYWH(0, 0, w, h),
                     skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
    surf.makeImageSnapshot().save(path, skia.kPNG)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", nargs="*", type=float)
    ap.add_argument("--shot", type=float)
    ap.add_argument("--range", nargs=2, type=int)
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--sheet", nargs=3, type=float)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    os.makedirs(FRAME_DIR, exist_ok=True)
    os.makedirs(STILL_DIR, exist_ok=True)

    if a.stills is not None:
        for t in a.stills:
            p = os.path.join(STILL_DIR, "s_%05.2f.png" % t)
            _preview(t, p)
            print("still", p, flush=True)
    if a.shot is not None:
        p = os.path.join(STILL_DIR, "full_%05.2f.png" % a.shot)
        render_image(int(round(a.shot * FPS))).save(p, skia.kPNG)
        print("shot", p, flush=True)
    if a.range is not None:
        i0, i1 = max(0, a.range[0]), min(NF, a.range[1])
        t0 = time.time()
        for fi in range(i0, i1):
            p = os.path.join(FRAME_DIR, "f%04d.png" % fi)
            if a.force or not os.path.exists(p):
                render_frame(fi)
            if (fi - i0) % 50 == 49:
                print("  frame %d/%d  %.1fs" % (fi + 1, i1, time.time() - t0), flush=True)
        print("range done", i0, i1, "%.1fs" % (time.time() - t0), flush=True)
    if a.full:
        todo = [fi for fi in range(NF) if a.force or not os.path.exists(os.path.join(FRAME_DIR, "f%04d.png" % fi))]
        print("rendering", len(todo), "of", NF, "frames with", a.workers, "workers", flush=True)
        t0 = time.time()
        if todo:
            # contiguous chunks keep PNG writes spread over workers
            k = max(1, a.workers)
            chunks = [todo[i::k] for i in range(k)]
            with Pool(k) as pool:
                done = 0
                for n in pool.imap_unordered(_worker, chunks):
                    done += n
                    print("  chunk done: %d/%d  %.1fs" % (done, len(todo), time.time() - t0), flush=True)
        print("all frames ready: %d  %.1fs" % (NF, time.time() - t0), flush=True)
    if a.sheet is not None:
        from PIL import Image, ImageDraw
        t0, t1, step = a.sheet
        tmp = os.path.join(STILL_DIR, "_sheet")
        os.makedirs(tmp, exist_ok=True)
        ts = []
        tt = t0
        while tt <= t1 + 1e-6:
            ts.append(round(tt, 3))
            tt += step
        cols = 6
        rows = (len(ts) + cols - 1) // cols
        cw, ch = 270, 480
        sheet = Image.new("RGB", (cols * cw, rows * (ch + 24)), (18, 18, 22))
        d = ImageDraw.Draw(sheet)
        for i, tt in enumerate(ts):
            p = os.path.join(tmp, "s_%06.3f.png" % tt)
            _preview(tt, p, 0.25)
            im = Image.open(p).convert("RGB").resize((cw, ch), Image.LANCZOS)
            x = (i % cols) * cw
            y = (i // cols) * (ch + 24)
            sheet.paste(im, (x, y + 24))
            d.text((x + 6, y + 5), "%.2f s" % tt, fill=(255, 228, 160))
        out = os.path.join(HERE, "qa", "sheet_%.1f-%.1f.png" % (t0, t1))
        os.makedirs(os.path.dirname(out), exist_ok=True)
        sheet.save(out)
        print("sheet", out, sheet.size, flush=True)


if __name__ == "__main__":
    main()
