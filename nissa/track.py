"""Motion-tracks the closed fist in the 'Who's bluffing?' split screen (84.75-86 s) so the
question-mark ring in the title graphics can follow it.

Renders that stretch of the picture without graphics, follows the fist with Lucas-Kanade optical
flow (median of the feature motion inside a box), and writes work/nissa/track.json for
nissa/gfx/render.js.   usage: python3 nissa/track.py
"""
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "work/nissa"
T0, T1, FPS = 84.75, 86.0, 30
SEED_T, SEED = 85.5, (345.0, 460.0)          # where the fist is (1080x1920 px) at SEED_T
BOX = 95


def main():
    tmp = WORK / "_track.mp4"
    gfx, hold = WORK / "gfx_full", WORK / "_gfx_hold"
    if gfx.exists():                           # track the clean picture, not the overlays
        gfx.rename(hold)
    try:
        subprocess.run([sys.executable, str(ROOT / "nissa/compose.py"), "render", str(T0), str(T1), str(tmp)], check=True)
    finally:
        if hold.exists():
            hold.rename(gfx)
    cap = cv2.VideoCapture(str(tmp))
    frames = []
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        frames.append(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY))
    cap.release()
    tmp.unlink()
    n, k0 = len(frames), int(round((SEED_T - T0) * FPS))
    pts = [None] * n
    pts[k0] = SEED

    def run(order):
        c = np.array(SEED, np.float32)
        for a, b in order:
            x0, y0 = int(c[0] - BOX), int(c[1] - BOX)
            mask = np.zeros_like(frames[a])
            mask[max(0, y0):y0 + 2 * BOX, max(0, x0):x0 + 2 * BOX] = 255
            p = cv2.goodFeaturesToTrack(frames[a], 60, 0.01, 6, mask=mask)
            if p is not None:
                q, st, _ = cv2.calcOpticalFlowPyrLK(frames[a], frames[b], p, None, winSize=(31, 31), maxLevel=3)
                good = st.ravel() == 1
                if good.sum() >= 4:
                    c = c + np.median((q - p)[good].reshape(-1, 2), axis=0)
            pts[b] = (float(c[0]), float(c[1]))

    run([(k, k + 1) for k in range(k0, n - 1)])
    run([(k, k - 1) for k in range(k0, 0, -1)])
    arr = np.array(pts, np.float32)
    ker = np.array([1, 2, 3, 2, 1], np.float32) / 9         # light smoothing against jitter
    for j in range(2):
        arr[:, j] = np.convolve(np.pad(arr[:, j], 2, mode="edge"), ker, mode="valid")
    out = {"f0": int(round(T0 * FPS)), "pts": [[round(float(x), 1), round(float(y), 1)] for x, y in arr]}
    (WORK / "track.json").write_text(json.dumps(out))
    print("tracked", n, "frames;", out["pts"][0], "->", out["pts"][-1])
    # contact strip to eyeball the track
    strip = []
    for k in range(0, n, 6):
        im = cv2.cvtColor(frames[k], cv2.COLOR_GRAY2BGR)
        cv2.circle(im, (int(arr[k, 0]), int(arr[k, 1])), 95, (0, 0, 255), 6)
        strip.append(cv2.resize(im[:960], (360, 320)))
    (WORK / "qc").mkdir(exist_ok=True)
    cv2.imwrite(str(WORK / "qc/track.jpg"), np.hstack(strip))


if __name__ == "__main__":
    main()
