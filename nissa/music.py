"""Original soundtrack + sound design for KLINIK NISSA - THE FINAL SHOWDOWN 2026.

Everything is synthesised here from scratch (numpy/scipy) - no samples, no third-party
recordings - so the music is original and free to publish on any platform.

120 BPM, 1 bar = 2 s, sections follow nissa/timeline.py:
  0   opening     heartbeat, dark drone, riser, title impact at 6 s
  12  the team    electro-pop groove (Dm Bb F C), count-in 3-2-1
  26  blackout    ticking clock, string ostinato, release into D major at 40 s
  44  nemesis     full beat; three trials, each a step higher (Dm, Em, F#m)
  76  betrayal    sneaky pizzicato + snaps, dead stop at 86 s, "ta-da" at 88 s
  92  nightfall   drone, music box, distant howl
  104 beyond      funky feel-good groove in D major
  126 family      warm piano + strings, final chord under the end card

usage: python3 nissa/music.py [OUT.wav]
"""
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt

sys.path.insert(0, str(Path(__file__).parent))
import timeline as TL  # noqa: E402

SR = 48000
BEAT, BAR = 0.5, 2.0
TOTAL = TL.TOTAL
N = int((TOTAL + 2) * SR)
rng = np.random.default_rng(11)
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "work/nissa/music.wav"


# ----------------------------------------------------------------------------- dsp helpers
def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def lp(x, fc, o=2):
    return sosfilt(butter(o, min(fc, SR * 0.45) / (SR / 2), "low", output="sos"), x, axis=0)


def hp(x, fc, o=2):
    return sosfilt(butter(o, fc / (SR / 2), "high", output="sos"), x, axis=0)


def bp(x, lo, hi, o=2):
    return sosfilt(butter(o, [lo / (SR / 2), min(hi, SR * 0.45) / (SR / 2)], "band", output="sos"), x, axis=0)


def env(n, a=0.005, r=0.03):
    e = np.ones(n)
    an, rn = max(1, int(a * SR)), max(1, min(n, int(r * SR)))
    e[:an] = np.linspace(0, 1, an)
    e[-rn:] *= np.linspace(1, 0, rn)
    return e


def dec(n, tau):
    return np.exp(-np.arange(n) / (tau * SR))


def tt(n):
    return np.arange(n) / SR


def saw(f, n, det=(-7, 0, 7)):
    t = tt(n)
    out = np.zeros(n)
    for c in det:
        out += 2 * ((t * f * 2 ** (c / 1200) + rng.random()) % 1) - 1
    return out / len(det)


def sq(f, n, pw=0.5):
    return np.where((tt(n) * f + rng.random()) % 1 < pw, 1.0, -1.0)


def noise(n):
    return rng.normal(0, 0.5, n)


OFF = 0.0                                              # time offset applied to everything written to a bus


class Bus:
    def __init__(self):
        self.b = np.zeros((N, 2), np.float32)

    def add(self, sig, t, gain=1.0, pan=0.0):
        i = int(round((t + OFF) * SR))
        if i >= N or i < 0:
            return
        sig = sig[: N - i]
        if sig.ndim == 1:
            l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
            self.b[i:i + len(sig), 0] += sig * gain * l * 1.414
            self.b[i:i + len(sig), 1] += sig * gain * r * 1.414
        else:
            self.b[i:i + len(sig)] += sig * gain


def reverb(x, decay=2.0, bright=5000, pre=0.015, seed=1):
    r = np.random.default_rng(seed)
    n = int(decay * 1.6 * SR)
    out = np.zeros_like(x)
    for ch in range(2):
        ir = r.normal(0, 1, n) * np.exp(-np.arange(n) / (decay / 6.9 * SR))
        ir = lp(hp(ir, 180), bright)
        ir = np.concatenate([np.zeros(int(pre * SR)), ir])
        ir /= np.sqrt((ir ** 2).sum())
        out[:, ch] = fftconvolve(x[:, ch], ir)[: len(x)]
    return out


# ----------------------------------------------------------------------------- instruments
_cache = {}


def cached(fn):
    def w(*a):
        k = (fn.__name__,) + a
        if k not in _cache:
            _cache[k] = fn(*a)
        return _cache[k]
    return w


@cached
def kick(hard=1.0):
    n = int(0.45 * SR)
    t = tt(n)
    f = 46 + 120 * np.exp(-t / 0.032)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.17)
    click = hp(noise(n), 2500) * np.exp(-t / 0.004) * 0.5
    return np.tanh((body + click) * 1.7 * hard) * 0.9 * env(n, 0.001, 0.05)


@cached
def snare():
    n = int(0.3 * SR)
    t = tt(n)
    tone = (np.sin(2 * np.pi * 190 * t) + 0.6 * np.sin(2 * np.pi * 335 * t)) * np.exp(-t / 0.06)
    nz = bp(noise(n), 1100, 9000) * np.exp(-t / 0.085) * 1.6
    return np.tanh(tone * 0.6 + nz) * 0.7


@cached
def clap():
    n = int(0.35 * SR)
    nz = bp(noise(n), 900, 3800)
    e = np.zeros(n)
    for d in (0, 0.011, 0.023):
        i = int(d * SR)
        e[i:] += np.exp(-np.arange(n - i) / (0.008 * SR)) * 0.7
    i = int(0.03 * SR)
    e[i:] += np.exp(-np.arange(n - i) / (0.075 * SR))
    return nz * e * 1.3


@cached
def hat(open_=0):
    n = int((0.3 if open_ else 0.07) * SR)
    return hp(noise(n), 7500, 4) * dec(n, 0.085 if open_ else 0.018) * env(n, 0.001, 0.01)


@cached
def shaker():
    n = int(0.11 * SR)
    e = np.sin(np.linspace(0, np.pi, n)) ** 2
    return bp(noise(n), 4500, 10000) * e


