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
- ADEGAN PER SHOT (v2.1, 30 Nov 2026 — perbaikan setelah Papa menolak
  Eps 3 "Harga di Pasar"): tiap shot diklasifikasi dari teks frasanya
  (kata kunci Bahasa Indonesia, tabel ADEGAN) menjadi satu tipe adegan:
  props yang tampil, fokus kamera, dan pemeran + aksinya. Shot tanpa
  kata kunci MEWARISI adegan shot sebelumnya (kelanjutan kalimat),
  bukan kembali ke alun-alun. Dua shot berurutan tidak boleh memakai
  framing kamera yang sama.
- Cahaya: siang -> golden -> malam HANYA di shot terakhir (malam tidak
  pernah di tengah cerita siang).
- Shot menutup SEMUA frame tanpa celah: tiap shot b = (a shot berikut - 1),
  shot terakhir b = TOTAL-1, shot pertama a = 0. Jeda antar frasa milik
  shot yang berjalan. Fallback shotAt() memakai shot terdekat sebelumnya,
  TIDAK PERNAH shot terakhir (dulu celah 214 frame di Eps 3 membuat adegan
  akhir malam berkedip 19x di tengah video).
- Framing 'dekat' memandang pemeran utama (bukan fokus adegan) dan tanpa
  geser samping selama shot, supaya subjek utuh di frame (dulu s6 Eps 3:
  wajah pedagang setengah keluar frame di detik 14).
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

