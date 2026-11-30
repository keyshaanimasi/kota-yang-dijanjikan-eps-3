// Dunia Indonesia siap pakai — cartoon kit v2 (30 Nov 2026).
//
// Kode ini disalin dari dunia "Kota yang Melarang Bernyanyi" yang sudah
// terbukti render (1.391 frame, QA lolos), lalu dibuat jadi fungsi yang
// bisa dipakai ulang. Bukan dunia baru dari nol — jadi perangkap lamanya
// (rumah menutupi panggung, kamera menembus atap) sudah dihindari.
//
// CARA PAKAI di main.js proyek baru:
//   import * as ID from './presets/dunia-indonesia.js';
//   const kota = ID.bangunKota({ THREE, add, tbox, box, M, P, world, DECK, rx, toon });
//   // di worldState(S, f): kota.update(S, f);
//
// ctx wajib: THREE, add, tbox, box, M, P, world, DECK, rx, toon.
// M wajib punya (semua sudah ada di main.js kit): grass, dirt, stone,
// plaster, plaster2, roof, wood, beam, beamDark, door, window, iron, red,
// trunk, cypress, pine, bush, hill, hillFar, mount, snow.
//
// ATURAN PENTING 9:16 (dari skill, jangan dilanggar):
// - Panggung di sekitar (0, DECK, -0.5). Kamera di selatan (z +), melihat ke utara (z -).
// - Lebar frame cuma ~2 m di jarak 5 m — karakter dipentaskan rapat dalam depth (z -3..+1).
// - Rumah, kios, dan pohon TIDAK BOLEH di antara kamera dan panggung.
//   Rumah di baris jauh (z -11 ke bawah) dan samping (x +-17), tidak di tengah.
// - Jangan letakkan tiang/pagar melintasi wajah karakter.

// ---------- rumah ----------
export function rumah(ctx, x, z, w, d, h, rot, mat) {
  const { add, tbox, box, M, world, DECK } = ctx;
  const g = new ctx.THREE.Group(); g.position.set(x, DECK, z); g.rotation.y = rot; world.add(g);
  add(tbox(w, h, d, 2), mat || M.plaster, 0, h / 2, 0, g);
  const rf = add(new ctx.THREE.ConeGeometry(Math.hypot(w, d) / 2 + 0.5, 1.8, 4), M.roof, 0, h + 0.9, 0, g);
  rf.rotation.y = Math.PI / 4;
  rf.scale.set(w / Math.hypot(w, d) * 1.414, 1, d / Math.hypot(w, d) * 1.414);
  add(box(0.9, 1.8, 0.1), M.door, 0, 0.9, d / 2 + 0.03, g, { cast: false });
  for (const s of [-1, 1]) add(box(0.6, 0.7, 0.1), M.window, s * w * 0.3, h * 0.62, d / 2 + 0.03, g, { cast: false });
  return g;
}

// ---------- pohon ----------
export function pohon(ctx, x, z, h = 7, y) {
  const { THREE, add, M, P, world, DECK } = ctx;
  const g = new THREE.Group(); g.position.set(x, y ?? DECK, z); world.add(g);
  add(new THREE.CylinderGeometry(0.15, 0.2, 1, 6), M.trunk, 0, 0.5, 0, g);
  const c = add(new THREE.SphereGeometry(1, 10, 10), M.cypress, 0, 0.9 + h / 2, 0, g);
  c.scale.set(0.95, h / 2, 0.95);
  return g;
}
export function pohonRindang(ctx, x, z, h = 6, y) {
  const { THREE, add, M, world, DECK } = ctx;
  const g = new THREE.Group(); g.position.set(x, y ?? DECK, z); world.add(g);
  const t = add(new THREE.CylinderGeometry(0.2, 0.3, h, 6), M.trunk, 0, h / 2, 0, g);
  t.rotation.z = 0.08;
  const c = add(new THREE.SphereGeometry(1, 12, 8), M.pine, 0.3, h + 0.3, 0, g);
  c.scale.set(3.2, 1.1, 3.2);
  return g;
}

