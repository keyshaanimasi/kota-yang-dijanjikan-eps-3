#!/usr/bin/env python3
"""Generate story.js + audio.py + PLAN.md from work/phrases.json.

Satu perintah di balik workflow satu perintah: dari frasa yang sudah
di-timing (timing.py), buat rencana shot, kamera, tokoh, dan musik/SFX
otomatis — semua pakai pola yang sudah terbukti di "Kota yang Melarang
Bernyanyi" (bukan pola baru dari nol).

Usage:
  python3 generate_story.py --project <dir> --judul "Judul Cerita" \
      --dunia kota --tokoh "penyanyi,mayor,pedagang"

Aturan:
- Satu shot per frasa; frasa < 1,2 dtk digabung ke shot sebelumnya
  (kalau shot itu masih < 6 dtk). Shot pertama = hook, terakhir = akhir.
- Cahaya: paruh pertama siang, seperempat berikut golden, sisanya malam.
- Kamera: pola A (close-up tokoh -> wide), B (wide -> dorong masuk),
  C (dua tokoh, geser pelan), bergantian. Shot terakhir dorong + roll -3.
- Tokoh pertama = tokoh utama di tengah panggung (-0.9, DECK, 0.4);
  tokoh lain di kiri/kanan dalam depth. 'mayor' selalu di kanan (1.1, -0.7).
- Musik: march Am-F-G-E sampai shot terakhir, lalu pad lembut.
  SFX: whoosh tiap awal shot, ting di tengah, sting + choir di malam.
"""
import argparse, json, math, os, re, sys

FPS = 30
VALID_TOKOH = ["pedagang", "ibuPasar", "guru", "anakSekolah", "kakek", "nenek",
               "satpam", "pakRT", "penyanyi", "petani", "mayor", "child",
               "civA", "civB", "civC", "workA", "workB", "legion", "old", "toga"]
DUNIA = {"kota": "bangunKota", "pasar": "bangunPasar",
         "sekolah": "bangunSekolah", "desa": "bangunDesa"}


def merge_shots(phrases):
    """Frasa -> shot: [{phrases, a (frame), b (frame), text}]."""
    shots = []
    for ph in phrases:
        a, b = int(round(ph["s"] * FPS)), int(round(ph["e"] * FPS))
        dur = (b - a) / FPS
        if shots and dur < 1.2 and (shots[-1]["b"] - shots[-1]["a"]) / FPS < 6:
            shots[-1]["phrases"].append(ph)
            shots[-1]["b"] = b
        else:
            shots.append({"phrases": [ph], "a": a, "b": b})
    # shot tidak boleh mulai sebelum frasa pertama dan harus menutup durasi
    for i, s in enumerate(shots):
        s["text"] = " ".join(p["text"] for p in s["phrases"])
        s["id"] = "hook" if i == 0 else ("akhir" if i == len(shots) - 1 else f"s{i + 1}")
    return shots


def assign_lights(shots):
    n = len(shots)
    for i, s in enumerate(shots):
        f = i / max(n, 1)
        s["light"] = "day" if f < 0.5 else ("golden" if f < 0.75 else "night")
    return shots


def cam_keys(pattern, a, b):
    """Kunci kamera per pola — posisi teruji dari proyek Kota (panggung 0, DECK, -0.5)."""
    d = max(b - a, 30)
    if pattern == "A":  # close-up tokoh -> wide
        return [
            {"f": a, "pos": [-1.6, 7.55, 3.4], "look": [-0.9, 7.45, 0.4], "fov": 34},
            {"f": a + int(d * 0.35), "pos": [-2.2, 7.6, 4.2], "look": [-0.9, 7.4, 0.2], "fov": 36},
            {"f": b - 20, "pos": [-7.5, 9.0, 9.0], "look": [0, 6.9, -2.5], "fov": 44},
            {"f": b, "pos": [-8.0, 9.1, 9.4], "look": [0, 6.9, -2.5], "fov": 45},
        ]
    if pattern == "B":  # wide -> dorong masuk
        return [
            {"f": a, "pos": [-8.5, 8.2, 8.5], "look": [0, 6.9, -4], "fov": 42},
            {"f": a + int(d * 0.5), "pos": [-6.0, 7.9, 7.0], "look": [0.5, 6.9, -3], "fov": 41},
            {"f": b, "pos": [-5.5, 7.9, 6.8], "look": [0.5, 6.9, -3], "fov": 40},
        ]
    # C: dua tokoh, geser pelan
    return [
        {"f": a, "pos": [-3.2, 7.7, 4.6], "look": [0, 7.2, -0.8], "fov": 38},
        {"f": a + int(d * 0.5), "pos": [-3.6, 7.7, 5.0], "look": [0, 7.2, -1.2], "fov": 37},
        {"f": b, "pos": [-2.4, 7.6, 3.6], "look": [0, 7.4, -0.5], "fov": 32},
    ]