# ================= ADEGAN PER SHOT =================
# Satu adegan berbeda per shot — perbaikan 30 Nov 2026 setelah Papa
# menolak Eps 3 "Harga di Pasar": videonya cuma satu alun-alun yang sama,
# kamera ayun bolak-balik (pola A/B/C), tokoh berdiri diam, tidak ada
# kios/papan harga/pot cabai/buku/pengumuman, dan malam datang terlalu cepat.
#
# Cara kerja: teks tiap shot dicocokkan dengan "kunci" (regex Bahasa
# Indonesia, urutan = prioritas, yang pertama cocok menang). Tiap adegan
# menentukan: props yang tampil (dibangun sekali di
# presets/dunia-indonesia.js bangunPropsAdegan, disembunyikan kecuali
# adegan itu aktif), titik fokus kamera, framing yang disukai, dan
# pemeran + aksinya (pose roman.js yang sudah ada: L/R 'up'/'point'/
# 'reach'/'cross'/'hip'/'belly'/'cheek'/'wave'/'hang', headTilt, tilt,
# step untuk berjalan).
#
# GENERIK, bukan hardcode Eps 3: episode lain (jalan berlubang, banjir,
# urus surat, rapat) ikut kebagian lewat adegan jalan/banjir/surat/rapat.
# "fokus": [x, y-relatif-DECK, z] — titik yang disorot kamera.
# "pemeran": siapa boleh "hero" (= tokoh[0]), "mayor", atau nama karakter
#   OUTFITS — termasuk yang tidak ada di daftar tokoh episode (mis.
#   ibuPasar di Eps 3): itu tokoh adegan, bukan tokoh utama, dan tetap
#   digambar dari OUTFITS yang sama jadi gayanya konsisten.
# "masuk"/"lewat": tokoh berjalan masuk/melintas; "pemicu" = regex frasa
#   yang memicu gerakannya, "dari"/"ke" = posisi x awal/akhir.
# "varian": (regex, override pemeran) — adegan yang sama dengan ekspresi
#   berbeda, mis. menawar (tegang) vs mengalah (lega).
ADEGAN = [
    {"id": "pengumuman", "label": "Pengumuman ditempel",
     "kunci": [r"pengumuman", r"menempel", r"ditempel"],
     "props": ["papanPengumuman"], "fokus": [0.9, 1.35, -0.9],
     "framing": ["tengah", "dekat", "lebar"],
     "pemeran": [
         {"siapa": "pedagang", "pos": [0.3, 0.2], "expr": "neutral", "L": "hang", "R": "up"},
         {"siapa": "satpam", "pos": [-1.3, -0.4], "expr": "neutral", "L": "hang", "R": "hang"},
     ]},
    {"id": "pot_hilang", "label": "Pot cabai dicuri",
     "kunci": [r"dicolong", r"dicuri", r"hilang"],
     "props": ["potKosong"], "fokus": [0.2, 0.55, 0.7],
     "framing": ["dekat", "tengah", "lebar"],
     "pemeran": [
         {"siapa": "ibuPasar", "pos": [0.2, -0.3], "expr": "shock", "L": "cheek", "R": "hang", "tilt": 6, "headTilt": 10},
         {"siapa": "pedagang", "pos": [-1.4, -0.4], "expr": "nervous", "L": "hang", "R": "hang"},
     ]},
    {"id": "walikota", "label": "Wali kota datang / bicara",
     "kunci": [r"wali kota", r"walikota", r"\bmayor\b", r"secukupnya"],
     "props": [], "fokus": [0.3, 1.3, -0.2],
     "framing": ["lebar", "jauh"],
     "masuk": {"siapa": "mayor", "pemicu": r"datang", "dari": 3.2},
     "pemeran": [
         {"siapa": "mayor", "pos": [1.1, -0.7], "expr": "stern", "L": "hang", "R": "up"},
         {"siapa": "guru", "pos": [-1.2, 0.2], "expr": "nervous", "L": "hang", "R": "hang"},
         {"siapa": "pedagang", "pos": [-0.2, 0.5], "expr": "neutral", "L": "hang", "R": "hang"},
     ]},
    {"id": "pot", "label": "Menanam cabai di pot",
     "kunci": [r"menanam", r"pot cabai", r"\bpot\b"],
     "props": ["potCabai"], "fokus": [0.2, 0.55, 0.7],
     "framing": ["tengah", "dekat", "lebar"],
     "pemeran": [
         {"siapa": "ibuPasar", "pos": [0.2, -0.3], "expr": "neutral", "L": "hang", "R": "hang", "tilt": 10, "headTilt": 12},
         {"siapa": "pedagang", "pos": [-1.4, -0.4], "expr": "smile", "L": "hang", "R": "hang"},
     ]},
    {"id": "buku", "label": "Pak RT mencatat di buku",
     "kunci": [r"buku", r"mencatat", r"catat"],
     "props": ["buku"], "fokus": [-0.5, 1.25, 0.4],
     "framing": ["dekat", "tengah", "lebar"],
     "pemeran": [
         {"siapa": "pakRT", "pos": [-0.9, 0.4], "expr": "neutral", "L": "cross", "R": "cross", "headTilt": 14},
         {"siapa": "guru", "pos": [0.9, -0.6], "expr": "neutral", "L": "hang", "R": "hang"},
     ]},
    {"id": "hitung_uang", "label": "Guru menghitung uang",
     "kunci": [r"menghitung uang", r"hitung.*uang", r"uang belanja"],
     "props": ["uang"], "fokus": [-0.5, 1.3, 0.5],
     "framing": ["dekat", "tengah", "lebar"],
     "pemeran": [
         {"siapa": "guru", "pos": [-0.9, 0.4], "expr": "nervous", "L": "cross", "R": "cross", "headTilt": 14},
         {"siapa": "ibuPasar", "pos": [1.0, -0.6], "expr": "neutral", "L": "hang", "R": "hang"},
     ]},
    {"id": "janji", "label": "Janji naik tahun depan",
     "kunci": [r"tahun depan", r"janji"],
     "props": [], "fokus": [0.2, 1.3, -0.2],
     "framing": ["lebar", "jauh"],
     "pemeran": [
         {"siapa": "mayor", "pos": [1.1, -0.7], "expr": "grin", "L": "hang", "R": "up"},
         {"siapa": "guru", "pos": [-1.0, 0.3], "expr": "nervous", "L": "hang", "R": "hang"},
     ]},
    {"id": "gaji", "label": "Gaji tidak naik",
     "kunci": [r"gaji"],
     "props": ["dompet"], "fokus": [-0.5, 1.2, 0.5],
     "framing": ["dekat", "tengah", "lebar"],
     "pemeran": [
         {"siapa": "guru", "pos": [-0.9, 0.4], "expr": "pained", "L": "hip", "R": "hip", "headTilt": 8},
         {"siapa": "pedagang", "pos": [1.0, -0.5], "expr": "nervous", "L": "hang", "R": "hang"},
     ]},
    {"id": "tawar", "label": "Ibu pasar menawar",
     "kunci": [r"menawar", r"tawar", r"mengalah"],
     "props": ["kiosDekat"], "fokus": [-0.3, 1.3, -0.6],
     "framing": ["lebar", "jauh"],
     "pemeran": [
         {"siapa": "ibuPasar", "pos": [-1.3, 0.3], "expr": "stern", "L": "hang", "R": "point"},
         {"siapa": "pedagang", "pos": [0.6, 0.3], "expr": "nervous", "L": "belly", "R": "hang"},
     ],
     "varian": [
         (r"mengalah", {"pedagang": {"expr": "relief", "L": "hang", "R": "hang"},
                        "ibuPasar": {"expr": "smile", "L": "hang", "R": "hang"}}),
     ]},
    {"id": "senyum", "label": "Senyum",
     "kunci": [r"senyum"],
     "props": [], "fokus": [-0.3, 1.4, 0.0],
     "framing": ["dekat", "tengah", "lebar"],
     "pemeran": [
         {"siapa": "pedagang", "pos": [-0.9, 0.4], "expr": "smile", "L": "up", "R": "up"},
         {"siapa": "ibuPasar", "pos": [0.8, 0.2], "expr": "smile", "L": "hang", "R": "wave", "wv": True},
     ]},
    {"id": "lewat", "label": "Guru lewat",
     "kunci": [r"lewat"],
     "props": [], "fokus": [-0.7, 1.3, 0],
     "framing": ["lebar", "jauh", "tengah"],
     "lewat": {"siapa": "guru", "pemicu": r"lewat", "dari": -3.2, "ke": 2.2},
     "pemeran": [
         {"siapa": "guru", "pos": [2.2, -0.6], "expr": "neutral", "L": "hang", "R": "hang"},
         {"siapa": "pedagang", "pos": [-0.9, 0.4], "expr": "neutral", "L": "hang", "R": "hang"},
     ]},
    {"id": "alasan", "label": "Alasan harga naik",
     "kunci": [r"katanya", r"karena"],
     "props": ["papanHarga"], "fokus": [-0.7, 1.4, -1.0],
     "framing": ["tengah", "lebar", "jauh"],
     "pemeran": [
         {"siapa": "pedagang", "pos": [0.7, 0.4], "expr": "nervous", "L": "hang", "R": "point"},
         {"siapa": "ibuPasar", "pos": [-1.8, -0.3], "expr": "nervous", "L": "hang", "R": "hang"},
     ],
     "varian": [
         (r"pokoknya naik", {"pedagang": {"expr": "nervous", "L": "up", "R": "up"}}),
     ]},
    {"id": "papan_harga", "label": "Papan harga naik",
     "kunci": [r"papan harga", r"harga naik", r"harga.*berubah", r"cabai naik", r"bawang naik", r"telur.*naik"],
     "props": ["papanHarga"], "fokus": [-0.7, 1.4, -1.0],
     "framing": ["tengah", "lebar", "jauh"],
     "pemeran": [
         {"siapa": "pedagang", "pos": [0.7, 0.4], "expr": "neutral", "L": "hang", "R": "point"},
         {"siapa": "ibuPasar", "pos": [-1.8, -0.3], "expr": "shock", "L": "hang", "R": "hang"},
     ]},
    {"id": "pasar_pagi", "label": "Pagi di pasar",
     "kunci": [r"pagi di pasar", r"di pasar"],
     "props": ["kiosDekat"], "fokus": [-0.5, 1.3, -0.8],
     "framing": ["lebar", "jauh"],
     "pemeran": [
         {"siapa": "pedagang", "pos": [-0.9, 0.4], "expr": "smile", "L": "hang", "R": "wave", "wv": True},
         {"siapa": "ibuPasar", "pos": [0.9, 0.0], "expr": "neutral", "L": "hang", "R": "hang"},
     ]},
    {"id": "jalan", "label": "Jalan berlubang",
     "kunci": [r"lubang", r"jalan.*(rusak|berlubang|diperbaiki)", r"kolam lele", r"meteran"],
     "props": ["lubangJalan"], "fokus": [0, 0.4, 0.6],
     "framing": ["tengah", "lebar", "jauh"],
     "pemeran": [
         {"siapa": "pedagang", "pos": [-0.9, 0.4], "expr": "nervous", "L": "hang", "R": "point", "headTilt": 12},
         {"siapa": "pakRT", "pos": [1.0, -0.5], "expr": "stern", "L": "hip", "R": "hang"},
     ]},
    {"id": "banjir", "label": "Banjir",
     "kunci": [r"banjir", r"hujan", r"selokan", r"sungai", r"air naik"],
     "props": ["genanganBanjir"], "fokus": [0, 1.0, 0.3],
     "framing": ["lebar", "jauh", "tengah"],
     "pemeran": [
         {"siapa": "pedagang", "pos": [-0.9, 0.4], "expr": "nervous", "L": "up", "R": "up"},
         {"siapa": "satpam", "pos": [1.0, -0.5], "expr": "neutral", "L": "hang", "R": "hang"},
     ]},
    {"id": "surat", "label": "Urus surat",
     "kunci": [r"surat", r"\bktp\b", r"fotokopi", r"stempel", r"tanda tangan", r"antre", r"antri", r"nomor.*dipanggil"],
     "props": ["tumpukSurat"], "fokus": [0.4, 1.1, -0.5],
     "framing": ["tengah", "lebar", "jauh"],
     "pemeran": [
         {"siapa": "pakRT", "pos": [0.9, -0.2], "expr": "neutral", "L": "hang", "R": "point"},
         {"siapa": "satpam", "pos": [-1.2, 0.2], "expr": "neutral", "L": "hang", "R": "hang"},
     ]},
    {"id": "rapat", "label": "Rapat",
     "kunci": [r"rapat", r"anggaran", r"snack"],
     "props": ["mejaRapat"], "fokus": [0, 1.1, -0.6],
     "framing": ["jauh", "lebar"],
     "pemeran": [
         {"siapa": "mayor", "pos": [1.1, -0.7], "expr": "stern", "L": "hang", "R": "up"},
         {"siapa": "pedagang", "pos": [-1.0, 0.3], "expr": "nervous", "L": "hang", "R": "hang"},
         {"siapa": "pakRT", "pos": [0.2, -0.9], "expr": "neutral", "L": "hang", "R": "hang"},
     ]},
    {"id": "alun", "label": "Alun-alun (umum)",
     "kunci": [],
     "props": [], "fokus": [0, 1.2, -0.5],
     "framing": ["tengah", "lebar", "jauh", "samping"],
     "pemeran": None},  # dibuat dari daftar tokoh (layout lama)
]
ADEGAN_BY_ID = {a["id"]: a for a in ADEGAN}