// ---------- kios pasar ----------
export function kiosPasar(ctx, x, z, warnaKain = '#b8282b') {
  const { THREE, add, tbox, M, world, DECK, toon } = ctx;
  const g = new THREE.Group(); g.position.set(x, DECK, z); world.add(g);
  add(tbox(3.2, 0.25, 2, 2), M.wood, 0, 0.95, 0, g);
  for (const [sx, sz] of [[-1.5, -0.9], [1.5, -0.9], [-1.5, 0.9], [1.5, 0.9]])
    add(tbox(0.14, 2.4, 0.14, 1), M.beam, sx, 1.2, sz, g);
  const kain = toon({ color: warnaKain });
  const atap = add(new THREE.PlaneGeometry(3.8, 2.6), kain, 0, 2.55, 0, g);
  atap.rotation.x = -Math.PI / 2 + 0.18;
  // dagangan di atas meja: dua peti buah/sayur (kotak merah)
  add(tbox(0.5, 0.4, 0.4, 1), M.red, -0.8, 1.25, 0, g);
  add(tbox(0.5, 0.4, 0.4, 1), M.red, 0.8, 1.25, 0, g);
  return g;
}

// ---------- meja wali kota + surat larangan ----------
// Mengembalikan { desk, paper, seal, tearA, tearB }.
// paper = surat utuh (putih + segel merah, TANPA tulisan — aman dari teks terbalik).
// tearA/tearB = dua sobekan, disembunyikan sampai S.tear > 0.
export function mejaWaliKota(ctx, x = 0.9, z = 0) {
  const { THREE, add, tbox, box, M, world, DECK, toon } = ctx;
  const paperMat = toon({ color: '#f6ecd2' });
  const sealMat = toon({ color: '#b8282b' });
  const desk = new THREE.Group(); desk.position.set(x, DECK, z); world.add(desk);
  add(tbox(1.7, 0.12, 0.9, 1), M.wood, 0, 0.85, 0, desk);
  for (const [sx, sz] of [[-0.75, -0.35], [0.75, -0.35], [-0.75, 0.35], [0.75, 0.35]])
    add(tbox(0.1, 0.85, 0.1, 1), M.beamDark, sx, 0.42, sz, desk);
  const paper = add(box(0.55, 0.02, 0.75), paperMat, 0, 0.93, 0, desk);
  const seal = add(new THREE.CylinderGeometry(0.09, 0.09, 0.03, 12), sealMat, 0.12, 0.95, 0.18, desk);
  const tearA = add(box(0.27, 0.02, 0.75), paperMat, -0.14, 0.93, 0, desk); tearA.visible = false;
  const tearB = add(box(0.27, 0.02, 0.75), paperMat, 0.14, 0.93, 0, desk); tearB.visible = false;
  return { desk, paper, seal, tearA, tearB };
}

// ---------- papan larangan (papan kayu + segel merah, tanpa tulisan) ----------
export function papanLarangan(ctx, x, z, rotY = 0) {
  const { THREE, add, tbox, box, M, world, DECK, toon } = ctx;
  const g = new THREE.Group(); g.position.set(x, DECK, z); g.rotation.y = rotY; world.add(g);
  for (const s of [-1, 1]) add(tbox(0.14, 2.6, 0.14, 1), M.beamDark, s * 0.7, 1.3, 0, g);
  add(tbox(1.9, 1.2, 0.1, 1), M.wood, 0, 2.0, 0, g);
  add(new THREE.CylinderGeometry(0.16, 0.16, 0.03, 12), toon({ color: '#b8282b' }), 0, 2.0, 0.07, g);
  return g;
}

// ---------- lampion ----------
// Lampu hanya menyala di malam hari: di worldState, atur lampion.visible = !!S.night.
export function lampion(ctx, x, z) {
  const { THREE, add, box, M, world, DECK, toon } = ctx;
  const g = new THREE.Group(); g.position.set(x, DECK, z); world.add(g);
  add(new THREE.CylinderGeometry(0.07, 0.09, 3.0, 8), M.iron, 0, 1.5, 0, g);
  add(box(0.34, 0.42, 0.34), toon({ color: '#ffd97a' }), 0, 3.1, 0, g);
  return g;
}