def js_num(x):
    return str(int(x)) if float(x) == int(x) else f"{x:.2f}"


def fmt_key(k):
    roll = f", roll: {k['roll']}" if "roll" in k else ""
    return ("{ f: %d, pos: [%s], look: [%s], fov: %s%s }" % (
        k["f"], ", ".join(js_num(v) for v in k["pos"]),
        ", ".join(js_num(v) for v in k["look"]), js_num(k["fov"]), roll))


LIGHTS_JS = """// ---------- lights ----------
export const LIGHTS = {
  day: { az: 140, el: 46, sky: '#c4d6f2', ground: '#8a8262', hemi: 1.15, sun: '#fff1dc', sunI: 2.5, fog: '#cadcf0', fogNear: 70, fogFar: 900,
    skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.1, waterDeep: '#2c6c8c', waterShal: '#5aaec4', glint: '#effaff', vig: 0.2, shadowExt: 18 },
  golden: { az: 8, el: 9, sky: '#9a90c8', ground: '#6a4c40', hemi: 1.0, sun: '#ffb46c', sunI: 2.9, fog: '#f0b88c', fogNear: 60, fogFar: 760,
    skyTop: '#6f6eb0', skyHor: '#ffc27e', sunDisc: '#fff0c8', sunSize: 0.0035, sat: 1.12, gain: '#fff2e2', waterDeep: '#3d5a86', waterShal: '#d99a6e',
    glint: '#ffe2a8', vig: 0.26, shadowExt: 18 },
  night: { az: 210, el: 32, sky: '#232c4a', ground: '#2a2a38', hemi: 0.75, sun: '#9fb4ff', sunI: 1.3, fog: '#232c4a', fogNear: 60, fogFar: 700,
    skyTop: '#0e1430', skyHor: '#3a4a7a', sunDisc: '#f4ead0', sunSize: 0.004, sat: 1.05, waterDeep: '#1c2a44', waterShal: '#3a5a7a',
    glint: '#cfe0ff', vig: 0.3, shadowExt: 18 },
};
export const lightFor = (S, f) => {
  const L = { ...LIGHTS[S.light] };
  if (S.id === 'hook') L.shadowExt = lerp(8, 45, smooth(ramp(f, 14, 58)));
  return L;
};"""

HELPERS_JS = """
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
const q = (x, n = 2) => Math.round(x * 10 ** n) / 10 ** n;
const blinkAt = (f, seed) => { const per = 38 + (seed * 17) % 31, ph = (f + seed * 13) % per; return ph < 2 ? 0.5 : ph < 4 ? 1 : 0; };
const singBob = (f, seed) => q(0.02 * Math.sin(f * 0.32 + seed), 3);
const R = (T, who, o, pos, extra = {}) => ({ key: who + JSON.stringify(o), draw: (p) => T.romanFront(p, who, o), x: pos[0], y: pos[1], z: pos[2], ...extra });
const MAYOR = [0, DECK, -0.5];
"""


