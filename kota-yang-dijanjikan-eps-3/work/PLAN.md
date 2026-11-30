# PLAN — Kota yang Dijanjikan Eps 3 — Harga di Pasar

- Durasi: 58.36 dtk, 1751 frame (30 fps). Dunia: **kota**. Tokoh: **pedagang, mayor, pakRT, satpam, guru**.

- Series: **Kota yang Dijanjikan**, Episode **3** — Harga sembako naik terus, solusi dari atas: belanja secukupnya.
- Akhir episode: **CLIFFHANGER (kaget + tegang, sambung ke episode berikut)**. Teaser episode berikut: "Besok, ada pengumuman: pasar akan dipindah... ke tempat yang lebih jauh."
- Tokoh & dunia DIKUNCI dari bible series — jangan ganti di episode ini.
- Dibuat otomatis oleh `tools/generate_story.py` dari `work/phrases.json`
  (timing.py v2 Bahasa Indonesia). Kalau ada shot yang terasa salah,
  ubah di sini dulu, lalu sesuaikan `web/story.js` + `audio.py`.

| Shot | Frame | Waktu | Frasa | Cahaya | Kamera |
|---|---|---|---|---|---|
| hook | 0-30 | 0.0-1.0 dtk | Pagi di pasar, | day | A (close-up -> wide) |
| s2 | 38-203 | 1.3-6.8 dtk | papan harga berubah lebih cepat dari cuaca. Cabai naik, bawang naik, telur ikut naik. | day | B (wide -> dorong masuk) |
| s3 | 218-268 | 7.3-8.9 dtk | Yang tidak naik cuma gaji. | day | C (dua tokoh, geser) |
| s4 | 283-335 | 9.4-11.2 dtk | Ibu pasar menawar setengah jam, | day | A (close-up -> wide) |
| s5 | 345-396 | 11.5-13.2 dtk | pedagang mengalah setengah untung , | day | B (wide -> dorong masuk) |
| s6 | 409-450 | 13.6-15.0 dtk | sisanya tinggal senyum. | day | C (dua tokoh, geser) |
| s7 | 462-532 | 15.4-17.7 dtk | Katanya, harga naik karena cuaca. | day | A (close-up -> wide) |
| s8 | 549-605 | 18.3-20.2 dtk | Katanya, karena BBM. | day | B (wide -> dorong masuk) |
| s9 | 618-739 | 20.6-24.6 dtk | Katanya, karena... ya pokoknya naik. Guru lewat, | day | C (dua tokoh, geser) |
| s10 | 749-824 | 25.0-27.5 dtk | menghitung uang belanja, lalu menghitung lagi. | day | A (close-up -> wide) |
| s11 | 839-909 | 28.0-30.3 dtk | Katanya, gaji guru naik tahun depan. | golden | B (wide -> dorong masuk) |
| s12 | 922-974 | 30.7-32.5 dtk | Tahun depannya tahun depan lagi. | golden | C (dua tokoh, geser) |
| s13 | 988-1100 | 32.9-36.7 dtk | Pak RT mencatat harga di buku kecilnya. Bukunya sudah penuh. | golden | A (close-up -> wide) |
| s14 | 1110-1189 | 37.0-39.6 dtk | Harganya belum turun. Wali kota datang, | golden | B (wide -> dorong masuk) |
| s15 | 1196-1313 | 39.9-43.8 dtk | bilang belanja secukupnya saja. Kalau mahal, tanam sendiri di pot. | golden | C (dua tokoh, geser) |
| s16 | 1326-1374 | 44.2-45.8 dtk | Ibu pasar menanam cabai di pot, | night | A (close-up -> wide) |
| s17 | 1385-1427 | 46.2-47.6 dtk | potnya dicolong tetangga. | night | B (wide -> dorong masuk) |
| s18 | 1437-1521 | 47.9-50.7 dtk | Pedagang menempel pengumuman: harga boleh naik, | night | C (dua tokoh, geser) |
| s19 | 1533-1684 | 51.1-56.1 dtk | tapi senyum tetap gratis. Besok, ada pengumuman: pasar akan dipindah... | night | A (close-up -> wide) |
| akhir | 1699-1744 | 56.6-58.1 dtk | ke tempat yang lebih jauh. | night | B (wide -> dorong masuk) |

## Aturan pentas (dari skill — jangan dilanggar)
- Panggung di (0, DECK, -0.5); kamera selatan (z +), melihat utara (z -).
- Frame cuma ~2 m lebar di jarak 5 m — tokoh rapat dalam depth (z -3..+1).
- Rumah/kios/pohon tidak boleh di antara kamera dan panggung.
