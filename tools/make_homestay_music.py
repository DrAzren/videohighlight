"""Original 45 s soundtrack "Tambah Semalam" for the Kitastay homestay reel.

Fully synthesised here (Karplus-Strong plucked guitar, FM electric piano, glockenspiel,
sine bass, synthetic percussion) - no samples, loops or third-party recordings, so the
composition and recording belong to whoever generated it.

100 BPM, D major. Film-time map (first downbeat at 1.8 s, bar = 2.4 s):
  0.0 - 1.8   pickup: muted guitar plucks + riser          (hook text "Baru sampai...")
  1.8         reveal hit: kick + cymbal + strum            ("dah rasa nak tambah semalam.")
  1.8 - 13.8  indie-pop: strummed guitar, riff, claps, shaker   D A Bm G D
  13.8 - 33.0 warm & laid back: e-piano, soft guitar arps, rim   Gmaj7 F#m7 Em7 A7 x2
  33.0 - 45.0 wind-down: no drums, then soft pulse under CTA, resolve on Dmaj9 at 42.6

Usage: python3 make_homestay_music.py OUT.wav
"""
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly

SR = 44100
BEAT = 0.6
BAR = 4 * BEAT
T0 = 1.8
LENGTH = 45.0
N = int(LENGTH * SR)
rng = np.random.default_rng(11)
out_path = sys.argv[1] if len(sys.argv) > 1 else "music.wav"

L = np.zeros(N)
R = np.zeros(N)
bus = {k: np.zeros((2, N)) for k in ["gtr", "keys", "lead", "bass", "drums", "fx"]}


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def sos(kind, f, order=2):
    if kind == "band":
        return butter(order, [f[0] / (SR / 2), f[1] / (SR / 2)], "band", output="sos")
    return butter(order, min(f, SR / 2 - 200) / (SR / 2), kind, output="sos")


def filt(x, kind, f, order=2):
    return sosfilt(sos(kind, f, order), x)


def t_of(bar, beat=0.0):
    return T0 + bar * BAR + beat * BEAT


def add(name, t, sig, gain=1.0, pan=0.0):
    i = int(round(t * SR))
    if i >= N or i + len(sig) <= 0:
        return
    if i < 0:
        sig, i = sig[-i:], 0
    sig = sig[: N - i] * gain
    lg, rg = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    bus[name][0, i:i + len(sig)] += sig * lg * 1.414
    bus[name][1, i:i + len(sig)] += sig * rg * 1.414


# ---------------------------------------------------------------- instruments
def pluck(m, dur=1.6, bright=0.5, damp=0.996, mute=False):
    """Karplus-Strong string at 4x oversampling, block-vectorised."""
    os_ = 4
    fs = SR * os_
    P = int(round(fs / hz(m)))
    n = int(dur * fs)
    y = np.zeros(n + 2 * P + 2)
    burst = rng.uniform(-1, 1, P + 1)
    burst = filt(burst, "low", 1500 + 7000 * bright) if bright < 1 else burst
    y[: P + 1] = burst
    d = 0.985 if mute else damp
    k = P + 1
    while k < len(y):
        e = min(k + P, len(y))
        y[k:e] = d * 0.5 * (y[k - P:e - P] + y[k - P - 1:e - P - 1])
        k = e
    y = resample_poly(y[:n], 1, os_)
    a = int(0.002 * SR)
    y[:a] *= np.linspace(0, 1, a)
    r = int(0.08 * SR)
    y[-r:] *= np.linspace(1, 0, r)
    return y / (np.abs(y).max() + 1e-9)


def epiano(m, dur=2.0, vel=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = hz(m)
    idx = 1.4 * np.exp(-t * 5) + 0.25
    s = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t))
    s += 0.18 * np.sin(2 * np.pi * f * 7 * t) * np.exp(-t * 18)      # tine
    s *= np.exp(-t * 0.9) * (1 + 0.06 * np.sin(2 * np.pi * 4.5 * t))  # decay + tremolo
    a, r = int(0.004 * SR), int(0.25 * SR)
    s[:a] *= np.linspace(0, 1, a)
    s[-r:] *= np.linspace(1, 0, r)
    return vel * s


