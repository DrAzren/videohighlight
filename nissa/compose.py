"""Compositor for the Klinik Nissa highlight film.

  python3 nissa/compose.py prep   [--draft]   cut + tone-map every shot of the EDL into work/nissa/cache
  python3 nissa/compose.py render [--draft]   build the picture (shots + grade + transitions + graphics)
  python3 nissa/compose.py mux    [--draft]   mix music + natural sound and write the master MP4
  python3 nissa/compose.py render T0 T1 OUT   render only T0..T1 seconds (used by render_parallel.sh, track.py)
  python3 nissa/compose.py stills DIR T [T..] single frames for quality control

--draft works from the 360x640 review proxies at 540x960 for quick checks.
"""
import hashlib
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import timeline as TL  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "work" / "nissa"
DRAFT = "--draft" in sys.argv
FPS = TL.FPS
W, H = (540, 960) if DRAFT else (TL.W, TL.H)
TAG = "draft" if DRAFT else "full"
CACHE = WORK / f"cache_{TAG}"
GFX = WORK / f"gfx_{TAG}"
OUT_SILENT = WORK / f"picture_{TAG}.mp4"
OUT_FINAL = ROOT / "output" / ("klinik_nissa_final_showdown_2026_draft.mp4" if DRAFT
                               else "klinik_nissa_final_showdown_2026_master.mp4")
MAN = {i["n"]: i for i in json.loads((WORK / "album" / "manifest.json").read_text())}
TONEMAP = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,"
           "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")

SHOTS = TL.SHOTS
FULL = [s for s in SHOTS if s["rect"] is None]


def prev_full(s):
    i = FULL.index(s)
    return FULL[i - 1] if i > 0 else None


def next_full(s):
    i = FULL.index(s)
    return FULL[i + 1] if i + 1 < len(FULL) else None


def src_len(s):
    """Seconds of source a shot needs (plus the tail a following dissolve borrows)."""
    play = s["freeze"][0] if s["freeze"] else s["d"]
    tail = 0.0
    if s["rect"] is None:
        n = next_full(s)
        if n and n["tr"] == "dissolve":
            tail = n["fade"]
    return (play + tail) * s["speed"] + 0.35


def shot_fps(s):
    if DRAFT:
        return 15
    # slow motion needs 60 fps: native where the phone shot it, frame-blended otherwise
    return 60 if (src_fps(s) > 45 or s["speed"] <= 0.75) else 30


def src_fps(s):
    num, den = MAN[s["src"][1]]["fps"].split("/")
    return float(num) / float(den)


def cache_path(s, ext="mp4"):
    key = f"{s['src']}|{s['tin']:.3f}|{src_len(s):.3f}|{shot_fps(s)}|{TAG}|v3"
    if ext == "wav" and s["alen"]:
        key += f"|a{s['alen']:.3f}"
    return CACHE / f"{s['src'][1]:03d}_{hashlib.md5(key.encode()).hexdigest()[:10]}.{ext}"


