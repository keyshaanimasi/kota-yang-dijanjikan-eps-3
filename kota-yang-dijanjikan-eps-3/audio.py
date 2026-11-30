"""Synthesized music bed + SFX untuk cerita ini.
DIBUAT OTOMATIS oleh tools/generate_story.py — synth-nya sama seperti
"Kota yang Melarang Bernyanyi" (march Am-F-G-E, pad lembut di akhir).
Writes STEMS ONLY: music.wav dan sfx.wav (48 kHz mono).
Mixing dilakukan mix.py (musik -12 dB dari suara, SFX -6 dB).
"""
import numpy as np, wave

SR = 48000
DUR = 58.358
N = int(DUR * SR)
rng = np.random.default_rng(7)

def env(n, a=0.005, r=0.2, sus=None):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)

def lp_fast(x, cutoff):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / cutoff) ** 4); return np.fft.irfft(X, len(x)).astype(np.float32)

def hp_fast(x, cutoff):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 - 1 / (1 + (f / cutoff) ** 4); return np.fft.irfft(X, len(x)).astype(np.float32)

def place(buf, sig, t0, gain=1.0):
    i = int(t0 * SR); j = min(N, i + len(sig))
    if i < N and j > i: buf[i:j] += sig[: j - i] * gain

midi = lambda m: 440 * 2 ** ((m - 69) / 12)

# ---------------- music ----------------
music = np.zeros(N, np.float32)
BPM = 104; beat = 60 / BPM
prog = [(57, [57, 60, 64]), (53, [53, 57, 60]), (55, [55, 59, 62]), (52, [52, 56, 59])]  # Am F G E
def pluck(f, dur=0.35, bright=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum((bright ** k) * np.sin(2 * np.pi * f * (k + 1) * t) / (k + 1) for k in range(6))
    return (s * env(n, 0.003, dur * 0.35)).astype(np.float32)
def brass(fs, dur):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for f in fs:
        ph = 2 * np.pi * f * t + 0.003 * np.sin(2 * np.pi * 5 * t)
        s += sum(np.sin((k + 1) * ph) / (k + 1) ** 1.3 for k in range(8))
    a = np.minimum(1, t / 0.08) * np.minimum(1, (dur - t) / 0.15).clip(0)
    return lp_fast((s * a).astype(np.float32), 1800) / len(fs)
def drum(kind):
    if kind == "kick":
        n = int(0.35 * SR); t = np.arange(n) / SR; f = 50 + 90 * np.exp(-t * 30)
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)).astype(np.float32)
    n = int(0.18 * SR); t = np.arange(n) / SR
    s = rng.standard_normal(n) * np.exp(-t * 28) * 0.6 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 20) * 0.5
    return hp_fast(s.astype(np.float32), 300)

MUSIC_END = 56.633  # march berhenti di awal shot terakhir — lalu pad lembut
bar = 0; tt = 0.0
while tt < MUSIC_END:
    root, ch = prog[bar % 4]
    place(music, brass([midi(m) for m in ch], beat * 4 * 0.98), tt, 0.10)
    for b in range(4):
        tb = tt + b * beat
        if tb >= MUSIC_END: break
        place(music, drum("kick" if b % 2 == 0 else "snare"), tb, 0.55 if b % 2 == 0 else 0.32)
        place(music, pluck(midi(root - 12), 0.4, 0.4), tb, 0.35)
        place(music, pluck(midi(ch[(b + bar) % 3] + 12), 0.22, 0.6), tb + beat / 2, 0.13)
    if bar % 2 == 1:
        for k, m in enumerate([ch[0] + 12, ch[1] + 12, ch[2] + 12]):
            place(music, brass([midi(m)], beat * 0.45), tt + 2 * beat + k * beat * 0.5, 0.07)
    bar += 1; tt += beat * 4
i0 = int((MUSIC_END - 0.08) * SR); music[i0:] *= np.linspace(1, 0, N - i0) ** 8
def pad(fs, dur):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for f in fs:
        vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * t)
        s += np.sin(2 * np.pi * f * vib * t) + 0.4 * np.sin(2 * np.pi * f * 2 * vib * t)
    a = np.minimum(1, t / 0.6) * np.minimum(1, (dur - t) / 1.0).clip(0)
    return lp_fast((s * a).astype(np.float32), 900) / len(fs)
pad_dur = DUR - MUSIC_END
if pad_dur > 0.5:
    place(music, pad([midi(60), midi(64), midi(67)], pad_dur), MUSIC_END, 0.16)
    place(music, pad([midi(65), midi(69), midi(72)], pad_dur * 0.55), MUSIC_END + pad_dur * 0.45, 0.12)
    for k, m in enumerate([72, 76, 79, 81, 79, 76, 74, 72]):
        place(music, pluck(midi(m), 0.5, 0.5), MUSIC_END + 0.8 + k * 0.62, 0.10)

# ---------------- sfx ----------------
sfx = np.zeros(N, np.float32)
def noise(d): return rng.standard_normal(int(d * SR)).astype(np.float32)
def thunk(f0=90, d=0.3):
    n = int(d * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f0 * t * (1 + 0.6 * np.exp(-t * 40))) * np.exp(-t * 14) + lp_fast(noise(d), 1200) * np.exp(-t * 30) * 0.5).astype(np.float32)