def build_story_js(judul, dunia, tokoh, shots, total, phrases_comment, cliffhanger=False):
    hero = tokoh[0]
    others = [t for t in tokoh[1:] if t != "mayor"]
    has_mayor = "mayor" in tokoh and hero != "mayor"
    n = len(shots)
    night_start = next((s["a"] for s in shots if s["light"] == "night"), total + 100)
    last_a = shots[-1]["a"]

    shots_js = ",\n  ".join(
        "{ id: '%s', a: %d, b: %d, light: '%s' }" % (s["id"], s["a"], s["b"], s["light"])
        for s in shots)
    # kamera: pola A, B, C bergantian; shot terakhir roll -3
    patterns = ["A", "B", "C"]
    cams_lines = []
    for i, s in enumerate(shots):
        keys = cam_keys(patterns[i % 3], s["a"], s["b"])
        if i == n - 1:
            keys[-1]["roll"] = -3
        cams_lines.append("  %s: [\n    %s,\n  ]," % (
            s["id"], ",\n    ".join(fmt_key(k) for k in keys)))
    cams_js = "\n".join(cams_lines)

    # tokoh: posisi pentas (rapat, dalam depth, jangan di depan kamera)
    pos_lain = [[-2.2, -1.7], [0.9, -1.7], [-1.6, -2.8], [1.6, -2.8]]
    cases = []
    for i, s in enumerate(shots):
        lines = []
        last = i == n - 1
        # SERIES: episode biasa berakhir cliffhanger (kaget + tegang), bukan senyum.
        # Hanya episode terakhir musim yang berakhir resolusi (senyum).
        if last and cliffhanger:
            hero_expr, arms, bob = "shock", "L: 'cheek', R: 'hang', ", "bob: 0"
        elif last:
            hero_expr, arms, bob = "smile", "L: 'up', R: 'up', ", "bob: singBob(f, 11)"
        elif i == 0:
            hero_expr, arms, bob = ("sing" if hero == "penyanyi" else "neutral"), "L: 'up', R: 'up', ", "bob: singBob(f, 11)"
        else:
            hero_expr, arms, bob = "neutral", "L: 'hang', R: 'hang', ", "bob: 0"
        scale = ", { s: 0.75 }" if hero in ("anakSekolah", "child") else ""
        lines.append(
            "      folk('%s', { seed: 11, expr: '%s', %s%s }, [-0.9, DECK, 0.4]%s);"
            % (hero, hero_expr, arms, bob, scale))
        if has_mayor:
            mexpr = "stern" if i == 0 else ("nervous" if (last and cliffhanger) else ("smile" if last else "neutral"))
            lines.append(
                "      mayor({ expr: '%s', L: 'hang', R: 'hang', look: 0.3 }, [1.1, DECK, -0.7]);" % mexpr)
        for j, t in enumerate(others):
            p = pos_lain[j % len(pos_lain)]
            if last and cliffhanger:
                oexpr, oarms = "nervous", "L: 'cheek', R: 'hang'"
            elif last:
                oexpr, oarms = "smile", "L: 'wave', R: 'hang', wv: q(f * 0.4, 1)"
            else:
                oexpr, oarms = "neutral", "L: 'hang', R: 'hang'"
            oscale = ", { s: 0.75 }" if t in ("anakSekolah", "child") else ""
            lines.append(
                "      folk('%s', { seed: %d, expr: '%s', %s }, [%s, DECK, %s]%s);"
                % (t, 21 + j, oexpr, oarms, js_num(p[0]), js_num(p[1]), oscale))
        cases.append("    case '%s': {\n%s\n      break;\n    }" % (s["id"], "\n".join(lines)))

    # efek: not musik dari tokoh utama di awal tiap shot + daun di siang
    fx_lines = []
    for s in shots:
        fx_lines.append(
            "  if (S.id === '%s') push(note(f, %d, -0.9, DECK + 2.3, 0.7, 110, '#2a4a7a', T));"
            % (s["id"], s["a"] + 5))
        if s["light"] == "day":
            fx_lines.append(
                "  if (S.id === '%s') for (let i = 0; i < 3; i++) { const t = ((f - %d) * 0.012 + i / 3) %% 1;"
                " out.push(FX('leaf' + i, (p) => T.fxLeaf(p, ['#d9822b', '#c4452c', '#e6b13a'][i %% 3]),"
                " [-6 + t * 10, DECK + 3.0 - t * 2.6, -1.5 + i * 0.5], 0.12, { roll: q(t * 8 + i, 1) })); }"
                % (s["id"], s["a"]))

    return """// Shot plan untuk "__JUDUL__" — DIBUAT OTOMATIS oleh tools/generate_story.py.
// Dunia: __DUNIA__ (presets/dunia-indonesia.js). Tokoh: __TOKOH__.
// Frasa (s): __PHRASES_COMMENT__
// Kalau mau ubah: edit work/PLAN.md dulu, lalu sesuaikan file ini,
// render stills, cek sheet — jangan langsung render penuh.
export const FPS = 30, TOTAL = __TOTAL__, DECK = 6;
export const SHOTS = [
  __SHOTS_JSON__,
];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
__HELPERS__
__LIGHTS__

// ---------- cameras ----------
// Panggung di sekitar (0, DECK, -0.5); kamera di selatan (z +), melihat ke utara (z -).
const CAMS = {
__CAMS_JSON__
};
const KICKS = [{ f: __LAST_A__, a: 0.05 }];
export const camAt = (f) => {
  const S = shotAt(f), K = CAMS[S.id];
  let c;
  if (f <= K[0].f) c = { ...K[0] };
  else if (f >= K[K.length - 1].f) c = { ...K[K.length - 1] };
  else for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    c = { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 7) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 7); c.look = [c.look[0], c.look[1] + s * 3, c.look[2] + s * 2]; c.roll = (c.roll || 0) + s * 20; } }
  // flash putih saat lompat waktu ke malam
  c.flash = f >= __NIGHT_START__ && f < __NIGHT_START__ + 6 ? (1 - (f - __NIGHT_START__) / 6) * 0.85 : 0;
  c.shadowAt = [0, DECK, -1];
  return c;
};

// ---------- lens ----------
export const dofAt = (f) => {
  const S = shotAt(f), C = camAt(f);
  const focus = S.id === 'hook' ? [-0.9, 7.45, 0.4] : [0, 7.0, -2];
  return { focus: dist(C.pos, focus), cinf: 10 };
};

// ---------- world state ----------
export const worldAt = (f) => {
  const S = shotAt(f);
  const night = S.light === 'night';
  let doors = 0;
  if (f >= __NIGHT_START__) doors = smooth(ramp(f, __NIGHT_START__, __NIGHT_START__ + 60));
  return { night, doors, sign: 0, tear: 0, helmet: null };
};

// ---------- actors (2D cards) ----------
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const tint = S.light === 'golden' ? '#ffe2c8' : S.light === 'night' ? '#d8dcf0' : '#ffffff';
  const mayor = (o, pos = MAYOR, extra = {}) => out.push(R(T, 'mayor', { seed: 3, blink: blinkAt(f, 3), ...o }, pos, { tint, ...extra }));
  const folk = (who, o, pos, extra = {}) => out.push(R(T, who, { seed: o.seed || 11, blink: blinkAt(f, o.seed || 11), ...o }, pos, { tint, ...extra }));
  switch (S.id) {
__ACTORS_CASES__
  }
  return out;
};

// ---------- 2D effects ----------
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
const note = (f, f0, x, y, z, dur, col, T) => {
  const t = q(clamp((f - f0) / dur), 2);
  if (t <= 0 || t >= 1) return null;
  return FX('note' + f0 + x, (p) => T.fxNote(p, (f0 / 10) % 2 < 1 ? 0 : 1, col), [x, y + t * 1.6, z], 0.45);
};
export const fxAt = (f, T) => {
  const S = shotAt(f), out = [];
  const push = (e) => { if (e) out.push(e); };
__FX_LINES__
  return out;
};
""".replace("__JUDUL__", judul).replace("__DUNIA__", dunia).replace("__TOKOH__", ", ".join(tokoh)) \
    .replace("__PHRASES_COMMENT__", phrases_comment).replace("__TOTAL__", str(total)) \
    .replace("__SHOTS_JSON__", shots_js).replace("__HELPERS__", HELPERS_JS) \
    .replace("__LIGHTS__", LIGHTS_JS).replace("__CAMS_JSON__", cams_js) \
    .replace("__LAST_A__", str(last_a)).replace("__NIGHT_START__", str(night_start)) \
    .replace("__ACTORS_CASES__", "\n".join(cases)).replace("__FX_LINES__", "\n".join(fx_lines))