# ------------------------------------------------------------------------------------ prep
def prep():
    CACHE.mkdir(parents=True, exist_ok=True)
    jobs = []
    for s in SHOTS:
        if not s["src"] or s["src"][0] != "v":
            continue
        n = s["src"][1]
        it = MAN[n]
        out = cache_path(s)
        if not out.exists():
            if DRAFT:
                cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{s['tin']:.3f}", "-t", f"{src_len(s):.3f}",
                       "-i", str(WORK / "proxy" / f"{n:03d}.mp4"), "-vf", "fps=15", "-an",
                       "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-g", "15", str(out)]
            else:
                vf = f"fps={shot_fps(s)}"
                if shot_fps(s) == 60 and src_fps(s) <= 45:
                    vf = "minterpolate=fps=60:mi_mode=blend"
                if it.get("trc") == "arib-std-b67":
                    vf = TONEMAP + "," + vf
                else:
                    vf = "format=yuv420p," + vf
                cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{s['tin']:.3f}", "-t", f"{src_len(s):.3f}",
                       "-i", str(WORK / "media" / f"{n:03d}.mp4"), "-vf", vf, "-an",
                       "-c:v", "libx264", "-preset", "veryfast", "-crf", "11", "-g", "30", str(out)]
            jobs.append((cmd, out))
        if s["amp"] > 0:
            wav = cache_path(s, "wav")
            if not wav.exists():
                jobs.append((["ffmpeg", "-v", "error", "-y", "-ss", f"{s['tin']:.3f}", "-t", f"{(s['alen'] or s['d']) + 0.1:.3f}",
                              "-i", str(WORK / "media" / f"{n:03d}.mp4"), "-vn", "-ac", "2", "-ar", "48000",
                              "-c:a", "pcm_s16le", str(wav)], wav))
    print(f"{len(jobs)} prep jobs")
    from concurrent.futures import ThreadPoolExecutor

    def run(j):
        r = subprocess.run(j[0], capture_output=True, text=True)
        if r.returncode or not j[1].exists():
            print("FAILED", j[1].name, r.stderr[-400:])
        return j[1].name

    with ThreadPoolExecutor(1 if not DRAFT else 4) as ex:
        for k, name in enumerate(ex.map(run, jobs), 1):
            if k % 10 == 0 or k == len(jobs):
                print(f"  {k}/{len(jobs)}", flush=True)


# ------------------------------------------------------------------------------------ grading
def _lut(contrast=1.0, gamma=1.0, lift=(0, 0, 0), gain=(1, 1, 1), bright=0.0, toe=0.0):
    """Per-channel 8-bit LUT. Channels in RGB order for the arguments; returned in BGR."""
    x = np.linspace(0, 1, 256)
    out = []
    for c in range(3):
        y = x * gain[c] + lift[c] + bright
        y = np.clip(y, 0, 1) ** gamma
        y = 0.5 + (y - 0.5) * contrast                       # contrast around mid grey
        y = np.where(y < toe, toe * 0.5 + y * 0.5, y) if toe else y
        # soft shoulder so highlights roll off instead of clipping
        y = np.where(y > 0.85, 0.85 + (1 - np.exp(-(y - 0.85) / 0.15 * 1.4)) * 0.15 / 1.4 * 1.33, y)
        out.append(np.clip(y, 0, 1))
    return (np.stack(out[::-1], axis=-1) * 255).astype(np.uint8).reshape(256, 1, 3)


def _vig(strength, power=2.2):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W * 0.78)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
    m = 1 - strength * np.clip(r, 0, 1.4) ** power
    return np.repeat(np.clip(m, 0, 1)[:, :, None], 3, axis=2).astype(np.float32)


GRADES = {
    #          lut kwargs                                                           sat   vignette
    "punch": (dict(contrast=1.08, gamma=1.03, lift=(0, 0.003, 0.01), gain=(1.02, 1.0, 0.985)), 1.14, 0.12),
    "warm":  (dict(contrast=1.05, gamma=1.02, lift=(0.006, 0.003, 0), gain=(1.03, 1.005, 0.965)), 1.12, 0.10),
    "tense": (dict(contrast=1.14, gamma=1.08, lift=(0, 0.006, 0.018), gain=(0.98, 1.0, 1.03)), 0.85, 0.24),
    "open":  (dict(contrast=1.18, gamma=1.3, lift=(0, 0.008, 0.02), gain=(0.9, 0.97, 1.04)), 0.5, 0.45),
    "noir":  (dict(contrast=1.14, gamma=1.14, lift=(0.014, 0, 0.022), gain=(1.0, 0.96, 1.0)), 0.62, 0.34),
    "pool":  (dict(contrast=1.12, gamma=1.16, lift=(0, 0.004, 0.02), gain=(0.95, 0.98, 1.05)), 0.85, 0.36),
    "poolwarm": (dict(contrast=1.08, gamma=1.04, lift=(0.004, 0.003, 0.006), gain=(1.02, 1.0, 0.99)), 1.1, 0.2),
    "night": (dict(contrast=1.12, gamma=1.45, lift=(0, 0.004, 0.02), gain=(0.82, 0.93, 1.08)), 0.7, 0.5),
    "gold":  (dict(contrast=1.04, gamma=1.02, lift=(0.014, 0.008, 0), gain=(1.04, 1.01, 0.94)), 1.08, 0.16),
}
_G = {}


