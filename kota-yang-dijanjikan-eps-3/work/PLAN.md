# PLAN — Kota yang Dijanjikan Eps 3 — Harga di Pasar

- Durasi: 58.36 dtk, 1751 frame (30 fps). Dunia: **kota**. Tokoh: **pedagang, mayor, pakRT, satpam, guru**.

- Series: **Kota yang Dijanjikan**, Episode **3** — Harga sembako naik terus, solusi dari atas: belanja secukupnya.
- Akhir episode: **CLIFFHANGER (kaget + tegang, sambung ke episode berikut)**. Teaser episode berikut: "Besok, ada pengumuman: pasar akan dipindah... ke tempat yang lebih jauh."
- Tokoh & dunia DIKUNCI dari bible series — jangan ganti di episode ini.
- Dibuat otomatis oleh `tools/generate_story.py` dari `work/phrases.json`
  (timing.py v2 Bahasa Indonesia). Kalau ada shot yang terasa salah,
  ubah di sini dulu, lalu sesuaikan `web/story.js` + `audio.py`.

## Adegan yang dipakai (14 tipe)
- **Pagi di pasar** (`pasar_pagi`): props kiosDekat; fokus [-0.5, 1.3, -0.8]; framing lebar, jauh
- **Papan harga naik** (`papan_harga`): props papanHarga; fokus [-0.7, 1.4, -1.0]; framing tengah, lebar, jauh
- **Gaji tidak naik** (`gaji`): props dompet; fokus [-0.5, 1.2, 0.5]; framing dekat, tengah, lebar
- **Ibu pasar menawar** (`tawar`): props kiosDekat; fokus [-0.3, 1.3, -0.6]; framing lebar, jauh
- **Senyum** (`senyum`): props -; fokus [-0.3, 1.4, 0.0]; framing dekat, tengah, lebar
- **Alasan harga naik** (`alasan`): props papanHarga; fokus [-0.7, 1.4, -1.0]; framing tengah, lebar, jauh
- **Guru lewat** (`lewat`): props -; fokus [-0.7, 1.3, 0]; framing lebar, jauh, tengah
- **Guru menghitung uang** (`hitung_uang`): props uang; fokus [-0.5, 1.3, 0.5]; framing dekat, tengah, lebar
- **Janji naik tahun depan** (`janji`): props -; fokus [0.2, 1.3, -0.2]; framing lebar, jauh
- **Pak RT mencatat di buku** (`buku`): props buku; fokus [-0.5, 1.25, 0.4]; framing dekat, tengah, lebar
- **Wali kota datang / bicara** (`walikota`): props -; fokus [0.3, 1.3, -0.2]; framing lebar, jauh
- **Menanam cabai di pot** (`pot`): props potCabai; fokus [0.2, 0.55, 0.7]; framing tengah, dekat, lebar
- **Pot cabai dicuri** (`pot_hilang`): props potKosong; fokus [0.2, 0.55, 0.7]; framing dekat, tengah, lebar
- **Pengumuman ditempel** (`pengumuman`): props papanPengumuman; fokus [0.9, 1.35, -0.9]; framing tengah, dekat, lebar

