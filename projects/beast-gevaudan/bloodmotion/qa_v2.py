#!/usr/bin/env python3
"""Statistical QA for v1 vs v2 bloodmotion finals (frame-change rate, contrast, loudness)."""
import subprocess, sys, numpy as np

FF = "/data/user/0/ai.antigem/files/usr/bin/ffmpeg"


def luma_series(path, w=180, fps=4):
    h = -1
    cmd = [FF, "-v", "error", "-i", path, "-vf", "fps=%d,scale=%d:%d,format=gray" % (fps, w, h),
           "-f", "rawvideo", "-"]
    raw = subprocess.check_output(cmd)
    rows = w * ((len(raw) // w) // w)
    arr = np.frombuffer(raw[:rows * w], dtype=np.uint8).reshape(rows // w, -1, w)
    return arr


def report(label, path):
    a = luma_series(path)
    d = np.abs(np.diff(a.astype(np.float32), axis=0)).mean(axis=(1, 2))
    # longest run of near-static quarter-seconds
    mask = d < 0.6
    best = cur = 0
    for v in mask:
        cur = cur + 1 if v else 0
        best = max(best, cur)
    cap = a[:, int(a.shape[1] * 0.72):int(a.shape[1] * 0.90), :]
    print("%-14s frames=%4d  mean_diff=%5.2f  p95_diff=%5.2f  static_max=%.2fs  caption_luma=%.1f  caption_std=%.1f" %
          (label, len(a), d.mean(), np.percentile(d, 95), best / 4.0, cap.mean(), cap.std()))


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        label, path = arg.split("=", 1)
        report(label, path)
