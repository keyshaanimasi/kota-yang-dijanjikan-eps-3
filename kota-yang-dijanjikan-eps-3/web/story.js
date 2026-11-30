// Shot plan untuk "Kota yang Dijanjikan Eps 3 — Harga di Pasar" — DIBUAT OTOMATIS oleh tools/generate_story.py.
// Dunia: kota (presets/dunia-indonesia.js). Tokoh: pedagang, mayor, pakRT, satpam, guru.
// Frasa (s): 0.00-1.01 "Pagi di pasar," | 1.26-3.45 "papan harga berubah lebih cepat dari cuaca." | 3.96-4.52 "Cabai naik," | 4.84-5.49 "bawang naik," | 5.87-6.75 "telur ikut naik." | 7.28-8.92 "Yang tidak naik cuma gaji." | 9.44-11.15 "Ibu pasar menawar setengah jam," | 11.50-13.20 "pedagang mengalah setengah untung ," | 13.62-15.00 "sisanya tinggal senyum." | 15.41-17.73 "Katanya, harga naik karena cuaca." | 18.30-20.17 "Katanya, karena BBM." | 20.60-22.08 "Katanya, karena..." | 22.46-23.52 "ya pokoknya naik." | 24.07-24.63 "Guru lewat," | 24.96-26.15 "menghitung uang belanja," | 26.36-27.47 "lalu menghitung lagi." | 27.98-30.31 "Katanya, gaji guru naik tahun depan." | 30.75-32.48 "Tahun depannya tahun depan lagi." | 32.93-35.13 "Pak RT mencatat harga di buku kecilnya." | 35.55-36.66 "Bukunya sudah penuh." | 37.01-38.35 "Harganya belum turun." | 38.73-39.65 "Wali kota datang," | 39.88-41.66 "bilang belanja secukupnya saja." | 42.05-42.71 "Kalau mahal," | 42.86-43.78 "tanam sendiri di pot." | 44.19-45.81 "Ibu pasar menanam cabai di pot," | 46.17-47.56 "potnya dicolong tetangga." | 47.89-49.39 "Pedagang menempel pengumuman:" | 49.84-50.72 "harga boleh naik," | 51.10-52.76 "tapi senyum tetap gratis." | 53.13-53.49 "Besok," | 53.74-54.49 "ada pengumuman:" | 54.99-56.15 "pasar akan dipindah..." | 56.62-58.13 "ke tempat yang lebih jauh."
// Kalau mau ubah: edit work/PLAN.md dulu, lalu sesuaikan file ini,
// render stills, cek sheet — jangan langsung render penuh.
export const FPS = 30, TOTAL = 1751, DECK = 6;
export const SHOTS = [
  { id: 'hook', a: 0, b: 30, light: 'day' },
  { id: 's2', a: 38, b: 203, light: 'day' },
  { id: 's3', a: 218, b: 268, light: 'day' },
  { id: 's4', a: 283, b: 335, light: 'day' },
  { id: 's5', a: 345, b: 396, light: 'day' },
  { id: 's6', a: 409, b: 450, light: 'day' },
  { id: 's7', a: 462, b: 532, light: 'day' },
  { id: 's8', a: 549, b: 605, light: 'day' },
  { id: 's9', a: 618, b: 739, light: 'day' },
  { id: 's10', a: 749, b: 824, light: 'day' },
  { id: 's11', a: 839, b: 909, light: 'golden' },
  { id: 's12', a: 922, b: 974, light: 'golden' },
  { id: 's13', a: 988, b: 1100, light: 'golden' },
  { id: 's14', a: 1110, b: 1189, light: 'golden' },
  { id: 's15', a: 1196, b: 1313, light: 'golden' },
  { id: 's16', a: 1326, b: 1374, light: 'night' },
  { id: 's17', a: 1385, b: 1427, light: 'night' },
  { id: 's18', a: 1437, b: 1521, light: 'night' },
  { id: 's19', a: 1533, b: 1684, light: 'night' },
  { id: 'akhir', a: 1699, b: 1744, light: 'night' },
];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];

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

// ---------- lights ----------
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
};