// ---------- sumur ----------
export function sumur(ctx, x, z) {
  const { THREE, add, tbox, M, world, DECK } = ctx;
  const well = new THREE.Group(); well.position.set(x, DECK, z); world.add(well);
  add(new THREE.CylinderGeometry(1.1, 1.2, 1.0, 12, 1, true), M.stone, 0, 0.5, 0, well);
  add(new THREE.CylinderGeometry(1.25, 1.25, 0.12, 12), M.stone, 0, 1.05, 0, well);
  for (const s of [-1, 1]) add(tbox(0.14, 2.2, 0.14, 1), M.beam, s * 1.0, 1.1, 0, well);
  const atap = add(new THREE.ConeGeometry(1.7, 0.9, 4), M.roof, 0, 2.6, 0, well);
  atap.rotation.y = Math.PI / 4;
  return well;
}

// ---------- awan (billboard lukisan, jauh, tanpa fog/ink) ----------
// Butuh ctx.scene dan ctx.T (modul toon.js). Kembalikan array clouds —
// main.js membutuhkannya di renderFrame (awan selalu menghadap kamera).
export function bangunLangit(ctx) {
  const { P, scene, T } = ctx;
  const clouds = [];
  const r = P.rng(90);
  for (let i = 0; i < 14; i++) {
    const c = document.createElement('canvas'); c.width = 600; c.height = 400;
    const pen = new T.Pen(c.getContext('2d')); pen.ol = 0;
    pen.g.translate(300, 200); pen.g.scale(1.4, 1.2); pen.g.translate(-300, -200);
    T.fxCloud(pen, i + 1);
    const m = new ctx.THREE.Mesh(new ctx.THREE.PlaneGeometry(1, 0.667),
      new ctx.THREE.MeshBasicMaterial({ map: P.tex(c), transparent: true, fog: false, depthWrite: false }));
    const a = r() * Math.PI * 2, d = 650 + r() * 250;
    m.position.set(Math.cos(a) * d, 120 + r() * 160, Math.sin(a) * d);
    m.scale.setScalar(160 + r() * 140);
    m.userData.ndSkip = true; m.renderOrder = -1; scene.add(m); clouds.push(m);
  }
  return clouds;
}

// ---------- bukit + gunung jauh (latar, tidak bisa ditabrak kamera) ----------
export function latarJauh(ctx, seed = 44) {
  const { add, M, P, world } = ctx;
  const rt = P.rng(seed);
  for (let i = 0; i < 16; i++) {
    const a = rt() * Math.PI * 2, d = 160 + rt() * 160;
    const h = add(new ctx.THREE.SphereGeometry(40 + rt() * 40, 20, 10), i % 2 ? M.hill : M.hillFar, Math.cos(a) * d, -12, Math.sin(a) * d, world, { cast: false });
    h.scale.y = 0.5 + rt() * 0.3;
  }
  for (let i = 0; i < 14; i++) {
    const a = rt() * Math.PI * 2, d = 520 + rt() * 200, hh = 120 + rt() * 120, r_ = 110 + rt() * 70;
    const g = new ctx.THREE.Group(); g.position.set(Math.cos(a) * d, -5, Math.sin(a) * d); world.add(g);
    add(new ctx.THREE.ConeGeometry(r_, hh, 7), M.mount, 0, hh / 2, 0, g, { cast: false });
    add(new ctx.THREE.ConeGeometry(r_ * 0.3, hh * 0.3, 7), M.snow, 0, hh * 0.86, 0, g, { cast: false });
  }
}