# Framing kamera relatif ke titik fokus adegan (fokus = [x, y-absolut, z]).
# Frame 9:16 sempit: lebar frame ~0.30-0.47 x jarak (tergantung fov).
# "jarak" = jarak kamera dari fokus (sumbu z), "samping" = geser x,
# "naik" = kamera di atas titik fokus. Di dalam satu shot kamera hanya
# dorong masuk pelan (jarak -7%) — bukan ayun ke posisi jauh lain.
FRAMING = {
    "dekat":  {"fov": 32, "jarak": 3.6, "samping": 0.2, "naik": 0.55},
    "tengah": {"fov": 36, "jarak": 5.0, "samping": -0.8, "naik": 0.75},
    "lebar":  {"fov": 42, "jarak": 6.8, "samping": 1.2, "naik": 1.1},
    "jauh":   {"fov": 44, "jarak": 9.5, "samping": 0.4, "naik": 1.6},
    "samping": {"fov": 34, "jarak": 4.4, "samping": 2.2, "naik": 0.6},
}
DECK_Y = 6  # sama dengan DECK di story.js


def fokus_abs(adegan):
    fx, fy, fz = adegan["fokus"]
    return [fx, DECK_Y + fy, fz]


def _look_abs(s):
    """Titik pandang kamera untuk satu shot (koordinat absolut).
    Framing 'dekat' memandang pemeran utama (pemeran pertama adegan):
    posisi pemeran [x, z] di panggung -> [x, DECK + 1.35 (kepala), z].
    Framing lain memandang fokus adegan."""
    if s["framing"] == "dekat":
        pm = (s["adegan"]["pemeran"] or [None])[0]
        if pm is not None:
            return [pm["pos"][0], DECK_Y + 1.35, pm["pos"][1]]
    return fokus_abs(s["adegan"])