def glock(m, dur=1.4):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = hz(m)
    s = (np.sin(2 * np.pi * f * t) * np.exp(-t * 3.5)
         + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 9)
         + 0.12 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 16))
    s[: int(0.001 * SR)] *= np.linspace(0, 1, int(0.001 * SR))
    return s


def bass(m, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = hz(m)
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) + 0.1 * np.sin(6 * np.pi * f * t)
    e = np.minimum(1, t / 0.006) * np.exp(-t * 1.2)
    r = int(0.06 * SR)
    e[-r:] *= np.linspace(1, 0, r)
    return s * e


def kick(soft=False):
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    f = 45 + 85 * np.exp(-t * 28)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (9 if soft else 7))
    click = filt(rng.uniform(-1, 1, n), "high", 2500) * np.exp(-t * 300) * (0.1 if soft else 0.25)
    return s + click


def clap():
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    noise = filt(rng.uniform(-1, 1, n), "band", (900, 3200))
    e = np.zeros(n)
    for o in (0, 0.011, 0.022):
        e += np.where(t >= o, np.exp(-(t - o) * 90), 0)
    e += np.where(t >= 0.03, np.exp(-(t - 0.03) * 16) * 0.6, 0)
    return noise * e


def rim():
    n = int(0.08 * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1700 * t) * 0.6 + filt(rng.uniform(-1, 1, n), "band", (1500, 5000))) * np.exp(-t * 70)


def shaker(vel=1.0):
    n = int(0.07 * SR)
    t = np.arange(n) / SR
    e = np.minimum(1, t / 0.012) * np.exp(-t * 55)
    return filt(rng.uniform(-1, 1, n), "high", 6000) * e * vel


def hat_open():
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    return filt(rng.uniform(-1, 1, n), "high", 7500) * np.exp(-t * 14)


def cymbal(dur=2.4):
    n = int(dur * SR)
    t = np.arange(n) / SR
    return filt(rng.uniform(-1, 1, n), "high", 5000) * np.exp(-t * 2.2)