@cached
def snap():
    n = int(0.16 * SR)
    t = tt(n)
    x = bp(noise(n), 1700, 3600, 3) * (np.exp(-t / 0.006) + 0.5 * np.exp(-np.maximum(t - 0.012, 0) / 0.02) * (t > 0.012))
    return x * 2.2


@cached
def tick(hi=1):
    n = int(0.08 * SR)
    t = tt(n)
    f = 2300 if hi else 1500
    return (np.sin(2 * np.pi * f * t) * np.exp(-t / 0.009) + hp(noise(n), 5000) * np.exp(-t / 0.002) * 0.4) * 0.8


@cached
def rim():
    n = int(0.09 * SR)
    t = tt(n)
    return (np.sin(2 * np.pi * 1650 * t) + 0.7 * np.sin(2 * np.pi * 420 * t)) * np.exp(-t / 0.012)


@cached
def tom(f0=95):
    n = int(0.9 * SR)
    t = tt(n)
    f = f0 * (0.72 + 0.5 * np.exp(-t / 0.05))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.3) * env(n, 0.002, 0.1)


@cached
def crash():
    n = int(2.4 * SR)
    return hp(noise(n), 4200, 3) * dec(n, 0.55) * env(n, 0.002, 0.3)


@cached
def bass(m, dur, bright=1.0):
    n = int(dur * SR)
    f = hz(m)
    x = saw(f, n, (-5, 0, 5)) * 0.7 + sq(f / 1, n) * 0.25 + np.sin(2 * np.pi * f * tt(n)) * 0.6
    e = np.exp(-tt(n) / 0.07)[:, None] if False else np.exp(-tt(n) / 0.07)
    y = lp(x, 1400 * bright) * e + lp(x, 260) * (1 - e)
    return np.tanh(y * 1.4) * env(n, 0.004, min(0.04, dur / 3)) * 0.8


@cached
def pluck(m, dur):
    n = int(dur * SR)
    x = saw(hz(m), n, (-9, 0, 8))
    e = np.exp(-tt(n) / 0.045)
    y = lp(x, 6500) * e + lp(x, 1100) * (1 - e)
    return y * np.exp(-tt(n) / 0.16) * env(n, 0.002, 0.02)


@cached
def keys(m, dur):
    """Piano-ish additive voice: slightly inharmonic partials, the high ones dying first."""
    n = int(dur * SR)
    t = tt(n)
    f = hz(m)
    y = np.zeros(n)
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + 0.0004 * k * k)
        if fk > SR * 0.4:
            break
        y += np.sin(2 * np.pi * fk * t + rng.random() * 6.28) / k ** 1.15 * np.exp(-t * (0.9 + 0.55 * k))
    y += lp(noise(n), 2500) * np.exp(-t / 0.006) * 0.15
    return y * env(n, 0.003, min(0.12, dur / 3)) * 0.6


@cached
def strs(m, dur, soft=0):
    n = int(dur * SR)
    t = tt(n)
    vib = 1 + 0.0035 * np.sin(2 * np.pi * 5.6 * t + rng.random() * 6)
    ph = np.cumsum(hz(m) * vib) / SR
    x = sum(2 * ((ph * 2 ** (c / 1200) + rng.random()) % 1) - 1 for c in (-11, -4, 0, 5, 12)) / 5
    x = hp(lp(x, 2200 if soft else 3600), 140)
    return x * env(n, 0.25 if soft else 0.012, 0.4 if soft else 0.06)


@cached
def bell(m, dur):
    n = int(dur * SR)
    t = tt(n)
    f = hz(m)
    y = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / d)
            for r, a, d in ((1, 1, 0.9), (2.0, 0.4, 0.5), (2.76, 0.3, 0.3), (5.4, 0.15, 0.12), (8.9, 0.06, 0.06))
            if f * r < SR * 0.45)
    return y * env(n, 0.001, 0.05) * 0.5


@cached
def whistle(m, dur):
    n = int(dur * SR)
    t = tt(n)
    vib = 1 + 0.005 * np.sin(2 * np.pi * 5.8 * t) * np.minimum(t / 0.15, 1)
    ph = 2 * np.pi * np.cumsum(hz(m) * vib) / SR
    y = np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.05 * np.sin(3 * ph)
    return y * env(n, 0.03, 0.06) * 0.6


@cached
def chop(m, dur=0.09):
    n = int(dur * SR)
    x = saw(hz(m), n, (-6, 6))
    return bp(x, 500, 4200) * np.exp(-tt(n) / 0.035) * env(n, 0.001, 0.01)


@cached
def brass(m, dur):
    n = int(dur * SR)
    t = tt(n)
    x = saw(hz(m), n, (-8, 0, 8))
    e = np.minimum(t / 0.05, 1) * np.exp(-t / 0.5)
    y = lp(x, 3200) * e + lp(x, 700) * (1 - e)
    return y * env(n, 0.02, 0.08)


@cached
def pizz(m, dur=0.35):
    n = int(dur * SR)
    t = tt(n)
    x = saw(hz(m), n, (0,)) * 0.6 + np.sin(2 * np.pi * hz(m) * t)
    e = np.exp(-t / 0.02)
    return (lp(x, 2600) * e + lp(x, 420) * (1 - e)) * np.exp(-t / 0.13) * env(n, 0.002, 0.03)


# ----------------------------------------------------------------------------- effects
def riser(dur, top=9000):
    n = int(dur * SR)
    u = np.linspace(0, 1, n)
    nz = noise(n)
    out = np.zeros(n)
    for a, b in ((0.0, 0.34), (0.33, 0.67), (0.66, 1.0)):      # three band-pass stages approximating a sweep
        fc = 300 * (top / 300) ** ((a + b) / 2)
        w = np.clip(1 - np.abs(u - (a + b) / 2) / 0.3, 0, 1)
        out += bp(nz, fc * 0.6, fc * 1.6) * w
    tone = np.sin(2 * np.pi * np.cumsum(220 * 6 ** u) / SR) * 0.12
    return (out * 1.6 + tone) * u ** 2 * env(n, 0.01, 0.01)