def klasifikasi_adegan(shots):
    """Tiap shot -> adegan dari teksnya. Shot tanpa kata kunci MEWARISI
    adegan shot sebelumnya (kelanjutan kalimat), bukan kembali ke alun."""
    prev = ADEGAN_BY_ID["alun"]
    for s in shots:
        teks = s["text"].lower()
        adegan = None
        for cand in ADEGAN:
            if cand["kunci"] and any(re.search(p, teks) for p in cand["kunci"]):
                adegan = cand
                break
        if adegan is None:
            adegan = prev
        # salin supaya varian per-shot tidak mengubah tabel global
        adegan = json.loads(json.dumps(adegan))
        for pat, override in adegan.get("varian") or []:
            if re.search(pat, teks):
                for pm in adegan["pemeran"] or []:
                    if pm["siapa"] in override:
                        pm.update(override[pm["siapa"]])
        s["adegan"] = adegan
        prev = adegan
    return shots


def tetapkan_framing(shots):
    """Pilih framing tiap shot dari daftar kesukaan adegannya — tidak
    pernah sama dengan shot sebelumnya (aturan anti-bolak-balik), dan
    daftarnya diputar per nomor shot supaya adegan yang sama di shot
    berbeda tidak memakai framing yang sama terus (dulu s2 dan s7
    'papan harga' tampil nyaris identik). Shot terakhir tidak boleh
    'dekat' — cliffhanger harus menampilkan tokoh utamanya dengan jelas
    (dulu shot akhir malam + dekat = hero di luar frame, gelap).
    Disimpan di s['framing'] supaya PLAN.md dan story.js sama."""
    prev = None
    n = len(shots)
    for i, s in enumerate(shots):
        prefs = s["adegan"]["framing"]
        rot = prefs[i % len(prefs):] + prefs[:i % len(prefs)]
        if i == n - 1:
            rot = [f for f in rot if f != "dekat"] or rot
        s["framing"] = next((f for f in rot if f != prev), rot[0])
        prev = s["framing"]
    return shots