// ---------- cameras ----------
// Panggung di sekitar (0, DECK, -0.5); kamera di selatan (z +), melihat ke utara (z -).
const CAMS = {
  hook: [
    { f: 0, pos: [-1.60, 7.55, 3.40], look: [-0.90, 7.45, 0.40], fov: 34 },
    { f: 10, pos: [-2.20, 7.60, 4.20], look: [-0.90, 7.40, 0.20], fov: 36 },
    { f: 10, pos: [-7.50, 9, 9], look: [0, 6.90, -2.50], fov: 44 },
    { f: 30, pos: [-8, 9.10, 9.40], look: [0, 6.90, -2.50], fov: 45 },
  ],
  s2: [
    { f: 38, pos: [-8.50, 8.20, 8.50], look: [0, 6.90, -4], fov: 42 },
    { f: 120, pos: [-6, 7.90, 7], look: [0.50, 6.90, -3], fov: 41 },
    { f: 203, pos: [-5.50, 7.90, 6.80], look: [0.50, 6.90, -3], fov: 40 },
  ],
  s3: [
    { f: 218, pos: [-3.20, 7.70, 4.60], look: [0, 7.20, -0.80], fov: 38 },
    { f: 243, pos: [-3.60, 7.70, 5], look: [0, 7.20, -1.20], fov: 37 },
    { f: 268, pos: [-2.40, 7.60, 3.60], look: [0, 7.40, -0.50], fov: 32 },
  ],
  s4: [
    { f: 283, pos: [-1.60, 7.55, 3.40], look: [-0.90, 7.45, 0.40], fov: 34 },
    { f: 301, pos: [-2.20, 7.60, 4.20], look: [-0.90, 7.40, 0.20], fov: 36 },
    { f: 315, pos: [-7.50, 9, 9], look: [0, 6.90, -2.50], fov: 44 },
    { f: 335, pos: [-8, 9.10, 9.40], look: [0, 6.90, -2.50], fov: 45 },
  ],
  s5: [
    { f: 345, pos: [-8.50, 8.20, 8.50], look: [0, 6.90, -4], fov: 42 },
    { f: 370, pos: [-6, 7.90, 7], look: [0.50, 6.90, -3], fov: 41 },
    { f: 396, pos: [-5.50, 7.90, 6.80], look: [0.50, 6.90, -3], fov: 40 },
  ],
  s6: [
    { f: 409, pos: [-3.20, 7.70, 4.60], look: [0, 7.20, -0.80], fov: 38 },
    { f: 429, pos: [-3.60, 7.70, 5], look: [0, 7.20, -1.20], fov: 37 },
    { f: 450, pos: [-2.40, 7.60, 3.60], look: [0, 7.40, -0.50], fov: 32 },
  ],
  s7: [
    { f: 462, pos: [-1.60, 7.55, 3.40], look: [-0.90, 7.45, 0.40], fov: 34 },
    { f: 486, pos: [-2.20, 7.60, 4.20], look: [-0.90, 7.40, 0.20], fov: 36 },
    { f: 512, pos: [-7.50, 9, 9], look: [0, 6.90, -2.50], fov: 44 },
    { f: 532, pos: [-8, 9.10, 9.40], look: [0, 6.90, -2.50], fov: 45 },
  ],
  s8: [
    { f: 549, pos: [-8.50, 8.20, 8.50], look: [0, 6.90, -4], fov: 42 },
    { f: 577, pos: [-6, 7.90, 7], look: [0.50, 6.90, -3], fov: 41 },
    { f: 605, pos: [-5.50, 7.90, 6.80], look: [0.50, 6.90, -3], fov: 40 },
  ],
  s9: [
    { f: 618, pos: [-3.20, 7.70, 4.60], look: [0, 7.20, -0.80], fov: 38 },
    { f: 678, pos: [-3.60, 7.70, 5], look: [0, 7.20, -1.20], fov: 37 },
    { f: 739, pos: [-2.40, 7.60, 3.60], look: [0, 7.40, -0.50], fov: 32 },
  ],
  s10: [
    { f: 749, pos: [-1.60, 7.55, 3.40], look: [-0.90, 7.45, 0.40], fov: 34 },
    { f: 775, pos: [-2.20, 7.60, 4.20], look: [-0.90, 7.40, 0.20], fov: 36 },
    { f: 804, pos: [-7.50, 9, 9], look: [0, 6.90, -2.50], fov: 44 },
    { f: 824, pos: [-8, 9.10, 9.40], look: [0, 6.90, -2.50], fov: 45 },
  ],
  s11: [
    { f: 839, pos: [-8.50, 8.20, 8.50], look: [0, 6.90, -4], fov: 42 },
    { f: 874, pos: [-6, 7.90, 7], look: [0.50, 6.90, -3], fov: 41 },
    { f: 909, pos: [-5.50, 7.90, 6.80], look: [0.50, 6.90, -3], fov: 40 },
  ],
  s12: [
    { f: 922, pos: [-3.20, 7.70, 4.60], look: [0, 7.20, -0.80], fov: 38 },
    { f: 948, pos: [-3.60, 7.70, 5], look: [0, 7.20, -1.20], fov: 37 },
    { f: 974, pos: [-2.40, 7.60, 3.60], look: [0, 7.40, -0.50], fov: 32 },
  ],
  s13: [
    { f: 988, pos: [-1.60, 7.55, 3.40], look: [-0.90, 7.45, 0.40], fov: 34 },
    { f: 1027, pos: [-2.20, 7.60, 4.20], look: [-0.90, 7.40, 0.20], fov: 36 },
    { f: 1080, pos: [-7.50, 9, 9], look: [0, 6.90, -2.50], fov: 44 },
    { f: 1100, pos: [-8, 9.10, 9.40], look: [0, 6.90, -2.50], fov: 45 },
  ],
  s14: [
    { f: 1110, pos: [-8.50, 8.20, 8.50], look: [0, 6.90, -4], fov: 42 },
    { f: 1149, pos: [-6, 7.90, 7], look: [0.50, 6.90, -3], fov: 41 },
    { f: 1189, pos: [-5.50, 7.90, 6.80], look: [0.50, 6.90, -3], fov: 40 },
  ],
  s15: [
    { f: 1196, pos: [-3.20, 7.70, 4.60], look: [0, 7.20, -0.80], fov: 38 },
    { f: 1254, pos: [-3.60, 7.70, 5], look: [0, 7.20, -1.20], fov: 37 },
    { f: 1313, pos: [-2.40, 7.60, 3.60], look: [0, 7.40, -0.50], fov: 32 },
  ],
  s16: [
    { f: 1326, pos: [-1.60, 7.55, 3.40], look: [-0.90, 7.45, 0.40], fov: 34 },
    { f: 1342, pos: [-2.20, 7.60, 4.20], look: [-0.90, 7.40, 0.20], fov: 36 },
    { f: 1354, pos: [-7.50, 9, 9], look: [0, 6.90, -2.50], fov: 44 },
    { f: 1374, pos: [-8, 9.10, 9.40], look: [0, 6.90, -2.50], fov: 45 },
  ],
  s17: [
    { f: 1385, pos: [-8.50, 8.20, 8.50], look: [0, 6.90, -4], fov: 42 },
    { f: 1406, pos: [-6, 7.90, 7], look: [0.50, 6.90, -3], fov: 41 },
    { f: 1427, pos: [-5.50, 7.90, 6.80], look: [0.50, 6.90, -3], fov: 40 },
  ],
  s18: [
    { f: 1437, pos: [-3.20, 7.70, 4.60], look: [0, 7.20, -0.80], fov: 38 },
    { f: 1479, pos: [-3.60, 7.70, 5], look: [0, 7.20, -1.20], fov: 37 },
    { f: 1521, pos: [-2.40, 7.60, 3.60], look: [0, 7.40, -0.50], fov: 32 },
  ],
  s19: [
    { f: 1533, pos: [-1.60, 7.55, 3.40], look: [-0.90, 7.45, 0.40], fov: 34 },
    { f: 1585, pos: [-2.20, 7.60, 4.20], look: [-0.90, 7.40, 0.20], fov: 36 },
    { f: 1664, pos: [-7.50, 9, 9], look: [0, 6.90, -2.50], fov: 44 },
    { f: 1684, pos: [-8, 9.10, 9.40], look: [0, 6.90, -2.50], fov: 45 },
  ],
  akhir: [
    { f: 1699, pos: [-8.50, 8.20, 8.50], look: [0, 6.90, -4], fov: 42 },
    { f: 1721, pos: [-6, 7.90, 7], look: [0.50, 6.90, -3], fov: 41 },
    { f: 1744, pos: [-5.50, 7.90, 6.80], look: [0.50, 6.90, -3], fov: 40, roll: -3 },
  ],
};
const KICKS = [{ f: 1699, a: 0.05 }];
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
  c.flash = f >= 1326 && f < 1326 + 6 ? (1 - (f - 1326) / 6) * 0.85 : 0;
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
  if (f >= 1326) doors = smooth(ramp(f, 1326, 1326 + 60));
  return { night, doors, sign: 0, tear: 0, helmet: null };
};

