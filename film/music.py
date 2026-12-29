"""A small tune for the reel, made here so there is nothing to license.   python film/music.py out.wav seconds [bonk=1.3] [pop=4.2] [quiet=26.2:27.5]

Extra arguments put a sound at a second, or silence the tune between two."""
import sys, wave
import numpy as np
R, out, secs = 44100, sys.argv[1], float(sys.argv[2]); beat = 60 / 112; n = int(R * secs); mix = np.zeros(n + R * 2); rng = np.random.default_rng(4)
f = lambda m: 440 * 2 ** ((m - 69) / 12)
def put(t, s, g): i = int(t * R); s = s[:max(0, len(mix) - i)]; mix[i:i + len(s)] += g * s
def pluck(m, d=.5): t = np.arange(int(R * d)) / R; return (np.sin(2 * np.pi * f(m) * t) + .35 * np.sin(4 * np.pi * f(m) * t) + .12 * np.sin(8 * np.pi * f(m) * t)) * np.exp(-t * 8) * np.minimum(1, t * 400)
def bass(m): t = np.arange(int(R * .4)) / R; return np.tanh(1.6 * np.sin(2 * np.pi * f(m) * t)) * np.exp(-t * 5) * np.minimum(1, t * 200)
def kick(): t = np.arange(int(R * .22)) / R; return np.sin(2 * np.pi * (48 * t + 5 * (1 - np.exp(-t * 28)))) * np.exp(-t * 15)
def tick(): t = np.arange(int(R * .05)) / R; return np.diff(rng.normal(size=len(t) + 1)) * np.exp(-t * 90)
CH = [(48, (60, 64, 67, 71)), (45, (57, 60, 64, 67)), (41, (57, 60, 65, 69)), (43, (59, 62, 67, 69))]; TUNE = [0, None, 2, 1, None, 3, 2, None, 0, 1, None, 2, 3, None, 1, None]
for b in range(int(secs / beat) + 1):
    root, ch = CH[b // 4 % 4]; t = b * beat
    if b % 2 == 0: put(t, kick(), .55)
    put(t + beat / 2, tick(), .10); put(t, bass(root - 12 + (7 if b % 4 == 3 else 0)), .30)
    for h in range(4):
        k = TUNE[(b * 4 + h) % 16]
        if k is not None: put(t + h * beat / 4 + (.012 if h % 2 else 0), pluck(ch[k] + 12), .17)
def bonk(): t = np.arange(int(R * .3)) / R; return (np.sin(2 * np.pi * (210 * t + 6 * (1 - np.exp(-t * 40)))) + .5 * np.sin(2 * np.pi * 640 * t) * np.exp(-t * 40)) * np.exp(-t * 17)
def pop(): t = np.arange(int(R * .08)) / R; return np.sin(2 * np.pi * (520 * t + 2600 * t * t)) * np.exp(-t * 45)
cues = [a.split("=") for a in sys.argv[3:]]
for k, v in cues:
    if k == "quiet": a, b = (int(float(s) * R) for s in v.split(":")); w = np.ones(len(mix)); w[a:b] = 0; e = int(R * .02); mix *= np.convolve(w, np.ones(e) / e, "same")
for k, v in cues:
    if k in ("bonk", "pop"): put(float(v), bonk() if k == "bonk" else pop(), 1.1 if k == "bonk" else .3)
x = mix[:n]; x *= np.minimum(1, np.arange(n) / R * 4) * np.minimum(1, (n - np.arange(n)) / R / 1.8); x = np.tanh(x * 1.1); x *= .7 / abs(x).max()
with wave.open(out, "wb") as w: w.setparams((1, 2, R, n, "NONE", "")); w.writeframes((x * 32767).astype("<i2").tobytes())