def downlifter(dur):
    n = int(dur * SR)
    u = np.linspace(0, 1, n)
    tone = np.sin(2 * np.pi * np.cumsum(900 * (60 / 900) ** u) / SR) * 0.4
    nz = lp(noise(n), 900) * 0.6
    return (tone + nz) * (1 - u) ** 1.5 * env(n, 0.005, 0.1)


def impact(big=1.0):
    n = int(3.0 * SR)
    t = tt(n)
    f = 34 + 40 * np.exp(-t / 0.12)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.9)
    nz = lp(noise(n), 1800) * np.exp(-t / 0.22) * 1.2 + hp(noise(n), 3000) * np.exp(-t / 0.05) * 0.5
    return np.tanh((sub * 1.2 + nz) * 1.5 * big) * 0.9 * env(n, 0.001, 0.3)


def whoosh(dur=0.5):
    n = int(dur * SR)
    u = np.linspace(0, 1, n)
    nz = noise(n)
    a = bp(nz, 500, 1800) * np.clip(1 - np.abs(u - 0.35) / 0.35, 0, 1)
    b = bp(nz, 1800, 6500) * np.clip(1 - np.abs(u - 0.6) / 0.35, 0, 1)
    x = (a + b) * np.sin(np.pi * u) ** 1.5 * 1.6
    pan = np.linspace(-0.8, 0.8, n)
    return np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], axis=1)


def revcym(dur):
    n = int(dur * SR)
    return hp(noise(n), 4500, 3) * np.linspace(0, 1, n) ** 3 * env(n, 0.01, 0.004)


def heartbeat(g=1.0):
    n = int(0.75 * SR)
    out = np.zeros(n)
    for d, a in ((0, 1.0), (0.27, 0.7)):
        i = int(d * SR)
        m = n - i
        t = tt(m)
        f = 44 + 34 * np.exp(-t / 0.03)
        out[i:] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.085) * a
    # the low thump plus some overtones so it is still heard on a phone speaker
    return (np.tanh(lp(out, 160) * 2.2) + 0.7 * bp(np.tanh(out * 5), 90, 420)) * g


def howl(dur=3.4):
    n = int(dur * SR)
    u = np.linspace(0, 1, n)
    f = 300 + 230 * np.clip(u / 0.22, 0, 1) ** 0.7 - 150 * np.clip((u - 0.6) / 0.4, 0, 1) ** 1.6
    f *= 1 + 0.006 * np.sin(2 * np.pi * 5 * u * dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)
    return lp(y, 2400) * np.sin(np.pi * u) ** 0.8 * 0.5


def shutter():
    n = int(0.22 * SR)
    t = tt(n)
    x = hp(noise(n), 1800) * (np.exp(-t / 0.004) + 0.8 * np.exp(-np.maximum(t - 0.07, 0) / 0.006) * (t > 0.07))
    x += np.sin(2 * np.pi * 180 * t) * np.exp(-t / 0.02) * 0.4
    return x * 1.4


def glitch(dur=0.22):
    n = int(dur * SR)
    out = np.zeros(n)
    i = 0
    while i < n:
        seg = int(rng.uniform(0.008, 0.035) * SR)
        if rng.random() < 0.75:
            out[i:i + seg] = sq(rng.uniform(180, 3200), min(seg, n - i)) * rng.uniform(0.3, 1)
        i += seg
    return hp(out, 200) * 0.35 * env(n, 0.002, 0.01)


def beep(f, dur=0.14):
    n = int(dur * SR)
    return (np.sin(2 * np.pi * f * tt(n)) + 0.3 * np.sin(4 * np.pi * f * tt(n))) * env(n, 0.004, 0.04) * 0.5


# ----------------------------------------------------------------------------- the piece
drums, bassb, music, fx, verb_s, verb_l = Bus(), Bus(), Bus(), Bus(), Bus(), Bus()
kicks = []                                             # for side-chain pumping

DM, BB, F, C = (38, [62, 65, 69]), (34, [58, 62, 65]), (41, [57, 60, 65]), (36, [55, 60, 64])
A, GM = (33, [57, 61, 64]), (31, [55, 58, 62])
DMAJ, BM, G, AMAJ = (38, [62, 66, 69]), (35, [59, 62, 66]), (31, [59, 62, 67]), (33, [57, 61, 64])
ACS = (37, [57, 61, 64])


def K(t, g=1.0, hard=1.0):
    drums.add(kick(hard), t, 0.85 * g)
    kicks.append(t + OFF)


def pad(ch, t, dur, g=0.11, soft=1, send=0.5):
    for i, m in enumerate(ch):
        s = strs(m, dur, soft)
        music.add(s, t, g, pan=(-0.5, 0.0, 0.5, -0.25, 0.25)[i % 5])
        verb_l.add(s, t, g * send, pan=(0.5, 0.0, -0.5)[i % 3])