def grade(img, name):
    if name not in _G:
        kw, sat, vg = GRADES[name]
        _G[name] = (_lut(**kw), sat, _vig(vg))
    lut, sat, vg = _G[name]
    img = cv2.LUT(img, lut)
    if abs(sat - 1) > 1e-3:
        g = cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        img = cv2.addWeighted(img, sat, g, 1 - sat, 0)
    img = cv2.multiply(img, vg, dtype=cv2.CV_8U)
    if name == "gold":                                    # gentle highlight bloom
        small = cv2.resize(img, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
        small = cv2.GaussianBlur(small, (0, 0), 4)
        glow = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
        img = cv2.addWeighted(img, 1.0, glow, 0.10, -5)
    return img


# ------------------------------------------------------------------------------------ sources
class Reader:
    """Sequential frame reader over a prepared shot clip (or a still)."""

    def __init__(self, s):
        self.s = s
        self.kind = s["src"][0]
        if self.kind == "v":
            self.fps = shot_fps(s)
            self.cap = cv2.VideoCapture(str(cache_path(s)))
            self.idx = -1
            self.frame = None
        else:
            img = cv2.imread(str(WORK / "media" / f"{s['src'][1]:03d}.jpg"))
            # 2x the canvas is plenty for any zoom used
            k = max(W * 1.6 / img.shape[1], H * 1.6 / img.shape[0])
            if k < 1:
                img = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
            self.frame = img
            self.card = None

    def get(self, st):
        """Frame at `st` seconds after the shot's in-point."""
        if self.kind == "p":
            return self.frame
        want = max(0, int(round(st * self.fps)))
        while self.idx < want:
            ok, fr = self.cap.read()
            if not ok:
                break
            self.idx += 1
            self.frame = fr
        return self.frame


def ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def fit(img, rw, rh, zoom, focus, dx=0.0, dy=0.0, interp=cv2.INTER_CUBIC):
    """Cover-fit img into rw x rh at `zoom`, keeping `focus` as central as the frame allows."""
    h, w = img.shape[:2]
    sc = max(rw / w, rh / h) * zoom
    vw, vh = rw / sc, rh / sc
    cx = min(max(focus[0] * w, vw / 2), w - vw / 2)
    cy = min(max(focus[1] * h, vh / 2), h - vh / 2)
    M = np.float32([[sc, 0, rw / 2 - sc * cx + dx], [0, sc, rh / 2 - sc * cy + dy]])
    if sc < 0.7:
        interp = cv2.INTER_AREA
    return cv2.warpAffine(img, M, (rw, rh), flags=interp, borderMode=cv2.BORDER_REFLECT_101)


def make_card(rd, s, k, n):
    """Photo as a framed print over its own blurred, darkened backdrop."""
    img = rd.frame
    if rd.card is None:
        bg = fit(img, W, H, 1.25, (0.5, 0.5), interp=cv2.INTER_LINEAR)
        bg = cv2.resize(bg, (W // 6, H // 6), interpolation=cv2.INTER_AREA)
        bg = cv2.GaussianBlur(bg, (0, 0), 7)
        bg = cv2.resize(bg, (W, H), interpolation=cv2.INTER_LINEAR)
        bg = cv2.convertScaleAbs(bg, alpha=0.5, beta=0)
        big = s["d"] > 2
        cw = int(W * (0.9 if big else 0.8))
        ch = int(cw * img.shape[0] / img.shape[1])
        b = max(6, int(W * 0.016))
        ph = cv2.resize(img, (cw, ch), interpolation=cv2.INTER_AREA)
        ph = grade_nov(ph, s["grade"])
        card = np.full((ch + 2 * b, cw + 2 * b, 3), 250, np.uint8)
        card[b:b + ch, b:b + cw] = ph
        rd.card = (bg, card, big)
    bg, card, big = rd.card
    idx = SHOTS.index(s)
    rot = 0.0 if big else (2.6 if idx % 2 else -2.6)
    t = k / max(n - 1, 1)
    sc = (1.14 - 0.14 * ease_out(k / 5)) * (1 + 0.035 * t)
    ch_, cw_ = card.shape[:2]
    cx, cy = W / 2, H * (0.47 if big else 0.46)
    M = cv2.getRotationMatrix2D((cw_ / 2, ch_ / 2), rot, sc)
    M[0, 2] += cx - cw_ / 2
    M[1, 2] += cy - ch_ / 2
    out = bg.copy()
    # soft drop shadow
    sh = np.zeros((H, W), np.uint8)
    Ms = M.copy()
    Ms[1, 2] += H * 0.012
    cv2.warpAffine(np.full((ch_, cw_), 255, np.uint8), Ms, (W, H), dst=sh, flags=cv2.INTER_LINEAR)
    sh = cv2.GaussianBlur(cv2.resize(sh, (W // 4, H // 4)), (0, 0), 6)
    sh = cv2.resize(sh, (W, H)).astype(np.float32) / 255 * 0.55
    out = (out * (1 - sh[:, :, None])).astype(np.uint8)
    mask = cv2.warpAffine(np.full((ch_, cw_), 255, np.uint8), M, (W, H), flags=cv2.INTER_LINEAR)
    fg = cv2.warpAffine(card, M, (W, H), flags=cv2.INTER_CUBIC)
    a = (mask.astype(np.float32) / 255)[:, :, None]
    return (out * (1 - a) + fg * a).astype(np.uint8)


def grade_nov(img, name):
    """Grade without the (canvas-sized) vignette - for stills of arbitrary size."""
    kw, sat, _ = GRADES[name]
    img = cv2.LUT(img, _lut(**kw))
    g = cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    return cv2.addWeighted(img, sat, g, 1 - sat, 0)


RNG = np.random.default_rng(7)
_GRAIN = None


def grain(img, amt, f):
    global _GRAIN
    if _GRAIN is None:
        _GRAIN = [cv2.resize(RNG.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (W, H)) for _ in range(6)]
    n = (_GRAIN[f % 6] * amt)[:, :, None]
    return np.clip(img.astype(np.float32) + n, 0, 255).astype(np.uint8)


def hblur(img, k):
    k = int(k) | 1
    return cv2.blur(img, (k, 1)) if k > 1 else img


def glitch(img, k, f):
    r = np.random.default_rng(f * 31 + 5)
    out = img.copy()
    sh = int(W * 0.025 * (1 - k / 6))
    if sh:
        out[:, :, 2] = np.roll(img[:, :, 2], sh, axis=1)
        out[:, :, 0] = np.roll(img[:, :, 0], -sh, axis=1)
    for _ in range(2):
        y0 = int(r.integers(0, H - 40))
        hh = int(r.integers(H // 90, H // 40))
        out[y0:y0 + hh] = np.roll(out[y0:y0 + hh], int(r.integers(-W // 16, W // 16)), axis=1)
    return out


_LEAK = {}


def light_leak(img, T, colour, amt):
    """Slow additive light streak (two drifting soft blobs)."""
    lw, lh = W // 12, H // 12
    yy, xx = np.mgrid[0:lh, 0:lw].astype(np.float32)
    acc = np.zeros((lh, lw), np.float32)
    for i, (sx, sy, r) in enumerate([(0.9, 0.23, 0.55), (-0.7, 0.31, 0.42)]):
        cx = (0.5 + 0.55 * math.sin(T * sx + i * 2.1)) * lw
        cy = (0.5 + 0.5 * math.sin(T * sy + i * 1.3 + 0.7)) * lh
        acc += np.exp(-(((xx - cx) / (lw * r)) ** 2 + ((yy - cy) / (lh * r * 0.5)) ** 2))
    acc = cv2.resize(np.clip(acc, 0, 1) * amt, (W, H), interpolation=cv2.INTER_LINEAR)
    add = (acc[:, :, None] * np.float32(colour)).astype(np.uint8)
    return cv2.add(img, add)


# ------------------------------------------------------------------------------------ render
def render_shot(s, T, f, readers):
    """One shot's full-canvas (or rect) picture at timeline time T, before transitions."""
    tau = T - s["t"]
    n = int(round(s["d"] * FPS))
    k = int(round(tau * FPS))
    rw, rh = W, H
    if s["rect"]:
        rw, rh = int(round(s["rect"][2] * W)), int(round(s["rect"][3] * H))
    if s["src"] is None:
        return np.zeros((rh, rw, 3), np.uint8)
    rd = readers.get(id(s))
    if rd is None:
        rd = readers[id(s)] = Reader(s)
    if s["card"]:
        return make_card(rd, s, k, n)
    play = min(tau, s["freeze"][0]) if s["freeze"] else tau
    fr = rd.get(play * s["speed"])
    if fr is None:
        return np.zeros((rh, rw, 3), np.uint8)
    u = min(max(tau / s["d"], 0), 1.15)
    z = s["z"][0] + (s["z"][1] - s["z"][0]) * u
    dx = 0.0
    frozen = s["freeze"] and tau >= s["freeze"][0]
    if frozen:
        z *= 1.0 + 0.05 * ease_out((tau - s["freeze"][0]) / 0.25)
    # transition geometry
    nx = next_full(s) if s["rect"] is None else None
    left = n - k                                             # frames until this shot ends
    blur = 0
    if s["tr"] == "whip" and k < 5:
        e = ease_out(k / 5)
        dx += rw * 0.7 * (1 - e)
        blur = int(rw * 0.22 * (1 - e))
    if s["tr"] == "zoom" and k < 6:
        z *= 1.5 - 0.5 * ease_out(k / 6)
    if s["rect"] and k < 6:                                  # split panels slide in from alternating sides
        sign = 1 if SHOTS.index(s) % 2 else -1
        dx += sign * rw * (1 - ease_out(k / 6))
    if nx and left <= 3:
        if nx["tr"] == "whip":
            e = (4 - left) / 4
            dx -= rw * 0.55 * e * e
            blur = int(rw * 0.2 * e)
        if nx["tr"] == "zoom":
            z *= 1 + 0.35 * ((4 - left) / 4) ** 2
    img = fit(fr, rw, rh, z, s["focus"], dx=dx)
    if blur:
        img = hblur(img, blur)
    if s["rect"]:
        img = grade_nov(img, s["grade"])
    else:
        img = grade(img, s["grade"])
    if frozen:                                               # freeze-frame highlight: cool, a touch desaturated
        g = cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        img = cv2.addWeighted(img, 0.55, g, 0.45, 4)
        kf = int(round((tau - s["freeze"][0]) * FPS))
        if kf < 4:
            a = [0.9, 0.6, 0.3, 0.12][kf]
            img = cv2.addWeighted(img, 1 - a, np.full_like(img, 255), a, 0)
    if s["tr"] == "glitch" and k < 4:
        img = glitch(img, k * 1.5, f)
    if s["tr"] == "flash" and k < 5:
        a = [0.92, 0.66, 0.4, 0.2, 0.08][k]
        img = cv2.addWeighted(img, 1 - a, np.full_like(img, 255), a, 0)
    if s["grade"] in ("night", "open", "noir", "pool"):
        img = grain(img, 5.0 if s["grade"] != "noir" else 3.0, f) if not s["rect"] else img
    return img


def load_gfx(f):
    p = GFX / f"f_{f:05d}.png"
    if not p.exists():
        return None
    return cv2.imread(str(p), cv2.IMREAD_UNCHANGED)


def over(img, ov):
    if ov is None:
        return img
    if ov.shape[:2] != (H, W):
        ov = cv2.resize(ov, (W, H), interpolation=cv2.INTER_AREA)
    a = ov[:, :, 3:4].astype(np.float32) / 255.0
    if not a.any():
        return img
    return (img.astype(np.float32) * (1 - a) + ov[:, :, :3].astype(np.float32) * a).astype(np.uint8)


def render(f0=0, f1=None, out=None):
    TL.check()
    f1 = f1 or int(TL.TOTAL * FPS)
    out = out or OUT_SILENT
    enc = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high",
           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
    enc += ["-preset", "veryfast", "-crf", "22"] if DRAFT else ["-preset", "slow", "-crf", "15", "-g", "60"]
    enc += [str(out)]
    pipe = subprocess.Popen(enc, stdin=subprocess.PIPE)
    readers = {}
    for f in range(f0, f1):
        T = f / FPS
        canvas = np.zeros((H, W, 3), np.uint8)
        act = [s for s in SHOTS if s["t"] - 1e-9 <= T < s["t"] + s["d"] - 1e-9]
        for s in act:
            img = render_shot(s, T, f, readers)
            tau = T - s["t"]
            if s["rect"]:
                x0, y0 = int(round(s["rect"][0] * W)), int(round(s["rect"][1] * H))
                canvas[y0:y0 + img.shape[0], x0:x0 + img.shape[1]] = img
                continue
            if s["tr"] == "dip" and tau < s["fade"]:
                img = cv2.convertScaleAbs(img, alpha=ease_out(tau / s["fade"]) ** 0.7)
            elif s["tr"] == "dissolve" and tau < s["fade"]:
                p = prev_full(s)
                a = tau / s["fade"]
                a = a * a * (3 - 2 * a)
                base = render_shot(p, T, f, readers) if p else np.zeros_like(img)
                img = cv2.addWeighted(base, 1 - a, img, a, 0)
            canvas = img
        # drop readers that are finished
        for s in SHOTS:
            if id(s) in readers and T > s["t"] + s["d"] + 1.0:
                rd = readers.pop(id(s))
                if rd.kind == "v":
                    rd.cap.release()
        c = TL.CH
        if 6 <= T < 9.2:
            canvas = light_leak(canvas, T, (40, 130, 235), 0.5)          # gold over the title
        elif c["family"] <= T < c["endcard"]:
            canvas = light_leak(canvas, T, (60, 150, 255), 0.26)
        elif c["beyond"] <= T < c["family"]:
            canvas = light_leak(canvas, T, (70, 160, 250), 0.14)
        canvas = over(canvas, load_gfx(f))
        if T > TL.TOTAL - 0.8:                                           # final fade to black
            canvas = cv2.convertScaleAbs(canvas, alpha=max(0.0, (TL.TOTAL - 0.1 - T) / 0.7))
        pipe.stdin.write(canvas.tobytes())
        if f % 300 == 0:
            print(f"  frame {f}/{f1}", flush=True)
    pipe.stdin.close()
    pipe.wait()
    print("wrote", out)


# ------------------------------------------------------------------------------------ audio + mux
def stills(outdir, times):
    """Render single frames (with graphics, if rendered) for quality control."""
    Path(outdir).mkdir(parents=True, exist_ok=True)
    for T in times:
        f = int(round(T * FPS))
        tmp = Path(outdir) / f"_t{T:07.2f}.mp4"
        render(f, f + 1, tmp)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-frames:v", "1", "-q:v", "3",
                        str(Path(outdir) / f"t{T:07.2f}.jpg")], check=True)
        tmp.unlink()


def mux():
    from scipy.io import wavfile
    sr = 48000
    n = int(TL.TOTAL * sr)
    sr_m, music = wavfile.read(WORK / "music.wav")
    assert sr_m == sr, sr_m
    music = music.astype(np.float32) / 32768.0
    if music.ndim == 1:
        music = np.stack([music, music], axis=1)
    music = np.pad(music, ((0, max(0, n - len(music))), (0, 0)))[:n]
    nat = np.zeros((n, 2), np.float32)
    duck = np.ones(n, np.float32)
    from scipy.signal import butter, sosfilt
    hp_sos = butter(2, 110, "hp", fs=sr, output="sos")
    for s in SHOTS:
        if s["amp"] <= 0 or not s["src"] or s["src"][0] != "v":
            continue
        p = cache_path(s, "wav")
        if not p.exists():
            print("missing nat sound", p.name)
            continue
        _, x = wavfile.read(p)
        x = x.astype(np.float32) / 32768.0
        m = int((s["alen"] or s["d"]) * sr)
        x = sosfilt(hp_sos, x[:m], axis=0).astype(np.float32)     # no wind rumble / handling noise
        if s["comp"] > 0:                                         # lift quiet speech towards the loud moments
            e = np.sqrt(np.convolve((x ** 2).mean(axis=1), np.ones(2400, np.float32) / 2400, mode="same")) + 1e-4
            x = x * np.clip((np.percentile(e, 95) / e) ** s["comp"], 1.0, 10.0)[:, None]
        # level each clip to a common RMS so quiet phones and loud cheers sit together
        rms = float(np.sqrt((x ** 2).mean()) + 1e-6)
        x = x * min(0.11 / rms, 6.0) * s["amp"]
        fade = int(0.06 * sr)
        env = np.ones(len(x), np.float32)
        env[:fade] = np.linspace(0, 1, fade)
        tail = max(fade, min(len(x) - int(s["d"] * sr), int(0.8 * sr)))   # sound running on past the cut: longer fade-out
        env[-tail:] = np.linspace(1, 0, tail)
        a = int(s["t"] * sr)
        nat[a:a + len(x)] += x * env[:, None]
        d = 1 - (s["duck"] if s["duck"] is not None else 0.3 * min(s["amp"], 1.0))
        duck[a:a + len(x)] = np.minimum(duck[a:a + len(x)], d)
    # smooth the ducking curve (120 ms)
    k = int(0.12 * sr)
    duck = np.convolve(duck, np.ones(k, np.float32) / k, mode="same")
    mix = music * duck[:, None] + nat
    mix = np.tanh(mix * 1.05) / 1.05
    tmp = WORK / f"mix_{TAG}.wav"
    wavfile.write(tmp, sr, (np.clip(mix, -1, 1) * 32767).astype(np.int16))
    OUT_FINAL.parent.mkdir(exist_ok=True)
    # two-pass loudness normalisation to -14 LUFS (social platforms' reference level)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(tmp), "-af",
                        "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    js = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
          f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:"
          f"linear=true,afade=t=out:st={TL.TOTAL - 1.2}:d=1.2")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(OUT_SILENT), "-i", str(tmp), "-af", af,
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart",
                    "-t", f"{TL.TOTAL}", str(OUT_FINAL)], check=True)
    print("wrote", OUT_FINAL)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "prep":
        prep()
    elif cmd == "render":
        a = [x for x in sys.argv[2:] if not x.startswith("--")]
        render(*(int(float(a[0]) * FPS), int(float(a[1]) * FPS), a[2]) if len(a) >= 3 else ())
    elif cmd == "stills":                      # stills OUT_DIR T [T ...]  -> one JPG per time, for QC
        a = [x for x in sys.argv[2:] if not x.startswith("--")]
        stills(a[0], [float(x) for x in a[1:]])
    elif cmd == "mux":
        mux()