// ---------- actors (2D cards) ----------
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const tint = S.light === 'golden' ? '#ffe2c8' : S.light === 'night' ? '#d8dcf0' : '#ffffff';
  const mayor = (o, pos = MAYOR, extra = {}) => out.push(R(T, 'mayor', { seed: 3, blink: blinkAt(f, 3), ...o }, pos, { tint, ...extra }));
  const folk = (who, o, pos, extra = {}) => out.push(R(T, who, { seed: o.seed || 11, blink: blinkAt(f, o.seed || 11), ...o }, pos, { tint, ...extra }));
  switch (S.id) {
    case 'hook': {
      folk('pedagang', { seed: 11, expr: 'neutral', L: 'up', R: 'up', bob: singBob(f, 11) }, [-0.9, DECK, 0.4]);
      mayor({ expr: 'stern', L: 'hang', R: 'hang', look: 0.3 }, [1.1, DECK, -0.7]);
      folk('pakRT', { seed: 21, expr: 'neutral', L: 'hang', R: 'hang' }, [-2.20, DECK, -1.70]);
      folk('satpam', { seed: 22, expr: 'neutral', L: 'hang', R: 'hang' }, [0.90, DECK, -1.70]);
      folk('guru', { seed: 23, expr: 'neutral', L: 'hang', R: 'hang' }, [-1.60, DECK, -2.80]);
      break;
    }
    case 's2': {
      folk('pedagang', { seed: 11, expr: 'neutral', L: 'hang', R: 'hang', bob: 0 }, [-0.9, DECK, 0.4]);
      mayor({ expr: 'neutral', L: 'hang', R: 'hang', look: 0.3 }, [1.1, DECK, -0.7]);
      folk('pakRT', { seed: 21, expr: 'neutral', L: 'hang', R: 'hang' }, [-2.20, DECK, -1.70]);
      folk('satpam', { seed: 22, expr: 'neutral', L: 'hang', R: 'hang' }, [0.90, DECK, -1.70]);
      folk('guru', { seed: 23, expr: 'neutral', L: 'hang', R: 'hang' }, [-1.60, DECK, -2.80]);
      break;
    }
    case 's3': {
      folk('pedagang', { seed: 11, expr: 'neutral', L: 'hang', R: 'hang', bob: 0 }, [-0.9, DECK, 0.4]);
      mayor({ expr: 'neutral', L: 'hang', R: 'hang', look: 0.3 }, [1.1, DECK, -0.7]);
      folk('pakRT', { seed: 21, expr: 'neutral', L: 'hang', R: 'hang' }, [-2.20, DECK, -1.70]);
      folk('satpam', { seed: 22, expr: 'neutral', L: 'hang', R: 'hang' }, [0.90, DECK, -1.70]);
      folk('guru', { seed: 23, expr: 'neutral', L: 'hang', R: 'hang' }, [-1.60, DECK, -2.80]);
      break;
    }
    case 's4': {
      folk('pedagang', { seed: 11, expr: 'neutral', L: 'hang', R: 'hang', bob: 0 }, [-0.9, DECK, 0.4]);
      mayor({ expr: 'neutral', L: 'hang', R: 'hang', look: 0.3 }, [1.1, DECK, -0.7]);
      folk('pakRT', { seed: 21, expr: 'neutral', L: 'hang', R: 'hang' }, [-2.20, DECK, -1.70]);
      folk('satpam', { seed: 22, expr: 'neutral', L: 'hang', R: 'hang' }, [0.90, DECK, -1.70]);
      folk('guru', { seed: 23, expr: 'neutral', L: 'hang', R: 'hang' }, [-1.60, DECK, -2.80]);
      break;
    }
    case 's5': {
      folk('pedagang', { seed: 11, expr: 'neutral', L: 'hang', R: 'hang', bob: 0 }, [-0.9, DECK, 0.4]);
      mayor({ expr: 'neutral', L: 'hang', R: 'hang', look: 0.3 }, [1.1, DECK, -0.7]);
      folk('pakRT', { seed: 21, expr: 'neutral', L: 'hang', R: 'hang' }, [-2.20, DECK, -1.70]);
      folk('satpam', { seed: 22, expr: 'neutral', L: 'hang', R: 'hang' }, [0.90, DECK, -1.70]);
      folk('guru', { seed: 23, expr: 'neutral', L: 'hang', R: 'hang' }, [-1.60, DECK, -2.80]);
      break;
    }
    case 's6': {
      folk('pedagang', { seed: 11, expr: 'neutral', L: 'hang', R: 'hang', bob: 0 }, [-0.9, DECK, 0.4]);
      mayor({ expr: 'neutral', L: 'hang', R: 'hang', look: 0.3 }, [1.1, DECK, -0.7]);
      folk('pakRT', { seed: 21, expr: 'neutral', L: 'hang', R: 'hang' }, [-2.20, DECK, -1.70]);
      folk('satpam', { seed: 22, expr: 'neutral', L: 'hang', R: 'hang' }, [0.90, DECK, -1.70]);
      folk('guru', { seed: 23, expr: 'neutral', L: 'hang', R: 'hang' }, [-1.60, DECK, -2.80]);
      break;
    }
    case 's7': {
      folk('pedagang', { seed: 11, expr: 'neutral', L: 'hang', R: 'hang', bob: 0 }, [-0.9, DECK, 0.4]);
      mayor({ expr: 'neutral', L: 'hang', R: 'hang', look: 0.3 }, [1.1, DECK, -0.7]);
      folk('pakRT', { seed: 21, expr: 'neutral', L: 'hang', R: 'hang' }, [-2.20, DECK, -1.70]);
      folk('satpam', { seed: 22, expr: 'neutral', L: 'hang', R: 'hang' }, [0.90, DECK, -1.70]);
      folk('guru', { seed: 23, expr: 'neutral', L: 'hang', R: 'hang' }, [-1.60, DECK, -2.80]);
      break;
    }
    case 's8': {
      folk('pedagang', { seed: 11, expr: 'neutral', L: 'hang', R: 'hang', bob: 0 }, [-0.9, DECK, 0.4]);
      mayor({ expr: 'neutral', L: 'hang', R: 'hang', look: 0.3 }, [1.1, DECK, -0.7]);
      folk('pakRT', { seed: 21, expr: 'neutral', L: 'hang', R: 'hang' }, [-2.20, DECK, -1.70]);
      folk('satpam', { seed: 22, expr: 'neutral', L: 'hang', R: 'hang' }, [0.90, DECK, -1.70]);
      folk('guru', { seed: 23, expr: 'neutral', L: 'hang', R: 'hang' }, [-1.60, DECK, -2.80]);
      break;
    }
    case 's9': {
      folk('pedagang', { seed: 11, expr: 'neutral', L: 'hang', R: 'hang', bob: 0 }, [-0.9, DECK, 0.4]);
      mayor({ expr: 'neutral', L: 'hang', R: 'hang', look: 0.3 }, [1.1, DECK, -0.7]);
      folk('pakRT', { seed: 21, expr: 'neutral', L: 'hang', R: 'hang' }, [-2.20, DECK, -1.70]);
      folk('satpam', { seed: 22, expr: 'neutral', L: 'hang', R: 'hang' }, [0.90, DECK, -1.70]);
      folk('guru', { seed: 23, expr: 'neutral', L: 'hang', R: 'hang' }, [-1.60, DECK, -2.80]);
      break;
    }
    case 's10': {
      folk('pedagang', { seed: 11, expr: 'neutral', L: 'hang', R: 'hang', bob: 0 }, [-0.9, DECK, 0.4]);
      mayor({ expr: 'neutral', L: 'hang', R: 'hang', look: 0.3 }, [1.1, DECK, -0.7]);
      folk('pakRT', { seed: 21, expr: 'neutral', L: 'hang', R: 'hang' }, [-2.20, DECK, -1.70]);
      folk('satpam', { seed: 22, expr: 'neutral', L: 'hang', R: 'hang' }, [0.90, DECK, -1.70]);
      folk('guru', { seed: 23, expr: 'neutral', L: 'hang', R: 'hang' }, [-1.60, DECK, -2.80]);
      break;
    }
    case 's11': {
      folk('pedagang', { seed: 11, expr: 'neutral', L: 'hang', R: 'hang', bob: 0 }, [-0.9, DECK, 0.4]);
      mayor({ expr: 'neutral', L: 'hang', R: 'hang', look: 0.3 }, [1.1, DECK, -0.7]);
      folk('pakRT', { seed: 21, expr: 'neutral', L: 'hang', R: 'hang' }, [-2.20, DECK, -1.70]);
      folk('satpam', { seed: 22, expr: 'neutral', L: 'hang', R: 'hang' }, [0.90, DECK, -1.70]);
      folk('guru', { seed: 23, expr: 'neutral', L: 'hang', R: 'hang' }, [-1.60, DECK, -2.80]);
      break;
    }
    case 's12': {
      folk('pedagang', { seed: 11, expr: 'neutral', L: 'hang', R: 'hang', bob: 0 }, [-0.9, DECK, 0.4]);
      mayor({ expr: 'neutral', L: 'hang', R: 'hang', look: 0.3 }, [1.1, DECK, -0.7]);
      folk('pakRT', { seed: 21, expr: 'neutral', L: 'hang', R: 'hang' }, [-2.20, DECK, -1.70]);
      folk('satpam', { seed: 22, expr: 'neutral', L: 'hang', R: 'hang' }, [0.90, DECK, -1.70]);
      folk('guru', { seed: 23, expr: 'neutral', L: 'hang', R: 'hang' }, [-1.60, DECK, -2.80]);
      break;
    }
    case 's13': {
      folk('pedagang', { seed: 11, expr: 'neutral', L: 'hang', R: 'hang', bob: 0 }, [-0.9, DECK, 0.4]);
      mayor({ expr: 'neutral', L: 'hang', R: 'hang', look: 0.3 }, [1.1, DECK, -0.7]);
      folk('pakRT', { seed: 21, expr: 'neutral', L: 'hang', R: 'hang' }, [-2.20, DECK, -1.70]);
      folk('satpam', { seed: 22, expr: 'neutral', L: 'hang', R: 'hang' }, [0.90, DECK, -1.70]);
      folk('guru', { seed: 23, expr: 'neutral', L: 'hang', R: 'hang' }, [-1.60, DECK, -2.80]);
      break;
    }
    case 's14': {
      folk('pedagang', { seed: 11, expr: 'neutral', L: 'hang', R: 'hang', bob: 0 }, [-0.9, DECK, 0.4]);
      mayor({ expr: 'neutral', L: 'hang', R: 'hang', look: 0.3 }, [1.1, DECK, -0.7]);
      folk('pakRT', { seed: 21, expr: 'neutral', L: 'hang', R: 'hang' }, [-2.20, DECK, -1.70]);
      folk('satpam', { seed: 22, expr: 'neutral', L: 'hang', R: 'hang' }, [0.90, DECK, -1.70]);
      folk('guru', { seed: 23, expr: 'neutral', L: 'hang', R: 'hang' }, [-1.60, DECK, -2.80]);
      break;
    }
    case 's15': {
      folk('pedagang', { seed: 11, expr: 'neutral', L: 'hang', R: 'hang', bob: 0 }, [-0.9, DECK, 0.4]);
      mayor({ expr: 'neutral', L: 'hang', R: 'hang', look: 0.3 }, [1.1, DECK, -0.7]);
      folk('pakRT', { seed: 21, expr: 'neutral', L: 'hang', R: 'hang' }, [-2.20, DECK, -1.70]);
      folk('satpam', { seed: 22, expr: 'neutral', L: 'hang', R: 'hang' }, [0.90, DECK, -1.70]);
      folk('guru', { seed: 23, expr: 'neutral', L: 'hang', R: 'hang' }, [-1.60, DECK, -2.80]);
      break;
    }
    case 's16': {
      folk('pedagang', { seed: 11, expr: 'neutral', L: 'hang', R: 'hang', bob: 0 }, [-0.9, DECK, 0.4]);
      mayor({ expr: 'neutral', L: 'hang', R: 'hang', look: 0.3 }, [1.1, DECK, -0.7]);
      folk('pakRT', { seed: 21, expr: 'neutral', L: 'hang', R: 'hang' }, [-2.20, DECK, -1.70]);
      folk('satpam', { seed: 22, expr: 'neutral', L: 'hang', R: 'hang' }, [0.90, DECK, -1.70]);
      folk('guru', { seed: 23, expr: 'neutral', L: 'hang', R: 'hang' }, [-1.60, DECK, -2.80]);
      break;
    }
    case 's17': {
      folk('pedagang', { seed: 11, expr: 'neutral', L: 'hang', R: 'hang', bob: 0 }, [-0.9, DECK, 0.4]);
      mayor({ expr: 'neutral', L: 'hang', R: 'hang', look: 0.3 }, [1.1, DECK, -0.7]);
      folk('pakRT', { seed: 21, expr: 'neutral', L: 'hang', R: 'hang' }, [-2.20, DECK, -1.70]);
      folk('satpam', { seed: 22, expr: 'neutral', L: 'hang', R: 'hang' }, [0.90, DECK, -1.70]);
      folk('guru', { seed: 23, expr: 'neutral', L: 'hang', R: 'hang' }, [-1.60, DECK, -2.80]);
      break;
    }
    case 's18': {
      folk('pedagang', { seed: 11, expr: 'neutral', L: 'hang', R: 'hang', bob: 0 }, [-0.9, DECK, 0.4]);
      mayor({ expr: 'neutral', L: 'hang', R: 'hang', look: 0.3 }, [1.1, DECK, -0.7]);
      folk('pakRT', { seed: 21, expr: 'neutral', L: 'hang', R: 'hang' }, [-2.20, DECK, -1.70]);
      folk('satpam', { seed: 22, expr: 'neutral', L: 'hang', R: 'hang' }, [0.90, DECK, -1.70]);
      folk('guru', { seed: 23, expr: 'neutral', L: 'hang', R: 'hang' }, [-1.60, DECK, -2.80]);
      break;
    }
    case 's19': {
      folk('pedagang', { seed: 11, expr: 'neutral', L: 'hang', R: 'hang', bob: 0 }, [-0.9, DECK, 0.4]);
      mayor({ expr: 'neutral', L: 'hang', R: 'hang', look: 0.3 }, [1.1, DECK, -0.7]);
      folk('pakRT', { seed: 21, expr: 'neutral', L: 'hang', R: 'hang' }, [-2.20, DECK, -1.70]);
      folk('satpam', { seed: 22, expr: 'neutral', L: 'hang', R: 'hang' }, [0.90, DECK, -1.70]);
      folk('guru', { seed: 23, expr: 'neutral', L: 'hang', R: 'hang' }, [-1.60, DECK, -2.80]);
      break;
    }
    case 'akhir': {
      folk('pedagang', { seed: 11, expr: 'shock', L: 'cheek', R: 'hang', bob: 0 }, [-0.9, DECK, 0.4]);
      mayor({ expr: 'nervous', L: 'hang', R: 'hang', look: 0.3 }, [1.1, DECK, -0.7]);
      folk('pakRT', { seed: 21, expr: 'nervous', L: 'cheek', R: 'hang' }, [-2.20, DECK, -1.70]);
      folk('satpam', { seed: 22, expr: 'nervous', L: 'cheek', R: 'hang' }, [0.90, DECK, -1.70]);
      folk('guru', { seed: 23, expr: 'nervous', L: 'cheek', R: 'hang' }, [-1.60, DECK, -2.80]);
      break;
    }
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
  if (S.id === 'hook') push(note(f, 5, -0.9, DECK + 2.3, 0.7, 110, '#2a4a7a', T));
  if (S.id === 'hook') for (let i = 0; i < 3; i++) { const t = ((f - 0) * 0.012 + i / 3) % 1; out.push(FX('leaf' + i, (p) => T.fxLeaf(p, ['#d9822b', '#c4452c', '#e6b13a'][i % 3]), [-6 + t * 10, DECK + 3.0 - t * 2.6, -1.5 + i * 0.5], 0.12, { roll: q(t * 8 + i, 1) })); }
  if (S.id === 's2') push(note(f, 43, -0.9, DECK + 2.3, 0.7, 110, '#2a4a7a', T));
  if (S.id === 's2') for (let i = 0; i < 3; i++) { const t = ((f - 38) * 0.012 + i / 3) % 1; out.push(FX('leaf' + i, (p) => T.fxLeaf(p, ['#d9822b', '#c4452c', '#e6b13a'][i % 3]), [-6 + t * 10, DECK + 3.0 - t * 2.6, -1.5 + i * 0.5], 0.12, { roll: q(t * 8 + i, 1) })); }
  if (S.id === 's3') push(note(f, 223, -0.9, DECK + 2.3, 0.7, 110, '#2a4a7a', T));
  if (S.id === 's3') for (let i = 0; i < 3; i++) { const t = ((f - 218) * 0.012 + i / 3) % 1; out.push(FX('leaf' + i, (p) => T.fxLeaf(p, ['#d9822b', '#c4452c', '#e6b13a'][i % 3]), [-6 + t * 10, DECK + 3.0 - t * 2.6, -1.5 + i * 0.5], 0.12, { roll: q(t * 8 + i, 1) })); }
  if (S.id === 's4') push(note(f, 288, -0.9, DECK + 2.3, 0.7, 110, '#2a4a7a', T));
  if (S.id === 's4') for (let i = 0; i < 3; i++) { const t = ((f - 283) * 0.012 + i / 3) % 1; out.push(FX('leaf' + i, (p) => T.fxLeaf(p, ['#d9822b', '#c4452c', '#e6b13a'][i % 3]), [-6 + t * 10, DECK + 3.0 - t * 2.6, -1.5 + i * 0.5], 0.12, { roll: q(t * 8 + i, 1) })); }
  if (S.id === 's5') push(note(f, 350, -0.9, DECK + 2.3, 0.7, 110, '#2a4a7a', T));
  if (S.id === 's5') for (let i = 0; i < 3; i++) { const t = ((f - 345) * 0.012 + i / 3) % 1; out.push(FX('leaf' + i, (p) => T.fxLeaf(p, ['#d9822b', '#c4452c', '#e6b13a'][i % 3]), [-6 + t * 10, DECK + 3.0 - t * 2.6, -1.5 + i * 0.5], 0.12, { roll: q(t * 8 + i, 1) })); }
  if (S.id === 's6') push(note(f, 414, -0.9, DECK + 2.3, 0.7, 110, '#2a4a7a', T));
  if (S.id === 's6') for (let i = 0; i < 3; i++) { const t = ((f - 409) * 0.012 + i / 3) % 1; out.push(FX('leaf' + i, (p) => T.fxLeaf(p, ['#d9822b', '#c4452c', '#e6b13a'][i % 3]), [-6 + t * 10, DECK + 3.0 - t * 2.6, -1.5 + i * 0.5], 0.12, { roll: q(t * 8 + i, 1) })); }
  if (S.id === 's7') push(note(f, 467, -0.9, DECK + 2.3, 0.7, 110, '#2a4a7a', T));
  if (S.id === 's7') for (let i = 0; i < 3; i++) { const t = ((f - 462) * 0.012 + i / 3) % 1; out.push(FX('leaf' + i, (p) => T.fxLeaf(p, ['#d9822b', '#c4452c', '#e6b13a'][i % 3]), [-6 + t * 10, DECK + 3.0 - t * 2.6, -1.5 + i * 0.5], 0.12, { roll: q(t * 8 + i, 1) })); }
  if (S.id === 's8') push(note(f, 554, -0.9, DECK + 2.3, 0.7, 110, '#2a4a7a', T));
  if (S.id === 's8') for (let i = 0; i < 3; i++) { const t = ((f - 549) * 0.012 + i / 3) % 1; out.push(FX('leaf' + i, (p) => T.fxLeaf(p, ['#d9822b', '#c4452c', '#e6b13a'][i % 3]), [-6 + t * 10, DECK + 3.0 - t * 2.6, -1.5 + i * 0.5], 0.12, { roll: q(t * 8 + i, 1) })); }
  if (S.id === 's9') push(note(f, 623, -0.9, DECK + 2.3, 0.7, 110, '#2a4a7a', T));
  if (S.id === 's9') for (let i = 0; i < 3; i++) { const t = ((f - 618) * 0.012 + i / 3) % 1; out.push(FX('leaf' + i, (p) => T.fxLeaf(p, ['#d9822b', '#c4452c', '#e6b13a'][i % 3]), [-6 + t * 10, DECK + 3.0 - t * 2.6, -1.5 + i * 0.5], 0.12, { roll: q(t * 8 + i, 1) })); }
  if (S.id === 's10') push(note(f, 754, -0.9, DECK + 2.3, 0.7, 110, '#2a4a7a', T));
  if (S.id === 's10') for (let i = 0; i < 3; i++) { const t = ((f - 749) * 0.012 + i / 3) % 1; out.push(FX('leaf' + i, (p) => T.fxLeaf(p, ['#d9822b', '#c4452c', '#e6b13a'][i % 3]), [-6 + t * 10, DECK + 3.0 - t * 2.6, -1.5 + i * 0.5], 0.12, { roll: q(t * 8 + i, 1) })); }
  if (S.id === 's11') push(note(f, 844, -0.9, DECK + 2.3, 0.7, 110, '#2a4a7a', T));
  if (S.id === 's12') push(note(f, 927, -0.9, DECK + 2.3, 0.7, 110, '#2a4a7a', T));
  if (S.id === 's13') push(note(f, 993, -0.9, DECK + 2.3, 0.7, 110, '#2a4a7a', T));
  if (S.id === 's14') push(note(f, 1115, -0.9, DECK + 2.3, 0.7, 110, '#2a4a7a', T));
  if (S.id === 's15') push(note(f, 1201, -0.9, DECK + 2.3, 0.7, 110, '#2a4a7a', T));
  if (S.id === 's16') push(note(f, 1331, -0.9, DECK + 2.3, 0.7, 110, '#2a4a7a', T));
  if (S.id === 's17') push(note(f, 1390, -0.9, DECK + 2.3, 0.7, 110, '#2a4a7a', T));
  if (S.id === 's18') push(note(f, 1442, -0.9, DECK + 2.3, 0.7, 110, '#2a4a7a', T));
  if (S.id === 's19') push(note(f, 1538, -0.9, DECK + 2.3, 0.7, 110, '#2a4a7a', T));
  if (S.id === 'akhir') push(note(f, 1704, -0.9, DECK + 2.3, 0.7, 110, '#2a4a7a', T));
  return out;
};