def groove(t0, bars, chords, tr=0, energy=1.0, kick_on=True, arp=True, lead=None, hats16=False, open_hat=True):
    """Electro-pop bar generator used by the team / blackout release / nemesis sections."""
    for b in range(bars):
        t = t0 + b * BAR
        root, ch = chords[b % len(chords)]
        root, ch = root + tr, [m + tr for m in ch]
        for q in range(4):
            if kick_on:
                K(t + q * BEAT)
            if q % 2 == 1:
                drums.add(clap(), t + q * BEAT, 0.42 * energy)
                drums.add(snare(), t + q * BEAT, 0.3 * energy)
                verb_s.add(clap(), t + q * BEAT, 0.12)
        steps = 16 if hats16 else 8
        for h in range(steps):
            th = t + h * BAR / steps
            off = (h % 2 == 1) if steps == 8 else (h % 4 == 2)
            if off and open_hat:
                drums.add(hat(1), th, 0.14 * energy, pan=0.25)
            else:
                drums.add(hat(0), th, (0.16 if h % 2 == 0 else 0.1) * energy, pan=0.25)
        # bass: bouncing octaves, off-beat push
        for h, (o, d) in enumerate([(0, 1), (12, 1), (0, 1), (12, 1), (0, 1), (12, 1), (0, 1), (7, 1)]):
            bassb.add(bass(root + o, 0.22), t + h * 0.25, 0.42)
        pad(ch, t, BAR, 0.075, soft=1)
        if arp:
            seq = [0, 1, 2, 1, 0, 2, 1, 2, 0, 1, 2, 1, 2, 1, 0, 2]
            for h, i in enumerate(seq):
                m = ch[i] + 12 + (12 if h % 8 == 4 else 0)
                p = pluck(m, 0.2)
                music.add(p, t + h * 0.125, 0.11 * energy, pan=(-0.45 if h % 2 else 0.45))
                verb_s.add(p, t + h * 0.125, 0.03)
        if lead:
            for (pos, m, d) in lead[b % len(lead)]:
                s = pluck(m + tr + 12, d) + 0.5 * brass(m + tr, d)
                music.add(s, t + pos * 0.25, 0.14 * energy)
                verb_s.add(s, t + pos * 0.25, 0.05)


def fill(t, dur=1.0, rise=True):
    """Snare roll + riser into the next downbeat at t + dur."""
    n = int(dur / 0.125)
    for i in range(n):
        drums.add(snare(), t + i * 0.125, 0.12 + 0.3 * (i / n) ** 1.5)
    if rise:
        fx.add(riser(dur), t, 0.3)
        fx.add(revcym(dur), t, 0.2)


def hit(t, big=1.0, cr=True):
    fx.add(impact(big), t, 0.75)
    verb_l.add(impact(big), t, 0.2)
    if cr:
        drums.add(crash(), t, 0.22)


# ---- 0-12 opening --------------------------------------------------------------------
for i, t in enumerate(np.arange(0.0, 6.0, 1.0)):
    fx.add(heartbeat(), t, 0.55 + 0.07 * i)
n = int(6.2 * SR)
drone = lp(saw(hz(26), n, (-6, 0, 7)) + saw(hz(38), n, (-4, 5)) * 0.6, 240) * np.linspace(0, 1, n) ** 1.5 * env(n, 0.5, 0.25)
music.add(drone, 0.0, 0.33)
pad([50, 57, 62, 65], 1.5, 4.6, 0.05, soft=1, send=0.9)
fx.add(riser(2.6, 7000), 3.4, 0.3)
fx.add(revcym(1.6), 4.4, 0.22)
hit(6.0, 1.2)                                                  # the title lands
for (t, (root, ch), d) in ((6.0, DM, 2.0), (8.0, BB, 2.0), (10.0, C, 2.0)):
    pad(ch + [ch[0] + 12], t, d + 0.3, 0.11, soft=1, send=0.9)
    n = int(d * SR)
    music.add(lp(saw(hz(root), n, (-5, 0, 5)), 180) * env(n, 0.05, 0.3), t, 0.3)
    drums.add(tom(80), t, 0.4)
for (t, m) in ((6.5, 81), (7.0, 86), (7.5, 89), (8.0, 88), (8.5, 86), (9.0, 81), (9.5, 84), (10.0, 88), (10.5, 91), (11.0, 93)):
    s = bell(m, 1.4)
    music.add(s, t, 0.11, pan=0.2)
    verb_l.add(s, t, 0.09)
fill(11.0, 1.0)
for t in (10.0, 10.5, 11.0, 11.25, 11.5, 11.75):
    drums.add(tom(110), t, 0.3)

# ---- 12-26 the team ------------------------------------------------------------------
hit(12.0, 0.8)
LEAD = [[(0, 62, 0.25), (3, 65, 0.25), (4, 67, 0.25), (6, 69, 0.4), (10, 67, 0.25), (12, 65, 0.25), (14, 62, 0.25)],
        [(0, 65, 0.25), (3, 62, 0.25), (6, 60, 0.4), (10, 62, 0.25), (12, 65, 0.4)]]
groove(12.0, 6, [DM, BB, F, C], lead=None, energy=0.95)
groove(16.0, 4, [DM, BB, F, C], kick_on=False, arp=False, lead=LEAD, energy=0.0)       # lead enters on bar 3
# count-in bar on the dominant: no kick on the last beats, three beeps, snare roll
root, ch = A
pad(ch, 24.0, 2.0, 0.1, soft=0)
for h in range(8):
    bassb.add(bass(root + (12 if h % 2 else 0), 0.22), 24.0 + h * 0.25, 0.42)
K(24.0)
K(24.5)
fill(24.0, 2.0)
for t, f in ((24.5, 880), (25.0, 880), (25.5, 1320)):
    fx.add(beep(f, 0.16 if f < 1000 else 0.3), t, 0.4)

# ---- 26-44 operation blackout --------------------------------------------------------
hit(26.0, 1.3)
fx.add(downlifter(1.6), 26.0, 0.35)
n = int(14.2 * SR)
music.add(lp(saw(hz(26), n, (-5, 0, 6)), 200) * env(n, 0.3, 0.4), 26.0, 0.16)
# ticking clock all the way to the buzzer (accelerates at the end)
t = 26.0
while t < 40.0 - 1e-6:
    stp = 0.25 if t < 38.5 else 0.125
    i = int(round((t - 26.0) / stp))
    fx.add(tick(i % 2 == 0), t, 0.2 if t < 29 else 0.26, pan=-0.3 if i % 2 else 0.3)
    t += stp