// ================= KOTA KECIL (alun-alun) =================
// Persis dunia Kota yang Melarang Bernyanyi: alun-alun batu di tengah,
// 8 rumah di tepi, 4 pintu yang bisa membuka, 2 kios, meja wali kota,
// sumur, 6 lampion malam. S = { doors 0..1, night bool, sign 0..1, tear 0..1 }.
export function bangunKota(ctx, opts = {}) {
  const { THREE, add, tbox, M, P, world, DECK } = ctx;
  const seed = opts.seed ?? 12;
  const ground = add(new THREE.PlaneGeometry(400, 400), M.grass, 0, DECK - 0.02, -20, world, { cast: false });
  ground.rotation.x = -Math.PI / 2;
  add(tbox(26, 0.3, 18, 2), M.stone, 0, DECK - 0.14, -2, world, { cast: false });
  const jalan = add(new THREE.PlaneGeometry(4.5, 30), M.dirt, 0, DECK + 0.02, 6, world, { cast: false });
  jalan.rotation.x = -Math.PI / 2;

  const rh = P.rng(seed);
  const houses = [
    rumah(ctx, -12, -14, 5, 4.5, 3.6, 0, M.plaster),
    rumah(ctx, -4, -15, 5.5, 4.5, 4.0, 0, M.plaster2),
    rumah(ctx, 4, -15, 5, 4.5, 3.6, 0, M.plaster),
    rumah(ctx, 12, -14, 5.5, 4.5, 4.2, 0, M.plaster2),
    rumah(ctx, -17, -6, 4.5, 4, 3.4, Math.PI / 2, M.plaster2),
    rumah(ctx, 17, -6, 4.5, 4, 3.8, -Math.PI / 2, M.plaster),
    rumah(ctx, -17, 3, 4, 4, 3.2, Math.PI / 2, M.plaster),
    rumah(ctx, 17, 3, 4, 4, 3.4, -Math.PI / 2, M.plaster2),
  ];
  [[-30, -22], [-38, -10], [30, -22], [38, -12], [-24, -26], [24, -26]].forEach(([x, z], i) =>
    houses.push(rumah(ctx, x, z, 4 + rh() * 3, 4 + rh() * 2, 3 + rh() * 2, rh() * 0.6 - 0.3, i % 2 ? M.plaster : M.plaster2)));

  // pintu yang membuka (engsel di kiri, panel 0,45 m ke kanan)
  const doors = [];
  for (const [x, z] of [[-12, -11.7], [-4, -12.7], [4, -12.7], [12, -11.7]]) {
    const g = new THREE.Group(); g.position.set(x - 0.45, DECK, z); world.add(g);
    add(new THREE.BoxGeometry(0.9, 1.9, 0.08), M.door, 0.45, 0.95, 0, g);
    doors.push(g);
  }
  const stalls = [kiosPasar(ctx, -7.5, -3.5, '#b8282b'), kiosPasar(ctx, 7.5, -3.5, '#2c5a8a')];
  const meja = mejaWaliKota(ctx, 0.9, 0);
  sumur(ctx, 10, 1.5);
  const lanterns = [lampion(ctx, -6, -2), lampion(ctx, 6, -2), lampion(ctx, -3, -8), lampion(ctx, 3, -8), lampion(ctx, -9, 2), lampion(ctx, 9, 2)];

  const rt = P.rng(44);
  for (let i = 0; i < 26; i++) { const x = -(22 + rt() * 60), z = -8 - rt() * 60; (i % 3 ? pohon : pohonRindang)(ctx, x, z, 5 + rt() * 4); }
  for (let i = 0; i < 26; i++) { const x = 22 + rt() * 60, z = -8 - rt() * 60; (i % 3 ? pohon : pohonRindang)(ctx, x, z, 5 + rt() * 4); }
  for (let i = 0; i < 10; i++) { const x = (rt() - 0.5) * 120, z = 14 + rt() * 30; (i % 2 ? pohon : pohonRindang)(ctx, x, z, 5 + rt() * 3); }
  for (let i = 0; i < 16; i++) add(new THREE.SphereGeometry(0.9 + rt() * 0.8, 10, 8), M.bush, (rt() - 0.5) * 70, DECK + 0.3, -18 - rt() * 20, world).scale.y = 0.7;
  latarJauh(ctx);

  return {
    houses, doors, stalls, lanterns, ...meja,
    update(S, f) {
      for (const d of doors) d.rotation.y = -(S.doors || 0) * 1.85;
      for (const l of lanterns) l.visible = !!S.night;
      const torn = (S.tear || 0) > 0.01;
      meja.paper.visible = !torn; meja.seal.visible = !torn;
      meja.paper.rotation.z = -(S.sign || 0) * 0.12;
      meja.tearA.visible = torn; meja.tearB.visible = torn;
      const t = S.tear || 0;
      meja.tearA.position.set(-0.14 - t * 0.35, 0.93 - t * 0.55, 0.1 + t * 0.15);
      meja.tearA.rotation.set(t * 0.9, 0, t * 0.7);
      meja.tearB.position.set(0.14 + t * 0.35, 0.93 - t * 0.5, -0.05 - t * 0.1);
      meja.tearB.rotation.set(-t * 0.7, 0, -t * 0.9);
      for (const s of stalls) s.rotation.z = Math.sin(f * 0.05 + s.position.x) * 0.01;
    },
  };
}