def jendela_frasa(shot, pemicu):
    """Frame [fa, fb] frasa yang cocok dengan regex pemicu di dalam shot
    (diperlebar +-15 frame, minimal 45 frame) — untuk gerakan masuk.
    Mengembalikan None kalau pemicu tidak ada di shot ini: gerakan masuk
    HANYA boleh di shot yang mengandung frasanya. Dulu fallback-nya
    seluruh shot, sehingga wali kota berjalan masuk LAGI di shot
    lanjutannya (s15 Eps 3) dan di tengah shot masih di luar frame."""
    for p in shot["phrases"]:
        if re.search(pemicu, p["text"].lower()):
            fa = int(round(p["s"] * FPS)) - 15
            fb = int(round(p["e"] * FPS)) + 15
            break
    else:
        return None
    fa = max(shot["a"], fa)
    fb = min(shot["b"], fb)
    if fb - fa < 45:
        mid = (fa + fb) // 2
        fa = max(shot["a"], mid - 22)
        fb = min(shot["b"], mid + 23)
    return fa, fb


def merge_shots(phrases, total):
    """Frasa -> shot: [{phrases, a (frame), b (frame), text}].

    TUTUP CELAH (perbaikan 30 Nov 2026 — bug celah antar-shot): jeda
    antar frasa dari timing.py meninggalkan frame yang tidak masuk shot
    mana pun (Eps 3: 19 celah, 214 frame, ~12% video); shotAt() lalu
    fallback ke shot TERAKHIR (adegan akhir: malam), sehingga adegan
    akhir berkedip di tengah video. Tiap shot diperpanjang sampai frame
    sebelum shot berikutnya; shot terakhir sampai frame terakhir video
    (TOTAL-1); shot pertama mulai frame 0. Jeda antar frasa jadi milik
    shot yang sedang berjalan — adegannya tidak berubah di jeda, yang
    memang benar: narasi berhenti sebentar, gambarnya tetap.
    """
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
        s["b"] = (shots[i + 1]["a"] - 1) if i + 1 < len(shots) else total - 1
    shots[0]["a"] = 0
    return shots


def assign_lights(shots):
    """Siang -> golden -> malam HANYA di shot terakhir. Malam tidak pernah
    di tengah cerita siang (perbaikan 30 Nov 2026: dulu malam mulai dari
    detik 44 padahal cerita masih siang di pasar)."""
    n = len(shots)
    for i, s in enumerate(shots):
        if i == n - 1 and n >= 4:
            s["light"] = "night"
        elif i / max(n, 1) >= 0.6:
            s["light"] = "golden"
        else:
            s["light"] = "day"
    return shots