BLK = [DM, DM, BB, GM, A, DM, A]
for b, (root, ch) in enumerate(BLK):
    t = 26.0 + b * BAR
    full = b >= 2 or (b == 1 and False)
    lvl = 0.5 if b < 2 else 1.0
    # staccato string ostinato in 16ths
    for h in range(16):
        m = ch[(h * 5) % 3] + (12 if h % 4 == 2 else 0)
        s = strs(m, 0.11, 0)
        music.add(s, t + h * 0.125, 0.15 * lvl * (1.25 if h % 4 == 0 else 1), pan=-0.3 if h % 2 else 0.3)
        verb_s.add(s, t + h * 0.125, 0.05 * lvl)
    if b >= 1:
        for h in (0, 3, 6, 8, 11, 14):
            bassb.add(bass(root, 0.18, 0.9), t + h * 0.125, 0.3 * lvl)
    if b >= 1.5:
        K(t)
        K(t + 0.75, 0.7)
        if b >= 2:
            K(t + 1.25, 0.8)
            drums.add(snare(), t + 1.0, 0.45)
            verb_s.add(snare(), t + 1.0, 0.1)
            for h in range(16):
                drums.add(hat(0), t + h * 0.125, 0.07 if h % 2 else 0.11, pan=0.3)
    else:
        fx.add(heartbeat(0.8), t, 0.5)
    pad([c - 12 for c in ch], t, BAR, 0.07, soft=1)
# 37.2 freeze-frame: a little "ding"
s = bell(88, 1.0) + bell(93, 1.0) * 0.6
fx.add(s, 37.2, 0.22)
verb_l.add(s, 37.2, 0.12)
fill(39.0, 1.0)
# 40-44 release: D major, everybody celebrates
hit(40.0, 0.9)
groove(40.0, 2, [DMAJ, G], energy=1.0, hats16=True)
for t, ch in ((40.0, DMAJ[1]), (41.5, DMAJ[1]), (42.0, G[1]), (43.0, AMAJ[1])):
    for m in ch:
        s = brass(m, 0.45)
        music.add(s, t, 0.1)
        verb_s.add(s, t, 0.04)
fill(43.0, 1.0)

# ---- 44-76 project nemesis -----------------------------------------------------------
hit(44.0, 1.3)
fx.add(glitch(0.3), 44.0, 0.5)
for t in (44.0, 44.75, 45.0):
    for m in (50, 57, 62, 65):
        s = brass(m, 0.5)
        music.add(s, t, 0.13)
        verb_s.add(s, t, 0.06)
    drums.add(tom(85), t, 0.55)
    K(t, 1.0)
fill(45.0, 1.0)
RIFF = [[(0, 62, 0.25), (2, 62, 0.25), (3, 65, 0.25), (6, 67, 0.25), (8, 69, 0.4), (11, 67, 0.25), (14, 65, 0.25)],
        [(0, 62, 0.25), (2, 62, 0.25), (3, 65, 0.25), (6, 67, 0.25), (8, 72, 0.4), (11, 69, 0.25), (14, 67, 0.25)],
        [(0, 65, 0.25), (2, 65, 0.25), (3, 69, 0.25), (6, 72, 0.25), (8, 74, 0.5), (12, 72, 0.25), (14, 69, 0.25)],
        [(0, 67, 0.25), (3, 64, 0.25), (6, 67, 0.25), (8, 72, 0.5), (12, 76, 0.25), (14, 79, 0.25)]]