// ================= PASAR =================
// Deretan 4 kios + peti dagangan + papan nama pasar (kosong, tanpa tulisan).
// Panggung di depan kios tengah (x -3..3). S = {} (kain kios bergoyang sendiri).
export function bangunPasar(ctx, opts = {}) {
  const { THREE, add, tbox, M, P, world, DECK } = ctx;
  const ground = add(new THREE.PlaneGeometry(400, 400), M.grass, 0, DECK - 0.02, -20, world, { cast: false });
  ground.rotation.x = -Math.PI / 2;
  add(tbox(30, 0.3, 14, 2), M.dirt, 0, DECK - 0.14, -2, world, { cast: false });
  const warna = opts.warnaKain || ['#b8282b', '#2c5a8a', '#d9a441', '#5d8a3a'];
  const stalls = [];
  for (let i = 0; i < 4; i++) stalls.push(kiosPasar(ctx, -9 + i * 6, -4, warna[i % warna.length]));
  // peti-peti dagangan di tanah, di depan kios (jangan di tengah panggung)
  for (const [x, z] of [[-11, -1], [11, -1], [-5, 1.5], [5, 1.5]])
    add(tbox(0.8, 0.7, 0.8, 1), M.wood, x, DECK + 0.35, z, world);
  papanLarangan(ctx, -13, -8, 0.3);
  const rt = P.rng(44);
  for (let i = 0; i < 12; i++) (i % 2 ? pohon : pohonRindang)(ctx, -20 - rt() * 30, -10 - rt() * 30, 5 + rt() * 3);
  for (let i = 0; i < 12; i++) (i % 2 ? pohon : pohonRindang)(ctx, 20 + rt() * 30, -10 - rt() * 30, 5 + rt() * 3);
  latarJauh(ctx);
  return {
    stalls,
    update(S, f) { for (const s of stalls) s.rotation.z = Math.sin(f * 0.05 + s.position.x) * 0.01; },
  };
}