| Shot | Frame | Waktu | Frasa | Adegan | Props | Tokoh + aksi | Kamera | Cahaya |
|---|---|---|---|---|---|---|---|---|
| hook | 0-37 | 0.0-1.2 dtk | Pagi di pasar, | Pagi di pasar (pasar_pagi) | kiosDekat | pedagang: smile (hang/wave); ibuPasar: neutral (hang/hang) | lebar | day |
| s2 | 38-217 | 1.3-7.2 dtk | papan harga berubah lebih cepat dari cuaca. Cabai naik, bawang naik, telur ikut naik. | Papan harga naik (papan_harga) | papanHarga | pedagang: neutral (hang/point); ibuPasar: shock (hang/hang) | jauh | day |
| s3 | 218-282 | 7.3-9.4 dtk | Yang tidak naik cuma gaji. | Gaji tidak naik (gaji) | dompet | guru: pained (hip/hip, kepala menunduk); pedagang: nervous (hang/hang) | lebar | day |
| s4 | 283-344 | 9.4-11.5 dtk | Ibu pasar menawar setengah jam, | Ibu pasar menawar (tawar) | kiosDekat | ibuPasar: stern (hang/point); pedagang: nervous (belly/hang) | jauh | day |
| s5 | 345-408 | 11.5-13.6 dtk | pedagang mengalah setengah untung , | Ibu pasar menawar (tawar) | kiosDekat | ibuPasar: smile (hang/hang); pedagang: relief (hang/hang) | lebar | day |
| s6 | 409-461 | 13.6-15.4 dtk | sisanya tinggal senyum. | Senyum (senyum) | - | pedagang: smile (up/up); ibuPasar: smile (hang/wave) | dekat | day |
| s7 | 462-548 | 15.4-18.3 dtk | Katanya, harga naik karena cuaca. | Alasan harga naik (alasan) | papanHarga | pedagang: nervous (hang/point); ibuPasar: nervous (hang/hang) | tengah | day |
| s8 | 549-617 | 18.3-20.6 dtk | Katanya, karena BBM. | Alasan harga naik (alasan) | papanHarga | pedagang: nervous (hang/point); ibuPasar: nervous (hang/hang) | lebar | day |
| s9 | 618-748 | 20.6-24.9 dtk | Katanya, karena... ya pokoknya naik. Guru lewat, | Guru lewat (lewat) | - | guru: neutral (hang/hang); pedagang: neutral (hang/hang) | tengah | day |
| s10 | 749-838 | 25.0-27.9 dtk | menghitung uang belanja, lalu menghitung lagi. | Guru menghitung uang (hitung_uang) | uang | guru: nervous (cross/cross, kepala menunduk); ibuPasar: neutral (hang/hang) | dekat | day |
| s11 | 839-921 | 28.0-30.7 dtk | Katanya, gaji guru naik tahun depan. | Janji naik tahun depan (janji) | - | mayor: grin (hang/up); guru: nervous (hang/hang) | lebar | day |
| s12 | 922-987 | 30.7-32.9 dtk | Tahun depannya tahun depan lagi. | Janji naik tahun depan (janji) | - | mayor: grin (hang/up); guru: nervous (hang/hang) | jauh | day |
| s13 | 988-1109 | 32.9-37.0 dtk | Pak RT mencatat harga di buku kecilnya. Bukunya sudah penuh. | Pak RT mencatat di buku (buku) | buku | pakRT: neutral (cross/cross, kepala menunduk); guru: neutral (hang/hang) | dekat | golden |
| s14 | 1110-1195 | 37.0-39.8 dtk | Harganya belum turun. Wali kota datang, | Wali kota datang / bicara (walikota) | - | mayor: stern (hang/up); guru: nervous (hang/hang); pedagang: neutral (hang/hang) | jauh | golden |
| s15 | 1196-1325 | 39.9-44.2 dtk | bilang belanja secukupnya saja. Kalau mahal, tanam sendiri di pot. | Wali kota datang / bicara (walikota) | - | mayor: stern (hang/up); guru: nervous (hang/hang); pedagang: neutral (hang/hang) | lebar | golden |
| s16 | 1326-1384 | 44.2-46.1 dtk | Ibu pasar menanam cabai di pot, | Menanam cabai di pot (pot) | potCabai | ibuPasar: neutral (hang/hang, kepala menunduk, badan miring); pedagang: smile (hang/hang) | tengah | golden |
| s17 | 1385-1436 | 46.2-47.9 dtk | potnya dicolong tetangga. | Pot cabai dicuri (pot_hilang) | potKosong | ibuPasar: shock (cheek/hang, kepala menunduk, badan miring); pedagang: nervous (hang/hang) | lebar | golden |
| s18 | 1437-1532 | 47.9-51.1 dtk | Pedagang menempel pengumuman: harga boleh naik, | Pengumuman ditempel (pengumuman) | papanPengumuman | pedagang: neutral (hang/up); satpam: neutral (hang/hang) | tengah | golden |
| s19 | 1533-1698 | 51.1-56.6 dtk | tapi senyum tetap gratis. Besok, ada pengumuman: pasar akan dipindah... | Pengumuman ditempel (pengumuman) | papanPengumuman | pedagang: neutral (hang/up); satpam: neutral (hang/hang) | dekat | golden |
| akhir | 1699-1750 | 56.6-58.3 dtk | ke tempat yang lebih jauh. | Pengumuman ditempel (pengumuman) | papanPengumuman | pedagang: shock (cheek/hang); satpam: nervous (hang/hang) | lebar | night |

## Aturan pentas (dari skill — jangan dilanggar)
- Panggung di (0, DECK, -0.5); kamera selatan (z +), melihat utara (z -).
- Frame cuma ~2 m lebar di jarak 5 m — tokoh rapat dalam depth (z -3..+1).
- Rumah/kios/pohon tidak boleh di antara kamera dan panggung.
- Satu adegan berbeda per shot: kamera menyorot titik fokus adegan itu;
  dua shot berurutan tidak boleh memakai framing yang sama.
- Malam hanya di shot terakhir, tidak pernah di tengah cerita siang.