for k, (t0, tr) in enumerate(((46.0, 0), (56.0, 2), (66.0, 4))):
    hit(t0, 0.9)
    fx.add(whoosh(0.6), t0 - 0.3, 0.35)
    groove(t0, 5, [DM, BB, F, C, DM], tr=tr, lead=RIFF, hats16=(k == 2), energy=1.0)
    # per-trial colour
    for b in range(5):
        t = t0 + b * BAR
        ch = [m + tr for m in [DM, BB, F, C, DM][b][1]]
        if k == 0:                                              # memory: glassy bells
            for h, i in enumerate((0, 2, 1, 2)):
                s = bell(ch[i] + 24, 0.8)
                music.add(s, t + h * 0.5, 0.07, pan=-0.3)
                verb_l.add(s, t + h * 0.5, 0.05)
        elif k == 1:                                            # instinct: bouncing pizzicato
            for h in (0, 3, 6, 8, 10, 12, 14):
                music.add(pizz(ch[(h // 2) % 3] + 12), t + h * 0.125, 0.12, pan=0.35)
        else:                                                   # speed: racing 16ths an octave up
            for h in range(16):
                music.add(pluck(ch[h % 3] + 24, 0.1), t + h * 0.125, 0.06, pan=0.5 if h % 2 else -0.5)
    fill(t0 + 9.0, 1.0)
fx.add(downlifter(1.4), 75.2, 0.3)

# ---- 76-92 psychology betrayal -------------------------------------------------------
hit(76.0, 1.0, cr=False)
WALK = [38, 41, 43, 44, 45, 44, 43, 41]                        # sneaky chromatic walk around D
for b in range(5):
    t = 76.0 + b * BAR
    if 76.0 + b * BAR >= 86.0:
        break
    for q in range(4):
        tq = t + q * BEAT
        if tq >= 85.99:
            break
        m = WALK[(b * 4 + q) % 8]
        music.add(pizz(m, 0.4), tq, 0.34)
        bassb.add(bass(m, 0.2, 0.5), tq, 0.2)
        if q % 2 == 1:
            drums.add(snap(), tq, 0.4, pan=0.2)
            verb_s.add(snap(), tq, 0.2)
        drums.add(shaker(), tq + 0.25, 0.09, pan=-0.4)
        drums.add(hat(0), tq, 0.06)
    # muted "spy" chord stabs on the and-of-2 and the 4
    for pos in (0.75, 1.5):
        for m in (62, 65, 69, 73 if b % 2 else 71):
            s = keys(m, 0.5)
            music.add(s, t + pos, 0.1, pan=-0.2)
            verb_s.add(s, t + pos, 0.06)
    if b >= 1:
        for (pos, m) in ((0.0, 74), (0.5, 77), (1.0, 76), (1.25, 73)):
            s = bell(m, 0.5)
            music.add(s, t + pos, 0.05, pan=0.4)
            verb_l.add(s, t + pos, 0.04)
# tremolo strings swelling into the stop
n = int(1.6 * SR)
for m in (62, 68, 74):                                         # D + tritone - nobody is innocent
    trem = strs(m, 1.6, 1)[:n] * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 14 * tt(n)))) * np.linspace(0.2, 1, n) ** 2
    music.add(trem, 84.4, 0.1)
fx.add(revcym(1.0), 85.0, 0.18)
fx.add(tom(60), 86.0, 0.7)                                     # dead stop
# 86-90: no music at all - the players' own voices carry the reveal ("betul tak?" ... "tak adaaa!")
fx.add(heartbeat(), 86.3, 0.5)
fx.add(heartbeat(), 87.15, 0.55)
n = int(2.0 * SR)
music.add(np.sin(2 * np.pi * hz(98) * tt(n)) * env(n, 0.6, 0.1) * 0.5 + strs(86, 2.0, 1) * 0.5, 86.0, 0.03)
fill(89.5, 0.5, rise=False)
fx.add(revcym(0.5), 89.5, 0.2)
# 90: ta-da - D major, the tension breaks into laughter
hit(90.0, 0.8)
for m in (50, 57, 62, 66, 69, 74):
    s = brass(m, 0.9)
    music.add(s, 90.0, 0.11)
    verb_s.add(s, 90.0, 0.06)
groove(90.0, 1, [DMAJ], energy=0.9)
for t, ch in ((90.75, DMAJ[1]), (91.0, AMAJ[1])):
    for m in ch:
        music.add(brass(m, 0.4), t, 0.09)
fx.add(downlifter(1.2), 91.0, 0.3)

# ---- 92-104 the nightfall protocol ---------------------------------------------------
hit(92.0, 1.3, cr=False)
n = int(12.0 * SR)
dr = lp(saw(hz(26), n, (-7, 0, 6)) + 0.5 * saw(hz(38), n, (-5, 4)) + 0.25 * saw(hz(44), n, (0, 6)), 210)
music.add(dr * env(n, 0.4, 1.0) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.25 * tt(n))), 92.0, 0.34)
wind = bp(noise(n), 300, 1400) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.13 * tt(n) + 1)) ** 2 * env(n, 1.0, 1.5)
fx.add(wind, 92.0, 0.16, pan=-0.2)
pad([50, 53, 56, 62], 92.0, 6.0, 0.05, soft=1, send=1.0)       # diminished shimmer
pad([50, 53, 57, 61], 98.0, 6.0, 0.05, soft=1, send=1.0)
for t in np.arange(92.0, 104.0, 2.0):
    drums.add(tom(58), t, 0.55)
    verb_l.add(tom(58), t, 0.2)
    drums.add(tom(58), t + 1.25, 0.25)
BOX = [(95.0, 86), (95.5, 89), (96.0, 88), (96.5, 85), (97.0, 86), (98.0, 81), (99.0, 86), (99.5, 89),
       (100.0, 93), (100.5, 92), (101.0, 89), (101.5, 85), (102.0, 86)]
for t, m in BOX:                                               # music box, D harmonic minor
    s = bell(m, 1.2)
    music.add(s, t, 0.1, pan=0.25)
    verb_l.add(s, t, 0.12)
hw = howl()
verb_l.add(hw, 93.2, 0.2)
fx.add(hw, 93.2, 0.05, pan=-0.5)
verb_l.add(hw, 99.8, 0.14)
fx.add(riser(2.0, 8000), 102.0, 0.28)
fx.add(revcym(1.5), 102.5, 0.25)

# ---- 104-120 day 02: the mini games --------------------------------------------------
hit(104.0, 0.8)
EM, CMAJ = (28, [59, 64, 67]), (36, [60, 64, 67])
MINI = [G, EM, CMAJ, DMAJ]
MGM = [[(0, 79, 0.25), (2, 83, 0.25), (4, 86, 0.5), (8, 83, 0.25), (10, 79, 0.25), (12, 81, 0.5)],
       [(0, 79, 0.25), (2, 76, 0.25), (4, 79, 0.5), (8, 83, 0.25), (10, 79, 0.25), (12, 76, 0.5)],
       [(0, 76, 0.25), (2, 79, 0.25), (4, 84, 0.5), (8, 83, 0.25), (10, 79, 0.25), (12, 76, 0.5)],
       [(0, 78, 0.25), (2, 81, 0.25), (4, 86, 0.5), (8, 81, 0.25), (10, 84, 0.25), (12, 86, 0.25), (14, 90, 0.25)]]
for b in range(8):
    t = 104.0 + b * BAR
    root, ch = MINI[b % 4]
    last = b == 7
    for h in (0, 6, 8, 14) if not last else (0, 8):               # bouncy, game-show two-step
        K(t + h * 0.125, 0.9)
    for q in (1, 3):
        drums.add(clap(), t + q * BEAT, 0.4)
        drums.add(snap(), t + q * BEAT, 0.3, pan=-0.3)
        verb_s.add(clap(), t + q * BEAT, 0.1)
    for h in range(16):
        drums.add(shaker(), t + h * 0.125, (0.1, 0.04, 0.07, 0.05)[h % 4], pan=-0.35)
        if h % 4 == 2:
            drums.add(hat(1), t + h * 0.125, 0.12, pan=0.3)
    for h in (3, 7, 11):
        drums.add(tick(h % 2), t + h * 0.125 + 0.0625, 0.12, pan=0.5)
    for pos, o in [(0, 0), (3, 12), (4, 0), (6, 7), (8, 0), (11, 12), (12, 7), (14, 12)]:
        bassb.add(bass(root + 12 + o, 0.2, 1.2), t + pos * 0.125, 0.4)
    for h in (2, 6, 10, 14):                                    # off-beat pizzicato stabs
        for i, m in enumerate(ch):
            s = pizz(m + 12)
            music.add(s, t + h * 0.125 + i * 0.006, 0.12, pan=(-0.5, 0.0, 0.5)[i])
            verb_s.add(s, t + h * 0.125, 0.04)
    if b >= 1 and not last:
        for pos, m, d in MGM[b % 4]:
            for s, g_ in ((bell(m, d + 0.3), 0.12), (pluck(m, d), 0.08)):
                music.add(s, t + pos * 0.125, g_, pan=0.15)
                verb_s.add(s, t + pos * 0.125, g_ * 0.6)
    if b >= 4 and not last:
        pad(ch, t, BAR, 0.05, soft=1)
    if b % 4 == 3:
        for k_, f0 in enumerate((140, 115, 95)):
            drums.add(tom(f0), t + 1.5 + k_ * 0.125, 0.3, pan=(-0.4, 0.0, 0.4)[k_])
