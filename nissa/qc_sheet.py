"""Contact sheet of a rendered cut: one frame per shot (or every N seconds) for QC.
usage: qc_sheet.py VIDEO OUT_PREFIX [shots|step=SECONDS] [t0 t1]"""
import subprocess, sys
from pathlib import Path
import cv2, numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import timeline as TL
vid, prefix = sys.argv[1], sys.argv[2]
mode = sys.argv[3] if len(sys.argv) > 3 else "shots"
t0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0
t1 = float(sys.argv[5]) if len(sys.argv) > 5 else TL.TOTAL
if mode == "shots":
    times = sorted({round(s["t"] + min(0.45 * s["d"], s["d"] - 0.07), 3) for s in TL.SHOTS if t0 <= s["t"] < t1})
else:
    st = float(mode.split("=")[1]); times = list(np.arange(t0, t1, st))
cap = cv2.VideoCapture(vid)
TW, THh, COLS = 216, 384, 8
tiles = []
for t in times:
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(t * 30)))
    ok, fr = cap.read()
    if not ok: continue
    fr = cv2.resize(fr, (TW, THh), interpolation=cv2.INTER_AREA)
    cv2.rectangle(fr, (0, 0), (92, 24), (0, 0, 0), -1)
    cv2.putText(fr, f"{t:.2f}", (4, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
    tiles.append(fr)
per = COLS * 4
for p in range(0, len(tiles), per):
    grp = tiles[p:p + per]
    rows = -(-len(grp) // COLS)
    page = np.zeros((rows * (THh + 4), COLS * (TW + 4), 3), np.uint8)
    for i, tl in enumerate(grp):
        y, x = (i // COLS) * (THh + 4), (i % COLS) * (TW + 4)
        page[y:y + THh, x:x + TW] = tl
    out = f"{prefix}_{p // per + 1}.jpg"
    cv2.imwrite(out, page, [cv2.IMWRITE_JPEG_QUALITY, 85]); print(out, page.shape)