// ================= SEKOLAH =================
// Gedung sekolah panjang + tiang bendera + lapangan rumput.
// Bendera: kain merah-putih sederhana (dua kotak), berkibar lewat rotasi.
// S = { upacara 0..1 } — bendera naik saat upacara.
export function bangunSekolah(ctx, opts = {}) {
  const { THREE, add, tbox, box, M, P, world, DECK, toon } = ctx;
  const ground = add(new THREE.PlaneGeometry(400, 400), M.grass, 0, DECK - 0.02, -20, world, { cast: false });
  ground.rotation.x = -Math.PI / 2;
  add(tbox(24, 0.3, 16, 2), M.dirt, 0, DECK - 0.14, 2, world, { cast: false });
  // gedung: panjang, pintu + 4 jendela menghadap lapangan (z +)
  const gedung = new THREE.Group(); gedung.position.set(0, DECK, -12); world.add(gedung);
  add(tbox(16, 4.5, 5, 2), M.plaster2, 0, 2.25, 0, gedung);
  const atap = add(new THREE.ConeGeometry(12, 2.2, 4), M.roof, 0, 5.6, 0, gedung);
  atap.rotation.y = Math.PI / 4; atap.scale.set(1.5, 1, 0.55);
  add(box(1.2, 2.2, 0.1), M.door, 0, 1.1, 2.53, gedung, { cast: false });
  for (const s of [-1, 1]) for (const dx of [3.2, 6.2])
    add(box(1.0, 1.0, 0.1), M.window, s * dx, 2.6, 2.53, gedung, { cast: false });
  // tiang bendera di tengah lapangan
  const tiang = new THREE.Group(); tiang.position.set(0, DECK, -2); world.add(tiang);
  add(new THREE.CylinderGeometry(0.08, 0.1, 6, 8), M.iron, 0, 3, 0, tiang);
  const bendera = new THREE.Group(); bendera.position.set(0, 5.2, 0); tiang.add(bendera);
  add(box(0.9, 0.35, 0.02), toon({ color: '#e02020' }), 0.45, 0.18, 0, bendera);
  add(box(0.9, 0.35, 0.02), toon({ color: '#f4f1ea' }), 0.45, -0.18, 0, bendera);
  // pagar rendah di kiri-kanan lapangan (jangan di depan panggung)
  for (const sx of [-1, 1]) for (let i = 0; i < 5; i++)
    add(tbox(0.14, 1.0, 0.14, 1), M.beam, sx * 12, DECK + 0.5, -6 + i * 2.4, world);
  const rt = P.rng(44);
  for (let i = 0; i < 10; i++) (i % 2 ? pohon : pohonRindang)(ctx, -18 - rt() * 20, -14 - rt() * 10, 5 + rt() * 3);
  for (let i = 0; i < 10; i++) (i % 2 ? pohon : pohonRindang)(ctx, 18 + rt() * 20, -14 - rt() * 10, 5 + rt() * 3);
  latarJauh(ctx);
  return {
    gedung, tiang, bendera,
    update(S, f) {
      bendera.position.y = 5.2 - (1 - (S.upacara ?? 1)) * 3.5;
      bendera.rotation.y = Math.sin(f * 0.08) * 0.12;
    },
  };
}

// ================= DESA =================
// Rumah-rumah jarang + sawah hijau + sumur + pohon rindang.
// S = {} (tidak ada animasi dunia, hanya angin di pohon lewat main.js kalau mau).
export function bangunDesa(ctx, opts = {}) {
  const { THREE, add, tbox, M, P, world, DECK } = ctx;
  const ground = add(new THREE.PlaneGeometry(400, 400), M.grass, 0, DECK - 0.02, -20, world, { cast: false });
  ground.rotation.x = -Math.PI / 2;
  const rh = P.rng(opts.seed ?? 12);
  const houses = [];
  for (const [x, z] of [[-10, -13], [-2, -15], [6, -14], [14, -12], [-16, -4], [16, -5]])
    houses.push(rumah(ctx, x, z, 4 + rh() * 2, 4 + rh() * 1.5, 3.2 + rh() * 1.5, rh() * 0.6 - 0.3, rh() < 0.5 ? M.plaster : M.plaster2));
  // sawah: petak-petak hijau muda di kiri lapangan
  for (let i = 0; i < 6; i++)
    add(tbox(6, 0.25, 4, 2), M.grass, -22 + (i % 3) * 7, DECK - 0.1, 6 + Math.floor(i / 3) * 5, world, { cast: false });
  sumur(ctx, 9, 2);
  const rt = P.rng(44);
  for (let i = 0; i < 30; i++) (i % 3 ? pohon : pohonRindang)(ctx, (rt() - 0.5) * 90, -10 - rt() * 50, 5 + rt() * 4);
  for (let i = 0; i < 12; i++) add(new THREE.SphereGeometry(0.9 + rt() * 0.8, 10, 8), M.bush, (rt() - 0.5) * 60, DECK + 0.3, -16 - rt() * 12, world).scale.y = 0.7;
  latarJauh(ctx);
  return { houses, update() {} };
}