fill(119.0, 1.0)

# ---- 120-146 beyond the competition ---------------------------------------------------
# the band drops out at 124 and comes back at 130: the staff's own sing-along fills the gap
hit(120.0, 0.8)
FUNK = [DMAJ, BM, G, AMAJ]
BL = [(0, 0), (1.5, 0), (2, 12), (3, 0), (5, 7), (6, 12), (7, 0), (8, 0), (10, 12), (11, 10), (12, 7), (14, 0), (15, 12)]
MEL = [[(0, 78, 0.5), (4, 81, 0.25), (6, 78, 0.25), (8, 76, 0.5), (12, 74, 0.5)],
       [(0, 74, 0.25), (2, 76, 0.25), (4, 78, 0.5), (8, 74, 0.25), (10, 71, 0.5)],
       [(0, 79, 0.5), (4, 78, 0.25), (6, 76, 0.25), (8, 74, 0.5), (12, 71, 0.25), (14, 74, 0.25)],
       [(0, 76, 0.5), (4, 73, 0.25), (6, 76, 0.25), (8, 81, 0.75), (14, 81, 0.25)]]
BEY = [120.0, 122.0] + [130.0 + BAR * k for k in range(8)]
for b, t in enumerate(BEY):
    root, ch = FUNK[b % 4]
    last = b == len(BEY) - 1
    for h in (0, 3, 6, 8, 11) if not last else (0, 4, 8):
        K(t + h * 0.125)
    for q in (1, 3):
        drums.add(clap(), t + q * BEAT, 0.42)
        drums.add(snare(), t + q * BEAT, 0.28)
        verb_s.add(clap(), t + q * BEAT, 0.1)
    for h in range(16):
        drums.add(hat(0), t + h * 0.125, (0.15, 0.06, 0.11, 0.07)[h % 4], pan=0.3)
        if h % 2 == 1:
            drums.add(shaker(), t + h * 0.125, 0.06, pan=-0.4)
    drums.add(hat(1), t + 0.25 + 1.5, 0.12, pan=0.3)
    for pos, o in BL:
        bassb.add(bass(root + o, 0.14 if pos % 1 else 0.2, 1.3), t + pos * 0.125, 0.42)
    for h in (2, 3, 6, 7, 10, 11, 13, 14, 15):                  # muted guitar chops
        for i, m in enumerate(ch):
            music.add(chop(m + 12), t + h * 0.125 + i * 0.004, 0.085, pan=0.5)
    for pos in (0.0, 0.75, 1.5):                                # keys
        for i, m in enumerate(ch + [ch[0] + 12]):
            s = keys(m, 0.45)
            music.add(s, t + pos, 0.09, pan=-0.35)
            verb_s.add(s, t + pos, 0.04)
    if b >= 2 and not last:
        for pos, m, d in MEL[b % 4]:
            s = whistle(m, d)
            music.add(s, t + pos * 0.125, 0.13, pan=0.1)
            verb_s.add(s, t + pos * 0.125, 0.1)
    if b % 4 == 3:
        for pos in (1.5, 1.75):
            for m in ch:
                music.add(brass(m + 12, 0.2), t + pos, 0.07)
drums.add(crash(), 124.0, 0.16)                                # the last hit rings out into the singing
fx.add(downlifter(1.0), 124.0, 0.16)
fill(129.0, 1.0)
hit(130.0, 0.8)
fill(145.0, 1.0)
fx.add(downlifter(1.2), 145.4, 0.2)

# ---- 146-172 one team, one family  (written at 126-152, shifted by OFF) -----------------
OFF = 20.0
hit(126.0, 0.7)
FAM = [DMAJ, ACS, BM, G, DMAJ, AMAJ, BM, G, DMAJ, G, DMAJ, G, DMAJ]
for b, (root, ch) in enumerate(FAM):
    t = 126.0 + b * BAR
    end = b >= 10                                               # the end card
    lvl = min(1.0, 0.7 + 0.05 * b) if not end else 0.8
    dur = BAR + 0.4
    pad([root + 12] + ch + [ch[0] + 12], t, dur, 0.085 * lvl, soft=1, send=0.9)
    n = int(dur * SR)
    bassb.add(lp(saw(hz(root), n, (-4, 0, 4)), 220) * env(n, 0.04, 0.3) + np.sin(2 * np.pi * hz(root) * tt(n)) * env(n, 0.04, 0.3) * 0.6,
              t, 0.28 * lvl)
    arp = [ch[0], ch[1], ch[2], ch[1] + 12, ch[2], ch[0] + 12, ch[2], ch[1]]
    if not end:
        for h, m in enumerate(arp):
            s = keys(m, 0.9)
            music.add(s, t + h * 0.25, 0.2 * lvl * (1.2 if h % 4 == 0 else 1), pan=-0.15 if h % 2 else 0.15)
            verb_l.add(s, t + h * 0.25, 0.07)
        if b >= 2:
            K(t, 0.6)
            K(t + 1.25, 0.45)
            drums.add(rim(), t + 1.0, 0.25, pan=0.2)
            verb_s.add(rim(), t + 1.0, 0.1)
            for h in range(8):
                drums.add(shaker(), t + h * 0.25, 0.05 + 0.03 * (h % 2), pan=-0.3)
        if b >= 4:
            drums.add(clap(), t + 1.5, 0.16)
    else:
        for h, m in enumerate([ch[0], ch[2], ch[0] + 12, ch[1] + 12]):
            s = keys(m, 2.5)
            music.add(s, t + h * 0.5, 0.2)
            verb_l.add(s, t + h * 0.5, 0.12)
