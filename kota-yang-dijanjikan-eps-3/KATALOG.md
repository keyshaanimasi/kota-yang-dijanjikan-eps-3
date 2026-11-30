# Katalog Indonesia — cartoon kit v2

Semua di sini sudah dites render di proyek demo `demo-kota/` (5 stills,
`demo-kota/stills/sheet_demo.jpg`, 30 Nov 2026). Cara pakai: proyek baru
dibuat dengan `bash tools/setup.sh <proyek>` — folder `presets/` otomatis
ikut tersalin ke `web/presets/`.

## 10 karakter baru (di `engine/roman.js`, OUTFITS)

Semua pakai field yang sudah terbukti di `romanFront` — tidak ada kode
gambar baru, jadi karakter lama tidak bisa rusak. Warna kulit bervariasi
(terang, sawo matang, gelap) seperti warga Indonesia.

| Nama | Ciri visual | Cocok untuk |
|---|---|---|
| `pedagang` | Topi oranye, celemek krem, kulit sawo matang | Penjual di pasar/kios |
| `ibuPasar` | Dress merah muda, rambut hitam, badan gemuk (`stout`) | Ibu-ibu pembeli / warga |
| `guru` | Baju biru tua, rambut hitam | Guru, pegawai, orang tua murid |
| `anakSekolah` | Baju putih, topi merah | Anak sekolah — **pakai `{ s: 0.75 }` di story.js** supaya badannya sekecil anak (seperti `child` di shot heavy Kota) |
| `kakek` | Jenggot + alis putih, rambut putih | Kakek, orang tua bijak |
| `nenek` | Dress ungu, rambut putih, badan gemuk | Nenek |
| `satpam` | Seragam biru gelap, topi, kumis | Satpam, penjaga |
| `pakRT` | Peci hitam, kumis, baju coklat batik | Pak RT, kepala dusun, tetua |
| `penyanyi` | Dress pink, rambut hitam | Penyanyi, penari, tokoh perempuan |
| `petani` | Topi kuning jerami, celemek, kulit gelap | Petani, pekerja kebun/sawah |

Yang sudah ada dari sebelumnya (tetap bisa dipakai): `mayor` (wali kota),
`child` (anak kecil, pakai `{ s: 0.75 }`), `civA/B/C`, `workA/B`,
`legion`, `old`, `toga`.

Ekspresi yang bisa dipakai (di `story.js`, field `expr`): `neutral`,
`stern`, `grin`, `laugh`, `whistle`, `nervous`, `shock`, `relief`,
`relief_open`, `dazed`, `pained`, `smile`, `smile_closed`, `lick`,
plus `sing` (mata senang + mulut tertawa — untuk bernyanyi),
`snore`, `stubborn`, `squint`.

## 4 dunia siap pakai (di `presets/dunia-indonesia.js`)

Dipakai di `main.js` proyek baru:

```js
import * as ID from './presets/dunia-indonesia.js';
const kota = ID.bangunKota({ THREE, add, tbox, box, M, P, world, DECK, rx, toon });
const clouds = ID.bangunLangit({ THREE, P, scene, T });
// di worldState(S, f): kota.update(S, f);
```

| Fungsi | Isi | `S` untuk `update(S, f)` |
|---|---|---|
| `bangunKota(ctx)` | Alun-alun batu, 8 rumah di tepi, 4 pintu yang bisa membuka, 2 kios, meja wali kota + surat larangan (utuh/robek), sumur, 6 lampion malam, pohon, bukit + gunung | `doors` 0..1, `night` bool, `sign` 0..1, `tear` 0..1 |
| `bangunPasar(ctx)` | 4 kios warna-warni, peti dagangan, papan larangan, pohon | — (kain kios bergoyang sendiri) |
| `bangunSekolah(ctx)` | Gedung panjang + 4 jendela, tiang bendera merah-putih, pagar, lapangan | `upacara` 0..1 (bendera naik) |
| `bangunDesa(ctx)` | Rumah jarang, 6 petak sawah, sumur, pohon rindang | — |

Props satuan (bisa dipakai di dunia mana pun): `rumah()`, `pohon()`,
`pohonRindang()`, `kiosPasar(ctx, x, z, warnaKain)`,
`mejaWaliKota(ctx, x, z)`, `papanLarangan(ctx, x, z, rotY)`,
`lampion(ctx, x, z)`, `sumur(ctx, x, z)`, `latarJauh(ctx)`,
`bangunLangit(ctx)` (awan — wajib, karena `renderFrame` memakainya).

## 2 tekstur baru (di `engine/paint.js`, material `M.batik` / `M.anyaman` di main.js)

- `batik(seed)` — kain indigo dengan garis parang diagonal emas + titik.
  Dipakai: `M.batik` (mis. kain kios, baju, taplak).
- `anyaman(seed)` — anyaman bambu coklat (bilah mendatar/tegak berselang).
  Dipakai: `M.anyaman` (mis. dinding, tikar, keranjang).

## Aturan panggung 9:16 (jangan dilanggar)

- Panggung di sekitar `(0, DECK, -0.5)`. Kamera di selatan (z +), melihat ke utara (z -).
- Frame cuma ~2 m lebar di jarak 5 m — karakter dipentaskan rapat dalam depth (z -3..+1).
- Rumah, kios, pohon TIDAK BOLEH di antara kamera dan panggung.
- Karakter yang berjalan jangan dibiarkan keluar frame (perangkap yang
  ketahuan di demo: nenek sempat terpotong setengah di tepi kanan frame
  620 — diperbaiki dengan menahan jalurnya dekat kelompok kios).

## Bukti tes (30 Nov 2026)

- Demo `demo-kota/`: dunia Kota dibangun SATU PANGGILAN `bangunKota`,
  22 penukaran outfit di story.js. Render 5 stills (12-16 dtk/frame di VM):
  f70 penyanyi bernyanyi, f500 kakek + petani + pakRT berjalan,
  f620 pedagang + ibuPasar + nenek di kios, f950 guru + penyanyi +
  anakSekolah malam hari, f1120 kerumunan tengah malam.
- Dua bug ketahuan dari tes dan sudah diperbaiki: (1) `clouds is not
  defined` — awan tidak ikut saat dunia dipindah ke preset, sekarang
  ada `bangunLangit()`; (2) nenek terpotong di tepi frame — jalur
  jalannya dipersempit.