def riser(dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = rng.uniform(-1, 1, n)
    lo = filt(x, "band", (400, 1500))
    hi = filt(x, "band", (2500, 9000))
    p = t / dur
    return (lo * (1 - p) + hi * p) * p ** 2.2


# ---------------------------------------------------------------- harmony
CH = {
    "D": [50, 54, 57, 62, 66], "A": [45, 52, 57, 61, 64], "Bm": [47, 54, 59, 62, 66],
    "G": [43, 47, 50, 55, 59, 62], "Gmaj7": [43, 47, 50, 54, 59], "F#m7": [42, 49, 52, 57, 61],
    "Em7": [40, 47, 50, 55, 59], "A7": [45, 52, 55, 61, 64], "Bm7": [47, 54, 57, 62, 66],
    "Dmaj9": [50, 54, 57, 61, 64],
}
ROOT = {"D": 38, "A": 33, "Bm": 35, "G": 31, "Gmaj7": 31, "F#m7": 30, "Em7": 28, "A7": 33,
        "Bm7": 35, "Dmaj9": 38}
SEC_A = ["D", "A", "Bm", "G", "D"]                       # bars 0-4
SEC_B = ["Gmaj7", "F#m7", "Em7", "A7"] * 2               # bars 5-12
SEC_C = ["Gmaj7", "A7", "Bm7", "A7", "Dmaj9"]            # bars 13-17
BARS = SEC_A + SEC_B + SEC_C


def strum(t, chord, down=True, vel=1.0, bright=0.55, dur=1.0, mute=False, pan=-0.35):
    notes = CH[chord] if down else CH[chord][::-1]
    for k, m in enumerate(notes):
        add("gtr", t + k * 0.011, pluck(m, dur, bright, mute=mute), vel * (0.9 if k else 1) / len(notes) * 2.2, pan)


# ---- pickup 0-1.8: muted A plucks on 8ths + riser into the reveal
for k in range(6):
    add("gtr", k * 0.3, pluck(CH["A"][2 + (k % 2)], 0.35, 0.6, mute=True), 0.85, 0.25)
    add("gtr", k * 0.3, pluck(CH["A"][0], 0.3, 0.3, mute=True), 0.25, 0.25)
add("fx", T0 - 1.5, riser(1.5), 0.2)

# ---- reveal hit at 1.8
add("drums", T0, kick(), 1.0)
add("fx", T0, cymbal(2.6), 0.35, 0.1)
add("lead", T0, glock(86, 2.0), 0.35, 0.2)

# ---- section A: indie-pop
RIFF = [
    [(0, 78), (0.5, 81), (1, 83), (2, 81), (2.5, 78), (3, 76)],
    [(0, 76), (0.5, 78), (1, 81), (2, 78), (3, 73)],
    [(0, 74), (0.5, 78), (1, 81), (2, 83), (2.5, 81), (3, 78)],
    [(0, 79), (1, 78), (1.5, 76), (2, 74), (3, 76)],
    [(0, 78), (1, 81), (2, 86)],
]
STRUM_PAT = [(0, True, 1.0), (1, True, 0.7), (1.5, False, 0.55), (2.5, False, 0.6), (3, True, 0.75), (3.5, False, 0.55)]
for b, ch in enumerate(SEC_A):
    for beat, down, v in STRUM_PAT:
        strum(t_of(b, beat), ch, down, v * 0.8, dur=0.9)
    for beat, m in RIFF[b]:
        add("lead", t_of(b, beat), pluck(m, 1.2, 0.85), 0.42, 0.3)
        if b >= 2:
            add("lead", t_of(b, beat), glock(m + 12, 1.0), 0.13, 0.35)
    r = ROOT[ch]
    for beat, m, d in [(0, r, 0.55), (1.5, r, 0.3), (2, r + 7, 0.55), (3, r, 0.3), (3.5, r + 12, 0.25)]:
        add("bass", t_of(b, beat), bass(m, d), 0.55)
    for beat in (0, 1.5, 2):
        if not (b == 0 and beat == 0):
            add("drums", t_of(b, beat), kick(), 0.85 if beat != 1.5 else 0.55)
    for beat in (1, 3):
        add("drums", t_of(b, beat), clap(), 0.45, 0.05)
    for s in range(16):
        add("drums", t_of(b, s * 0.25), shaker(0.9 if s % 2 else 0.5), 0.16, -0.4)
    for beat in (0.5, 1.5, 2.5, 3.5):
        add("drums", t_of(b, beat), hat_open(), 0.06, 0.4)
# fill into B (last 2 beats of bar 4)
for k in range(8):
    add("drums", t_of(4, 2 + k * 0.25), clap(), 0.12 + 0.03 * k, 0.05)
add("fx", t_of(5) - 1.2, riser(1.2), 0.25)

# ---- section B: warm, laid back
ARP = [0, 1, 2, 3, 4, 3, 2, 1]
for j, ch in enumerate(SEC_B):
    b = 5 + j
    voic = CH[ch]
    for m in voic[1:]:
        add("keys", t_of(b), epiano(m + 12, 2.4, 0.9), 0.17, -0.15)
    for m in voic[2:]:
        add("keys", t_of(b, 2.5), epiano(m + 12, 1.2, 0.5), 0.1, -0.15)
    for k, a in enumerate(ARP):
        add("gtr", t_of(b, k * 0.5), filt(pluck(voic[a] + 12, 1.0, 0.35), "low", 3500), 0.2, 0.45)
    r = ROOT[ch]
    for beat, m, d in [(0, r, 1.4), (2.5, r + 7, 0.5), (3.5, r + 12, 0.4)]:
        add("bass", t_of(b, beat), bass(m, d), 0.6)
    add("drums", t_of(b, 0), kick(True), 0.7)
    add("drums", t_of(b, 2.5), kick(True), 0.45)
    for beat in (1, 3):
        add("drums", t_of(b, beat), rim(), 0.22, 0.15)
    for s in range(8):
        add("drums", t_of(b, s * 0.5), shaker(0.8 if s % 2 else 0.4), 0.17, -0.4)
# sparse glock answer phrases
for b, phrase in [(6, [(0, 81), (0.5, 78), (1, 76)]), (8, [(0, 83), (1, 81)]),
                  (10, [(0, 81), (0.5, 78), (1, 76)]), (12, [(0, 76), (0.5, 78), (1.5, 81)])]:
    for beat, m in phrase:
        add("lead", t_of(b, beat + 2), glock(m, 1.4), 0.16, 0.3)
add("fx", t_of(13), cymbal(3.0), 0.12, -0.1)

# ---- section C: wind-down
for j, ch in enumerate(SEC_C):
    b = 13 + j
    voic = CH[ch]
    last = j == len(SEC_C) - 1
    for m in voic[1:]:
        add("keys", t_of(b), epiano(m + 12, 3.2 if not last else 4.0, 0.8), 0.16, -0.15)
    for k in range(4 if not last else 1):
        add("gtr", t_of(b, k), filt(pluck(voic[(k * 2) % len(voic)] + 12, 1.6, 0.3), "low", 3000), 0.2, 0.45)
    add("bass", t_of(b), bass(ROOT[ch], 2.3 if not last else 3.0), 0.5)
    if j in (3,):   # soft pulse returns under the CTA (40.2-42.6)
        for beat in (0, 2):
            add("drums", t_of(b, beat), kick(True), 0.5)
        add("drums", t_of(b, 3), rim(), 0.15, 0.15)
        for s in range(8):
            add("drums", t_of(b, s * 0.5), shaker(0.6), 0.09, -0.4)
    if last:
        strum(t_of(b), "Dmaj9", True, 0.7, bright=0.4, dur=2.6, pan=-0.2)
        for k, m in enumerate([78, 81, 85, 88]):
            add("lead", t_of(b, k * 0.5), glock(m, 1.8), 0.12, 0.3)

# ---------------------------------------------------------------- mix
def reverb_ir(dur=1.8, decay=3.0, seed=5):
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    ir = r.standard_normal((2, n)) * np.exp(-t * decay)
    ir[0] = filt(ir[0], "low", 6000)
    ir[1] = filt(ir[1], "low", 6000)
    return ir / np.sqrt((ir ** 2).sum(axis=1, keepdims=True))


IR = reverb_ir()
send = {"gtr": 0.22, "keys": 0.3, "lead": 0.32, "bass": 0.0, "drums": 0.08, "fx": 0.3}
level = {"gtr": 1.0, "keys": 1.0, "lead": 0.9, "bass": 0.6, "drums": 0.8, "fx": 0.8}
mix = np.zeros((2, N))
wet = np.zeros((2, N))
for k, x in bus.items():
    if k == "bass":
        x = np.vstack([filt(x[0], "low", 900), filt(x[1], "low", 900)])
    mix += x * level[k]
    wet += x * level[k] * send[k]
for c in range(2):
    mix[c] += fftconvolve(wet[c], IR[c])[:N] * 0.9
    mix[c] = filt(mix[c], "high", 30)

# gentle master: sidechain-free glue + soft clip, tail fade
mix /= np.percentile(np.abs(mix), 99.9) + 1e-9
mix = np.tanh(mix * 1.2) / np.tanh(1.2)
fade = int(1.2 * SR)
mix[:, -fade:] *= np.linspace(1, 0, fade) ** 1.5
mix *= 0.89
wavfile.write(out_path, SR, (mix.T * 32767).astype(np.int16))
print("wrote", out_path, f"{LENGTH:.1f}s")