TOP = [(126.0, 78), (127.0, 81), (128.0, 76), (129.0, 81), (130.0, 74), (131.0, 78), (132.0, 79), (133.0, 83),
       (134.0, 81), (135.0, 86), (136.0, 85), (137.0, 88), (138.0, 86), (139.0, 90), (140.0, 91), (141.0, 88),
       (142.0, 90), (143.0, 86), (144.0, 91), (145.0, 88), (146.0, 90), (147.5, 86), (150.0, 90)]
for t, m in TOP:                                               # high counter-melody
    s = bell(m, 1.6)
    music.add(s, t, 0.075, pan=0.3)
    verb_l.add(s, t, 0.08)
fx.add(revcym(1.4), 139.1, 0.2)
drums.add(crash(), 140.5, 0.2)
fill(141.0, 1.0, rise=False)
hit(142.0, 0.6)
fx.add(revcym(1.0), 145.0, 0.16)
hit(146.0, 0.9)
for m in (38, 50, 57, 62, 66, 69, 74, 78):                     # the last chord, left ringing
    s = strs(m, 5.4, 1)
    music.add(s, 146.0, 0.05)
    verb_l.add(s, 146.0, 0.06)

OFF = 0.0

# ---- cut-driven sound design ---------------------------------------------------------
for s in TL.SHOTS:
    t = s["t"]
    if s["rect"] and s["rect"][1] > 0:
        continue
    if s["tr"] in ("whip", "zoom"):
        fx.add(whoosh(0.5), t - 0.28, 0.4)
    elif s["tr"] == "glitch":
        fx.add(glitch(0.22), t, 0.4)
    if s["card"]:
        fx.add(shutter(), t, 0.5 if s["d"] < 2 else 0.7)
    if s["freeze"]:
        fx.add(shutter(), t + s["freeze"][0], 0.6)

# ----------------------------------------------------------------------------- mix
kd = np.ones(N, np.float32)                                    # side-chain pump from the kick
for t in kicks:
    i = int(t * SR)
    m = int(0.24 * SR)
    kd[i:i + m] = np.minimum(kd[i:i + m], 1 - 0.42 * np.exp(-np.arange(min(m, N - i)) / (0.07 * SR)))
music.b *= kd[:, None]
bassb.b *= (0.5 + 0.5 * kd)[:, None]

# balance for phone speakers: the tune has to live in the mids, not in the sub-bass
G_DRUMS, G_BASS, G_MUSIC, G_FX, G_VERB = 0.8, 0.62, 2.1, 0.85, 1.9
mix = (drums.b - 0.45 * lp(drums.b, 90)) * G_DRUMS + (bassb.b + 0.5 * hp(bassb.b, 300)) * G_BASS \
    + music.b * G_MUSIC + (fx.b - 0.4 * lp(fx.b, 90)) * G_FX
mix += reverb(verb_s.b, 1.1, 6500, 0.01, 3) * 1.6 * G_VERB
mix += reverb(verb_l.b + music.b * 0.08, 3.2, 4200, 0.03, 5) * 1.5 * G_VERB
mix = hp(mix, 32)
mix = mix + 0.25 * hp(mix, 3500)                               # a little air
# section levelling: the games are the loudest part, the night scene and the ending sit back.
# (measured above 150 Hz, which is what a phone actually reproduces)
SECT = [(0, 12, -3.0), (12, 26, 0.0), (26, 40, -2.0), (40, 76, 0.0), (76, 86, -4.0), (86, 90, None), (90, 92, -1.0),
        (92, 104, -5.5), (104, 120, -0.5), (120, 124, -0.5), (124, 130, None),
        (130, 146, -0.5), (146, 166, -2.5), (166, TOTAL + 2, -4.0)]
mid = hp(mix, 150)
lev = lambda a_, b_: 20 * np.log10(np.sqrt((mid[int(a_ * SR):int(b_ * SR)] ** 2).mean()) + 1e-9)
ref = lev(46, 76)
g = np.ones(N, np.float32)
for a_, b_, tgt in SECT:
    if tgt is None:                                            # the music is (almost) silent here: leave it alone
        continue
    g[int(a_ * SR):int(b_ * SR)] = np.clip(10 ** ((ref + tgt - lev(a_, min(b_, TOTAL))) / 20), 0.45, 1.8)
k = int(0.08 * SR)
g = np.convolve(np.pad(g, k, mode="edge"), np.ones(2 * k + 1, np.float32) / (2 * k + 1), mode="valid")
mix = mix * g[:, None]
mix = np.tanh(mix * 1.1) / 1.1
mix = mix[: int(TOTAL * SR)]
mix /= max(1e-9, np.abs(mix).max()) / 0.94
wavfile.write(OUT, SR, (mix * 32767).astype(np.int16))
print("wrote", OUT, f"{len(mix) / SR:.1f}s")
for a, b_, name in ((0, 12, "open"), (12, 26, "team"), (26, 44, "blackout"), (44, 76, "nemesis"), (76, 92, "betrayal"),
                    (92, 104, "night"), (104, 120, "minigames"), (120, 146, "beyond"), (146, 166, "family"), (166, 172, "end")):
    seg = mix[int(a * SR):int(b_ * SR)]
    print(f"  {name:9s} rms {20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9):6.1f} dB  peak {np.abs(seg).max():.2f}")