def build_audio_py(dur, music_end, cues):
    """audio.py stem (music.wav + sfx.wav) — synth dari proyek Kota, cue diganti generik."""
    cue_lines = "\n".join(cues)
    return f'''"""Synthesized music bed + SFX untuk cerita ini.
DIBUAT OTOMATIS oleh tools/generate_story.py — synth-nya sama seperti
"Kota yang Melarang Bernyanyi" (march Am-F-G-E, pad lembut di akhir).
Writes STEMS ONLY: music.wav dan sfx.wav (48 kHz mono).
Mixing dilakukan mix.py (musik -12 dB dari suara, SFX -6 dB).
"""
import numpy as np, wave

SR = 48000
DUR = {dur:.3f}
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

MUSIC_END = {music_end:.3f}  # march berhenti di awal shot terakhir — lalu pad lembut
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
{cue_lines}

def write_wav(path, x):
    peak = float(np.max(np.abs(x)))
    if peak > 0.95:
        x = x * (0.95 / peak)
        print(f"  note: {{path}} peak {{peak:.2f}} scaled to 0.95 to avoid clipping")
    pcm = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    return float(np.max(np.abs(x))), float(np.sqrt(np.mean(x ** 2)))

mp, mr = write_wav("music.wav", music)
sp, sr = write_wav("sfx.wav", sfx)
print(f"music.wav peak={{mp:.3f}} rms={{mr:.4f}}")
print(f"sfx.wav   peak={{sp:.3f}} rms={{sr:.4f}}")
print(f"dur={{DUR:.3f}}s frames={{int(DUR*30)}}")
'''


