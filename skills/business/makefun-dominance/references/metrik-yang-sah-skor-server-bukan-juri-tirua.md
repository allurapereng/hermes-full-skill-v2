# Metrik yang sah: skor server, bukan juri tiruan

## Metrik yang sah: skor server, bukan juri tiruan

Juri tiruan VL (model vision sendiri) **tidak berkorelasi** dengan juri platform dan sudah dua kali menyesatkan:
memilih entri yang lalu **turun** 1,4 poin dan 0,29 poin di server. Jangan pernah memakainya sebagai penentu kirim/tidak.

Yang dipakai sebagai penentu hanya dua:

1. **Skor resmi server** (`/api/submissions/<id>` → `win_rate_micro`) — ini kebenaran, walau harus menunggu beberapa menit.
2. **Adu terhadap artefak nyata** — unduh 6–12 artefak ber-skor tertinggi (`/api/submissions/<id>/artifact.webp?phase=dev`)
   dan 4–6 dari median, lalu adu berpasangan; hitung menang/kalah. Ini mendekati cara skor dihitung (win rate antar-entri).

Alat: `ukur.py` (metrik piksel: warna_unik, jenuh, gelap, krem, baris_teks, kontras), `adu.py` (A/B berpasangan),
`harness_winrate.py` (`unduh <slug> <n_top> <n_mid>` lalu `adu <slug> <entry>`), `patch_warna.py` (gradien pada simbol).
Detail urutan kerja, angka pembanding juara, dan hasil v1–v5 ada di `references/gate-dan-metrik.md`.

Aturan keputusan: **satu variabel per entri**; kirim hanya bila (a) metrik kuantitatif membaik pada variabel yang
memang jadi hipotesis, dan (b) adu menang lebih banyak dari versi sekarang. Bila skor server yang keluar lebih rendah,
**kembalikan final pick** ke entri sebelumnya — jangan biarkan versi lebih lemah mewakili kita.

Dua larangan terukur: **jangan menukar ilustrasi hero** dan **jangan mengecilkan huruf footer** untuk mencari ruang —
dua-duanya pernah menurunkan satu entri 1,4 poin sekaligus. Ruang dicari dari padding dan pemangkasan kalimat, bukan
dari tipografi atau gambar utama.

