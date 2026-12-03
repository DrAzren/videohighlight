"""Frame strip of one source clip from the review proxies: strip.py N T0 T1 STEP OUT.jpg"""
import sys, cv2, numpy as np
from pathlib import Path
W = Path(__file__).resolve().parent.parent / "work" / "nissa"
n, t0, t1, st, out = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
cap = cv2.VideoCapture(str(W / "proxy" / f"{n:03d}.mp4"))
tiles = []
t = t0
while t < t1 - 1e-6:
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, fr = cap.read()
    if not ok: break
    fr = cv2.resize(fr, (198, 352)); cv2.rectangle(fr, (0, 0), (110, 22), (0, 0, 0), -1)
    cv2.putText(fr, f"#{n} {t:.2f}", (3, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1); tiles.append(fr); t += st
cols = 9; rows = -(-len(tiles) // cols)
page = np.zeros((rows * 354, cols * 200, 3), np.uint8)
for i, tl in enumerate(tiles): page[(i // cols) * 354:(i // cols) * 354 + 352, (i % cols) * 200:(i % cols) * 200 + 198] = tl
cv2.imwrite(out, page, [cv2.IMWRITE_JPEG_QUALITY, 85]); print(out, page.shape)
