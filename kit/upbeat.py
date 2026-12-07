"""Original upbeat track (numpy, no licensing): 118 BPM, C–G–Am–F, kick/clap/hats, pluck arps, driving bass."""
import numpy as np, soundfile as sf
from scipy.signal import lfilter
SR = 44100; BPM = 118; beat = 60 / BPM; bar = 4 * beat; DUR = 140.0
n = int(DUR * SR); L = np.zeros(n); R = np.zeros(n); rng = np.random.default_rng(11)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
prog = [[60, 64, 67, 72], [59, 62, 67, 71], [57, 60, 64, 69], [57, 60, 65, 69]]  # C G/B Am F
roots = [36, 43, 45, 41]
def add(sig, start, pan=0.0, gain=1.0):
    i = int(start * SR)
    if i >= n: return
    j = min(n, i + len(sig)); s = sig[:j - i] * gain
    L[i:j] += s * (1 - pan) * 0.7; R[i:j] += s * (1 + pan) * 0.7
def tt(d): return np.arange(int(d * SR)) / SR
nbars = int(DUR / bar) + 1
for b in range(nbars):
    t0 = b * bar; ch = prog[b % 4]; rt = roots[b % 4]
    # warm pad, quiet
    d = bar + 0.3; t = tt(d); env = np.minimum(1, t / 0.3) * np.minimum(1, np.maximum(0, (d - t) / 0.3))
    for k, m in enumerate(ch[:3]):
        s = sum(np.sin(2 * np.pi * hz(m) * (1 + dt) * t) for dt in (-0.004, 0.004)) / 2
        add(s * env * 0.035, t0, pan=(k - 1) * 0.4)
    # pluck arpeggio in 16ths
    arp = [ch[0], ch[1], ch[2], ch[3], ch[2], ch[1]]
    for s16 in range(16):
        m = arp[s16 % len(arp)] + 12
        t = tt(0.35); env = np.exp(-t * 14) * (1 - np.exp(-t * 400))
        sq = np.sign(np.sin(2 * np.pi * hz(m) * t)) * 0.3 + np.sin(2 * np.pi * hz(m) * t)
        add(sq * env * (0.05 if s16 % 4 == 0 else 0.035), t0 + s16 * beat / 4, pan=0.35 if s16 % 2 else -0.35)
    # bass: driving 8ths, octave pop on the offbeats
    for e in range(8):
        m = rt + (12 if e % 2 else 0)
        t = tt(beat / 2 * 0.95); env = np.exp(-t * 6) * (1 - np.exp(-t * 300))
        s = np.sin(2 * np.pi * hz(m) * t) + 0.3 * np.sin(4 * np.pi * hz(m) * t)
        add(s * env * 0.15, t0 + e * beat / 2)
# drums
for i in range(int(DUR / beat)):
    ts = i * beat
    t = tt(0.35); f = 45 + 110 * np.exp(-t * 35)            # kick, four on the floor
    add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 10) * 0.42, ts)
    if i % 2 == 1:                                         # clap on 2 and 4
        t = tt(0.25); nz = rng.standard_normal(len(t)); nz -= np.convolve(nz, np.ones(3) / 3, 'same')
        env = np.exp(-t * 18) * (1 + 0.6 * (np.sin(2 * np.pi * 90 * t) > 0))
        add(nz * env * 0.12, ts)
    for q in range(4):                                     # 16th hats, open on the off-beat
        d = 0.18 if q == 2 else 0.05; t = tt(d)
        nz = rng.standard_normal(len(t)); nz -= np.convolve(nz, np.ones(4) / 4, 'same')
        add(nz * np.exp(-t * (20 if q == 2 else 80)) * (0.05 if q == 2 else 0.025), ts + q * beat / 4, pan=0.25)
# light sidechain pump from the kick
ph = (np.arange(n) / SR) % beat
pump = 0.65 + 0.35 * np.minimum(1, ph / (beat * 0.45))
L *= pump; R *= pump
a = np.exp(-2 * np.pi * 9000 / SR)
L = lfilter([1 - a], [1, -a], L); R = lfilter([1 - a], [1, -a], R)
m = np.stack([L, R], 1); m /= np.abs(m).max() / 0.8
sf.write('/home/claude/vid/music/upbeat.wav', m.astype(np.float32), SR)
print('ok')