def build_plan_md(judul, dunia, tokoh, shots, total, duration, series_info=None):
    rows = []
    for i, s in enumerate(shots):
        pat = ["A (close-up -> wide)", "B (wide -> dorong masuk)", "C (dua tokoh, geser)"][i % 3]
        rows.append("| %s | %d-%d | %.1f-%.1f dtk | %s | %s | %s |" % (
            s["id"], s["a"], s["b"], s["a"] / 30, s["b"] / 30, s["text"], s["light"], pat))
    series_lines = ""
    if series_info:
        cliff = series_info.get("cliffhanger_text") or "-"
        akhir = "RESOLUSI (senyum, akhir musim)" if series_info.get("terakhir") else "CLIFFHANGER (kaget + tegang, sambung ke episode berikut)"
        series_lines = """
- Series: **%s**, Episode **%d** — %s
- Akhir episode: **%s**. Teaser episode berikut: "%s"
- Tokoh & dunia DIKUNCI dari bible series — jangan ganti di episode ini.
""" % (series_info["series"], series_info["episode"], series_info.get("ringkasan", ""),
       akhir, cliff)
    return """# PLAN — %s

- Durasi: %.2f dtk, %d frame (30 fps). Dunia: **%s**. Tokoh: **%s**.
%s- Dibuat otomatis oleh `tools/generate_story.py` dari `work/phrases.json`
  (timing.py v2 Bahasa Indonesia). Kalau ada shot yang terasa salah,
  ubah di sini dulu, lalu sesuaikan `web/story.js` + `audio.py`.

| Shot | Frame | Waktu | Frasa | Cahaya | Kamera |
|---|---|---|---|---|---|
%s

## Aturan pentas (dari skill — jangan dilanggar)
- Panggung di (0, DECK, -0.5); kamera selatan (z +), melihat utara (z -).
- Frame cuma ~2 m lebar di jarak 5 m — tokoh rapat dalam depth (z -3..+1).
- Rumah/kios/pohon tidak boleh di antara kamera dan panggung.
""" % (judul, duration, total, dunia, ", ".join(tokoh), series_lines, "\n".join(rows))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--judul", required=False, default=None)
    ap.add_argument("--dunia", default="kota", choices=list(DUNIA))
    ap.add_argument("--tokoh", default="penyanyi,mayor")
    ap.add_argument("--phrases", default=None, help="path phrases.json (default <project>/work/phrases.json)")
    ap.add_argument("--series", default=None, help="path bible series JSON (lihat presets/bible-contoh.json)")
    ap.add_argument("--episode", type=int, default=None, help="nomor episode dari bible")
    a = ap.parse_args()
    series_info = None
    if a.series:
        if a.episode is None:
            sys.exit("--series butuh --episode <nomor>")
        with open(a.series, encoding="utf-8") as fh:
            bible = json.load(fh)
        eps = [e for e in bible.get("episode", []) if e.get("n") == a.episode]
        if not eps:
            sys.exit(f"episode {a.episode} tidak ada di bible {a.series}")
        ep = eps[0]
        a.dunia = bible.get("dunia", a.dunia)
        a.tokoh = ",".join(bible.get("tokoh", []))
        a.judul = "%s Eps %d — %s" % (bible.get("series", "Series"), a.episode, ep.get("judul", ""))
        series_info = {"series": bible.get("series", ""), "episode": a.episode,
                       "ringkasan": ep.get("ringkasan", ""),
                       "cliffhanger_text": ep.get("cliffhanger", ""),
                       "terakhir": bool(ep.get("terakhir", False))}
    if not a.judul:
        sys.exit("wajib: --judul (atau --series + --episode)")
    tokoh = [t.strip() for t in a.tokoh.split(",") if t.strip()]
    for t in tokoh:
        if t not in VALID_TOKOH:
            sys.exit(f"tokoh tidak dikenal: {t} (lihat presets/KATALOG.md)")
    pj = a.phrases or os.path.join(a.project, "work", "phrases.json")
    with open(pj, encoding="utf-8") as fh:
        data = json.load(fh)
    phrases = data["phrases"]
    total = data["frames30"]
    duration = data["duration"]
    shots = assign_lights(merge_shots(phrases))
    comment = " | ".join("%.2f-%.2f \"%s\"" % (p["s"], p["e"], p["text"]) for p in phrases)
    cliffhanger = bool(series_info and not series_info["terakhir"])
    story = build_story_js(a.judul, a.dunia, tokoh, shots, total, comment, cliffhanger=cliffhanger)
    with open(os.path.join(a.project, "web", "story.js"), "w", encoding="utf-8") as fh:
        fh.write(story)
    # audio: whoosh tiap awal shot, ting di tengah shot ke-2, sting + choir di malam
    cues = []
    for s in shots:
        cues.append("place(sfx, whoosh(0.5), F(%d), 0.4)           # awal shot %s" % (s["a"], s["id"]))
    if len(shots) >= 2:
        mid = (shots[1]["a"] + shots[1]["b"]) // 2
        cues.append("place(sfx, ting(), F(%d), 0.55)               # tengah shot ke-2" % mid)
    night = next((s for s in shots if s["light"] == "night"), None)
    if night:
        cues.append("place(sfx, choir_note(2.0), F(%d), 0.8)      # malam: paduan suara" % night["a"])
        cues.append("place(sfx, creak(0.8, 90), F(%d), 0.9)       # pintu terbuka" % (night["a"] + 30))
    cues.append("place(sfx, sting(), MUSIC_END, 0.85)          # sting shot terakhir")
    cues.append("place(sfx, ting(), MUSIC_END, 0.7)            # lonceng akhir")
    music_end = shots[-1]["a"] / 30
    with open(os.path.join(a.project, "audio.py"), "w", encoding="utf-8") as fh:
        fh.write(build_audio_py(duration, music_end, cues))
    with open(os.path.join(a.project, "work", "PLAN.md"), "w", encoding="utf-8") as fh:
        fh.write(build_plan_md(a.judul, a.dunia, tokoh, shots, total, duration, series_info))
    with open(os.path.join(a.project, "work", "shots.json"), "w", encoding="utf-8") as fh:
        json.dump([{"id": s["id"], "a": s["a"], "b": s["b"], "light": s["light"]} for s in shots], fh, indent=1)
    if series_info:
        with open(os.path.join(a.project, "work", "series.json"), "w", encoding="utf-8") as fh:
            json.dump(series_info, fh, indent=1, ensure_ascii=False)
    print(f"ok: {len(shots)} shot, {total} frame, {duration:.2f} dtk")
    for s in shots:
        print(f"  {s['id']:6s} {s['a']:5d}-{s['b']:5d} {s['light']:6s} {s['text'][:60]}")


if __name__ == "__main__":
    main()