def cam_keys_scene(focus, framing, a, b, look=None, drift=True):
    """Kunci kamera per adegan: kamera menghadap titik fokus adegan dan
    hanya dorong masuk pelan (jarak -7%) selama shot. Tidak ada ayun ke
    posisi jauh lain di dalam satu shot (itu 'bolak-balik' yang dulu).

    look: titik yang dipandang kamera — default = fokus adegan. Untuk
    framing 'dekat', look = posisi pemeran utama (bukan fokus adegan):
    dulu kamera memandang fokus sementara pemeran utama 0,6 m di samping
    fokus, jadi wajahnya sudah di tepi frame sejak awal shot.
    drift=False untuk 'dekat': geser samping dimatikan — dulu kunci akhir
    menggeser samping +0,3 sehingga subjek terdorong keluar frame selama
    shot (Eps 3 s6: wajah pedagang setengah keluar frame di detik 14).
    Dorong masuk pelan (jarak -7%) saja sudah cukup untuk close-up.
    """
    fr = FRAMING[framing]
    fx, fy, fz = focus
    lx, ly, lz = look if look is not None else focus
    d = max(b - a, 30)

    def key(f, samping, jarak, fov):
        return {"f": f,
                "pos": [round(fx + samping, 2), round(fy + fr["naik"], 2), round(fz + jarak, 2)],
                "look": [round(lx, 2), round(ly, 2), round(lz, 2)],
                "fov": fov}
    last_samping = fr["samping"] + 0.3 if drift else fr["samping"]
    return [
        key(a, fr["samping"], fr["jarak"], fr["fov"]),
        key(a + int(d * 0.5), fr["samping"] * 0.85, fr["jarak"] * 0.97, fr["fov"]),
        key(b, last_samping, fr["jarak"] * 0.93, fr["fov"] - 1),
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


def _pemeran_alun(tokoh, i, n, last, cliffhanger):
    """Layout lama untuk adegan 'alun' (fallback): hero tengah, mayor
    kanan, tokoh lain di kiri/kanan dalam depth."""
    hero = tokoh[0]
    others = [t for t in tokoh[1:] if t != "mayor"]
    has_mayor = "mayor" in tokoh and hero != "mayor"
    pos_lain = [[-2.2, -1.7], [0.9, -1.7], [-1.6, -2.8], [1.6, -2.8]]
    if last and cliffhanger:
        hero_pm = {"siapa": hero, "pos": [-0.9, 0.4], "expr": "shock", "L": "cheek", "R": "hang"}
        mayor_pm = {"siapa": "mayor", "pos": [1.1, -0.7], "expr": "nervous", "L": "hang", "R": "hang"}
        other_pm = [{"siapa": t, "pos": p, "expr": "nervous", "L": "cheek", "R": "hang"}
                    for t, p in zip(others, pos_lain)]
    elif last:
        hero_pm = {"siapa": hero, "pos": [-0.9, 0.4], "expr": "smile", "L": "up", "R": "up", "bob": "singBob(f, 11)"}
        mayor_pm = {"siapa": "mayor", "pos": [1.1, -0.7], "expr": "smile", "L": "hang", "R": "hang"}
        other_pm = [{"siapa": t, "pos": p, "expr": "smile", "L": "wave", "R": "hang", "wv": True}
                    for t, p in zip(others, pos_lain)]
    elif i == 0:
        hero_pm = {"siapa": hero, "pos": [-0.9, 0.4],
                   "expr": "sing" if hero == "penyanyi" else "neutral", "L": "up", "R": "up", "bob": "singBob(f, 11)"}
        mayor_pm = {"siapa": "mayor", "pos": [1.1, -0.7], "expr": "stern", "L": "hang", "R": "hang"}
        other_pm = [{"siapa": t, "pos": p, "expr": "neutral", "L": "hang", "R": "hang"}
                    for t, p in zip(others, pos_lain)]
    else:
        hero_pm = {"siapa": hero, "pos": [-0.9, 0.4], "expr": "neutral", "L": "hang", "R": "hang"}
        mayor_pm = {"siapa": "mayor", "pos": [1.1, -0.7], "expr": "neutral", "L": "hang", "R": "hang"}
        other_pm = [{"siapa": t, "pos": p, "expr": "neutral", "L": "hang", "R": "hang"}
                    for t, p in zip(others, pos_lain)]
    out = [hero_pm]
    if has_mayor:
        out.append(mayor_pm)
    return out + other_pm


def _actor_js(pm, hero, seed, walk=None):
    """Satu pemeran -> baris-baris JS di actorsAt. walk =
    ('masuk'|'lewat', dari, ke, fa, fb): posisi x dihitung dari f
    (tokoh berjalan masuk dari luar frame / melintas panggung)."""
    who = pm["siapa"]
    name = hero if who == "hero" else who
    opts = [("seed", seed), ("expr", pm.get("expr", "neutral")),
            ("L", pm.get("L", "hang")), ("R", pm.get("R", "hang"))]
    for k in ("headTilt", "tilt", "look", "lift"):
        if pm.get(k) is not None:
            opts.append((k, pm[k]))
    if pm.get("bob"):
        opts.append(("bob", pm["bob"]))  # ekspresi JS, jangan dikutip
    if pm.get("wv"):
        opts.append(("wv", "q(f * 0.4, 1)"))
    lines = []
    x, z = pm["pos"]
    if walk:
        kind, dari, ke, fa, fb = walk
        if kind == "masuk":
            lines.append("      const wx = %s + (%s - %s) * (1 - smooth(ramp(f, %d, %d)));" % (
                js_num(ke), js_num(dari), js_num(ke), fa, fb))
        else:  # lewat: melintas sepanjang shot
            lines.append("      const wx = %s + (%s - %s) * smooth(ramp(f, %d, %d));" % (
                js_num(dari), js_num(ke), js_num(dari), fa, fb))
        opts.append(("step", "(f - %d) * 0.08" % fa))
        pos_js = "[wx, DECK, %s]" % js_num(z)
    else:
        pos_js = "[%s, DECK, %s]" % (js_num(x), js_num(z))
    parts = []
    for k, v in opts:
        if k in ("expr", "L", "R"):
            parts.append("%s: '%s'" % (k, v))
        else:
            parts.append("%s: %s" % (k, v))
    opts_js = "{ %s }" % ", ".join(parts)
    scale = ", { s: 0.75 }" if name in ("anakSekolah", "child") else ""
    if name == "mayor":
        lines.append("      mayor(%s, %s%s);" % (opts_js, pos_js, scale))
    else:
        lines.append("      folk('%s', %s, %s%s);" % (name, opts_js, pos_js, scale))
    return lines


def build_story_js(judul, dunia, tokoh, shots, total, phrases_comment, cliffhanger=False):
    hero = tokoh[0]
    n = len(shots)
    night_start = next((s["a"] for s in shots if s["light"] == "night"), total + 100)
    last_a = shots[-1]["a"]

    shots_js = ",\n  ".join(
        "{ id: '%s', a: %d, b: %d, light: '%s', scene: '%s', focus: [%s], look: [%s] }" % (
            s["id"], s["a"], s["b"], s["light"], s["adegan"]["id"],
            ", ".join(js_num(v) for v in fokus_abs(s["adegan"])),
            ", ".join(js_num(v) for v in _look_abs(s)))
        for s in shots)
    # kamera: framing per adegan, tidak pernah sama dengan shot sebelumnya;
    # shot terakhir roll -3. Framing 'dekat' memandang pemeran utama dan
    # tanpa geser samping (lihat cam_keys_scene) supaya subjek utuh di
    # frame selama seluruh shot.
    cams_lines = []
    for i, s in enumerate(shots):
        fr = s["framing"]
        keys = cam_keys_scene(fokus_abs(s["adegan"]), fr, s["a"], s["b"],
                              look=_look_abs(s), drift=(fr != "dekat"))
        if i == n - 1:
            keys[-1]["roll"] = -3
        cams_lines.append("  %s: [\n    %s,\n  ]," % (
            s["id"], ",\n    ".join(fmt_key(k) for k in keys)))
    cams_js = "\n".join(cams_lines)

    # tokoh: pemeran + aksi per adegan (bukan layout yang sama di semua shot)
    cases = []
    for i, s in enumerate(shots):
        last = i == n - 1
        adegan = s["adegan"]
        if adegan["pemeran"] is None:
            pemeran = _pemeran_alun(tokoh, i, n, last, cliffhanger)
        else:
            pemeran = [dict(pm) for pm in adegan["pemeran"]]
            if last and cliffhanger:
                # SERIES: episode biasa berakhir cliffhanger (kaget + tegang),
                # bukan senyum. Hanya episode terakhir musim yang resolusi.
                for pm in pemeran:
                    who = hero if pm["siapa"] == "hero" else pm["siapa"]
                    if who == hero:
                        pm.update({"expr": "shock", "L": "cheek", "R": "hang"})
                    else:
                        pm.update({"expr": "nervous"})
                    pm.pop("tilt", None)
                    pm.pop("headTilt", None)
                    pm.pop("bob", None)
            elif last:
                for pm in pemeran:
                    who = hero if pm["siapa"] == "hero" else pm["siapa"]
                    if who == hero:
                        pm.update({"expr": "smile", "L": "up", "R": "up", "bob": "singBob(f, 11)"})
                    else:
                        pm.update({"expr": "smile", "L": "hang", "R": "wave", "wv": True})
                    pm.pop("tilt", None)
                    pm.pop("headTilt", None)
        lines = []
        for j, pm in enumerate(pemeran):
            who = hero if pm["siapa"] == "hero" else pm["siapa"]
            seed = 11 if who == hero else (3 if who == "mayor" else 21 + j)
            walk = None
            if adegan.get("masuk") and adegan["masuk"]["siapa"] == who:
                jendela = jendela_frasa(s, adegan["masuk"]["pemicu"])
                if jendela:
                    fa, fb = jendela
                    walk = ("masuk", adegan["masuk"]["dari"], pm["pos"][0], fa, fb)
                # tanpa pemicu di shot ini: tokoh sudah di posisi akhir
            elif adegan.get("lewat") and adegan["lewat"]["siapa"] == who:
                if jendela_frasa(s, adegan["lewat"]["pemicu"]):
                    walk = ("lewat", adegan["lewat"]["dari"], adegan["lewat"]["ke"], s["a"], s["b"])
            lines.extend(_actor_js(pm, hero, seed, walk))
        cases.append("    case '%s': {\n%s\n      break;\n    }" % (s["id"], "\n".join(lines)))

    # efek: not musik di titik fokus tiap shot + daun di siang
    fx_lines = []
    for s in shots:
        fx = fokus_abs(s["adegan"])
        fx_lines.append(
            "  if (S.id === '%s') push(note(f, %d, %s, DECK + 2.3, 0.7, 110, '#2a4a7a', T));"
            % (s["id"], s["a"] + 5, js_num(fx[0])))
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
export const shotAt = (f) => {
  for (const s of SHOTS) if (f >= s.a && f <= s.b) return s;
  // Pengaman — tidak boleh terjadi kalau shot menutup semua frame:
  // frame di luar rentang memakai shot TERDEKAT SEBELUMNYA, bukan shot
  // terakhir. Dulu fallback ke shot terakhir membuat adegan akhir
  // (malam) berkedip di celah antar-shot (Eps 3 v2: 19x).
  let prev = SHOTS[0];
  for (const s of SHOTS) { if (s.a <= f) prev = s; else break; }
  return prev;
};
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
  const focus = S.look || S.focus || [0, 7.0, -2]; // titik pandang kamera (bukan fokus adegan)
  return { focus: dist(C.pos, focus), cinf: 10 };
};

