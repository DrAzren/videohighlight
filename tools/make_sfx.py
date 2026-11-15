"""Synthesise a transition/motion-graphics SFX stem (whoosh, swish, pop, shimmer, riser, impact).

Usage: python3 make_sfx.py EVENTS.json OUT.wav
EVENTS.json: {"length": 45, "events": [[time, "whoosh", gain], ...]}
All sounds are generated here (filtered noise / sines), deterministic seed.
"""
import json
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 48000
rng = np.random.default_rng(21)
cfg = json.load(open(sys.argv[1]))
N = int(cfg["length"] * SR)
out = np.zeros((2, N))


def bp(x, lo, hi):
    return sosfilt(butter(2, [lo / (SR / 2), hi / (SR / 2)], "band", output="sos"), x)


def sweep_noise(dur, f0, f1, q=0.6):
    """Noise through a band-pass whose centre glides f0 -> f1 (blockwise)."""
    n = int(dur * SR)
    x = rng.uniform(-1, 1, n)
    y = np.zeros(n)
    blk = 512
    for i in range(0, n, blk):
        p = i / n
        fc = f0 * (f1 / f0) ** p
        lo, hi = max(40, fc * (1 - q / 2)), min(SR / 2 - 100, fc * (1 + q / 2))
        seg = x[max(0, i - 2048):i + blk]
        y[i:i + blk] = bp(seg, lo, hi)[-min(blk, n - i):]
    return y


def env(n, a, peak_at=None):
    t = np.linspace(0, 1, n)
    pk = peak_at if peak_at is not None else a
    return np.where(t < pk, (t / pk) ** 2, np.exp(-(t - pk) / max(1e-3, (1 - pk)) * 4))


def whoosh(dur=0.45):
    n = int(dur * SR)
    return sweep_noise(dur, 300, 3500) * env(n, 0.6, 0.55) * 1.4


def swish(dur=0.25):
    n = int(dur * SR)
    return sweep_noise(dur, 2000, 6000, 0.8) * env(n, 0.4, 0.35)


def pop(f=880):
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    fr = f * (1 + 0.6 * np.exp(-t * 60))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 38)


def shimmer(dur=0.9):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.zeros(n)
    for k, f in enumerate([1568, 1976, 2349, 2637, 3136]):
        on = k * 0.06
        s += np.where(t >= on, np.sin(2 * np.pi * f * (t - on)) * np.exp(-(t - on) * 5), 0)
    return s / 3


def riser(dur=1.3):
    n = int(dur * SR)
    p = np.linspace(0, 1, n)
    return sweep_noise(dur, 400, 8000, 0.5) * p ** 2.5 * 1.6


def impact():
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    boom = np.sin(2 * np.pi * np.cumsum(38 + 80 * np.exp(-t * 18)) / SR) * np.exp(-t * 4)
    air = bp(rng.uniform(-1, 1, n), 3000, 12000) * np.exp(-t * 6) * 0.35
    return boom + air


GEN = {"whoosh": whoosh, "swish": swish, "pop": pop, "pop_hi": lambda: pop(1320),
       "shimmer": shimmer, "riser": riser, "impact": impact}

for i, (t, kind, gain) in enumerate(cfg["events"]):
    s = GEN[kind]() * gain
    a = int(t * SR)
    if kind == "riser":                       # riser ends ON the given time
        a -= len(s)
    a = max(0, a)
    s = s[: N - a]
    pan = 0.25 * np.sin(i * 1.7)              # deterministic spread
    out[0, a:a + len(s)] += s * (1 - pan)
    out[1, a:a + len(s)] += s * (1 + pan)

out /= max(1e-9, np.abs(out).max())
out *= 0.7
wavfile.write(sys.argv[2], SR, (out.T * 32767).astype(np.int16))
print("wrote", sys.argv[2], len(cfg["events"]), "events")