def scrape(d=0.8):
    n = int(d * SR); t = np.arange(n) / SR
    s = noise(d) * (0.5 + 0.5 * np.sin(2 * np.pi * 13 * t)) * np.sin(np.pi * t / d)
    s = hp_fast(lp_fast(s, 5000), 1500)
    ring = np.sin(2 * np.pi * 1870 * t) * np.exp(-t * 3) * 0.2
    return (s * 0.6 + ring).astype(np.float32)
def ting():
    n = int(1.2 * SR); t = np.arange(n) / SR
    return (sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in [(2093, 4), (3136, 6), (4186, 8)]) * 0.3).astype(np.float32)
def sting():
    n = int(2.0 * SR); t = np.arange(n) / SR
    low = np.sin(2 * np.pi * 41 * t) * np.exp(-t * 1.5) * 0.8
    hit = lp_fast(noise(2.0), 900) * np.exp(-t * 6) * 0.5
    stab = brass([midi(45), midi(48), midi(51)], 1.4); s = low + hit; s[: len(stab)] += stab * 0.9 * np.exp(-np.arange(len(stab)) / SR * 2)
    return s.astype(np.float32)
def creak(d=0.6, f0=140):
    n = int(d * SR); t = np.arange(n) / SR
    rate = f0 * (1 + 0.35 * np.sin(2 * np.pi * 1.3 * t / d))
    ph = np.cumsum(rate) / SR; pulses = (np.mod(ph, 1) < 0.08).astype(np.float32)
    s = lp_fast(pulses * (0.6 + 0.4 * rng.random(n).astype(np.float32)), 2200) * np.sin(np.pi * t / d)
    return hp_fast(s, 200) * 2.5
def whoosh(d=0.5):
    n = int(d * SR); t = np.arange(n) / SR
    return (lp_fast(noise(d), 1500) * np.sin(np.pi * t / d) ** 2 * 0.6).astype(np.float32)
def choir_note(d=1.4):
    n = int(d * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for f in [523.25, 659.25, 783.99]:
        vib = 1 + 0.005 * np.sin(2 * np.pi * 5.0 * t)
        s += np.sin(2 * np.pi * f * vib * t)
    a = np.minimum(1, t / 0.15) * np.minimum(1, (d - t) / 0.4).clip(0)
    return lp_fast((s * a).astype(np.float32), 2400) / 3

F = lambda f: f / 30
place(sfx, whoosh(0.5), F(0), 0.4)           # awal shot hook
place(sfx, whoosh(0.5), F(38), 0.4)           # awal shot s2
place(sfx, whoosh(0.5), F(218), 0.4)           # awal shot s3
place(sfx, whoosh(0.5), F(283), 0.4)           # awal shot s4
place(sfx, whoosh(0.5), F(345), 0.4)           # awal shot s5
place(sfx, whoosh(0.5), F(409), 0.4)           # awal shot s6
place(sfx, whoosh(0.5), F(462), 0.4)           # awal shot s7
place(sfx, whoosh(0.5), F(549), 0.4)           # awal shot s8
place(sfx, whoosh(0.5), F(618), 0.4)           # awal shot s9
place(sfx, whoosh(0.5), F(749), 0.4)           # awal shot s10
place(sfx, whoosh(0.5), F(839), 0.4)           # awal shot s11
place(sfx, whoosh(0.5), F(922), 0.4)           # awal shot s12
place(sfx, whoosh(0.5), F(988), 0.4)           # awal shot s13
place(sfx, whoosh(0.5), F(1110), 0.4)           # awal shot s14
place(sfx, whoosh(0.5), F(1196), 0.4)           # awal shot s15
place(sfx, whoosh(0.5), F(1326), 0.4)           # awal shot s16
place(sfx, whoosh(0.5), F(1385), 0.4)           # awal shot s17
place(sfx, whoosh(0.5), F(1437), 0.4)           # awal shot s18
place(sfx, whoosh(0.5), F(1533), 0.4)           # awal shot s19
place(sfx, whoosh(0.5), F(1699), 0.4)           # awal shot akhir
place(sfx, ting(), F(120), 0.55)               # tengah shot ke-2
place(sfx, choir_note(2.0), F(1326), 0.8)      # malam: paduan suara
place(sfx, creak(0.8, 90), F(1356), 0.9)       # pintu terbuka
place(sfx, sting(), MUSIC_END, 0.85)          # sting shot terakhir
place(sfx, ting(), MUSIC_END, 0.7)            # lonceng akhir

def write_wav(path, x):
    peak = float(np.max(np.abs(x)))
    if peak > 0.95:
        x = x * (0.95 / peak)
        print(f"  note: {path} peak {peak:.2f} scaled to 0.95 to avoid clipping")
    pcm = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    return float(np.max(np.abs(x))), float(np.sqrt(np.mean(x ** 2)))

mp, mr = write_wav("music.wav", music)
sp, sr = write_wav("sfx.wav", sfx)
print(f"music.wav peak={mp:.3f} rms={mr:.4f}")
print(f"sfx.wav   peak={sp:.3f} rms={sr:.4f}")
print(f"dur={DUR:.3f}s frames={int(DUR*30)}")