// ---------- world state ----------
export const worldAt = (f) => {
  const S = shotAt(f);
  const night = S.light === 'night';
  let doors = 0;
  if (f >= __NIGHT_START__) doors = smooth(ramp(f, __NIGHT_START__, __NIGHT_START__ + 60));
  return { night, doors, sign: 0, tear: 0, helmet: null, scene: S.scene };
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
        ad = s["adegan"]
        props = ", ".join(ad["props"]) or "-"
        if ad["pemeran"] is None:
            pemeran = "layout tokoh (alun-alun)"
        else:
            pms = [dict(pm) for pm in ad["pemeran"]]
            if i == len(shots) - 1 and series_info:
                # Samakan dengan override shot akhir di build_story_js
                # (cliffhanger: hero shock, lain nervous; resolusi: senyum).
                # Dulu PLAN.md menampilkan pemeran mentah (pedagang "neutral"
                # di shot akhir) padahal render-nya sudah shock.
                hero = tokoh[0]
                for pm in pms:
                    who = hero if pm["siapa"] == "hero" else pm["siapa"]
                    if not series_info.get("terakhir"):
                        if who == hero:
                            pm.update({"expr": "shock", "L": "cheek", "R": "hang"})
                        else:
                            pm.update({"expr": "nervous"})
                    else:
                        if who == hero:
                            pm.update({"expr": "smile", "L": "up", "R": "up"})
                        else:
                            pm.update({"expr": "smile", "L": "hang", "R": "wave"})
                    pm.pop("tilt", None)
                    pm.pop("headTilt", None)
                    pm.pop("bob", None)
            pemeran = "; ".join(
                "%s: %s (%s/%s%s%s)" % (
                    pm["siapa"], pm.get("expr", "neutral"), pm.get("L", "hang"), pm.get("R", "hang"),
                    ", kepala menunduk" if pm.get("headTilt") else "",
                    ", badan miring" if pm.get("tilt") else "")
                for pm in pms)
        framing = s.get("framing", "-")
        rows.append("| %s | %d-%d | %.1f-%.1f dtk | %s | %s | %s | %s | %s | %s |" % (
            s["id"], s["a"], s["b"], s["a"] / 30, s["b"] / 30, s["text"],
            "%s (%s)" % (ad["label"], ad["id"]), props, pemeran, framing, s["light"]))
    dipakai = []
    for s in shots:
        if s["adegan"]["id"] not in [d["id"] for d in dipakai]:
            dipakai.append(s["adegan"])
    legenda = "\n".join(
        "- **%s** (`%s`): props %s; fokus %s; framing %s" % (
            d["label"], d["id"], ", ".join(d["props"]) or "-",
            d["fokus"], ", ".join(d["framing"]))
        for d in dipakai)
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

## Adegan yang dipakai (%d tipe)
%s

| Shot | Frame | Waktu | Frasa | Adegan | Props | Tokoh + aksi | Kamera | Cahaya |
|---|---|---|---|---|---|---|---|---|
%s

## Aturan pentas (dari skill — jangan dilanggar)
- Panggung di (0, DECK, -0.5); kamera selatan (z +), melihat utara (z -).
- Frame cuma ~2 m lebar di jarak 5 m — tokoh rapat dalam depth (z -3..+1).
- Rumah/kios/pohon tidak boleh di antara kamera dan panggung.
- Satu adegan berbeda per shot: kamera menyorot titik fokus adegan itu;
  dua shot berurutan tidak boleh memakai framing yang sama.
- Malam hanya di shot terakhir, tidak pernah di tengah cerita siang.
""" % (judul, duration, total, dunia, ", ".join(tokoh), series_lines,
       len(dipakai), legenda, "\n".join(rows))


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
    shots = tetapkan_framing(klasifikasi_adegan(assign_lights(merge_shots(phrases, total))))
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
        json.dump([{"id": s["id"], "a": s["a"], "b": s["b"], "light": s["light"],
                    "scene": s["adegan"]["id"], "framing": s["framing"]} for s in shots], fh, indent=1)
    if series_info:
        with open(os.path.join(a.project, "work", "series.json"), "w", encoding="utf-8") as fh:
            json.dump(series_info, fh, indent=1, ensure_ascii=False)
    print(f"ok: {len(shots)} shot, {total} frame, {duration:.2f} dtk")
    for s in shots:
        print(f"  {s['id']:6s} {s['a']:5d}-{s['b']:5d} {s['light']:6s} {s['adegan']['id']:13s} {s['framing']:7s} {s['text'][:50]}")


if __name__ == "__main__":
    main()
