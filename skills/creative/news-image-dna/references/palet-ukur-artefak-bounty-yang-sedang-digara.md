# Palet: UKUR artefak bounty yang SEDANG digarap — arahnya bolak-balik

## Palet: UKUR artefak bounty yang SEDANG digarap — arahnya bolak-balik

Palet juara bukan konstanta dan bukan tren satu arah. Satu bounty dimenangkan latar gelap ("The World in One
Day"); bounty berikutnya kembali ke kertas krem — terukur pada puncak news-28: warna dominan #f7f2e4 / #f6f1e5 /
#f8f0dc dengan navy #0c2a46 dan merah #c53417, kecerahan rata-rata ~195. Menyalin palet dari ingatan, atau dari
kesimpulan "generasi ini gelap", berarti menyalin versi yang sudah kalah di bounty itu: Menyalin palet dari ingatan = menyalin versi
yang sudah kalah, dan hasilnya dinilai "kuno".

Ukur dulu, tiga baris Python sebelum memilih warna:
```python
im = Image.open(ref); w, h = im.size                      # kanvas juara bisa 1280 — bounty tetap 1024\nCounter(im.resize((160,160)).getdata()).most_common(8)     # warna dominan\nnp.asarray(im).mean(axis=2).mean(axis=1)                    # profil kecerahan per baris
```
Bila 6 dari 8 warna dominan di bawah ~#202020, halaman itu **gelap** — jangan menambal krem di atasnya.

Palet gelap (terukur dari juara terbaru):
```
latar #0E121D · pita #1B2233 · kartu #151925 · garis #1F2937
teks #F8FAFC · redup #94A3B8 · sky #38BDF8 (garis data) · hijau #16A34A (status/naik) · merah #EF4444 · amber #D97706
```

Palet terang (juara generasi sebelumnya) — pakai hanya bila artefak terbaru memang terang:
```
kertas #f4efe6 · tinta #1a1714 · merah koran #a3231d
hijau #1f6b3a → CONFIRMED · kuning #8a5a06 → OFFICIALS · biru #1d4e7a → REPORTED
abu   #6b6459 → FORECAST + teks sekunder
```

Pemakaian:
- tag status: latar tint 12%, teks warna penuh, garis tepi 1 px — empat tag harus beda **warna**, bukan hanya kata;
- angka DAY IN NUMBERS: satu warna (biru baja) supaya angka menonjol dari teks, dan hanya di situ biru dipakai untuk angka;
- hero: satu bidang hangat penuh 8% opasitas di belakang judul — bukan gradasi, bukan bayangan berwarna;
- kartu kecil: satu warna aksen = warna tag-nya (garis atas 3 px), ikon tetap tinta;
- peta: laut tint biru 8%, daratan tint abu 14%, pin merah bernomor putih.

Dilarang: gradasi, neon, bayangan berwarna, lebih dari enam warna inti, atau warna berbeda untuk dua elemen sejenis.
Alasan yang bisa diperiksa: halaman bermutu datar membuat mata tidak punya jalur baca (tag → angka → hero);
halaman warna-warni menghapus hierarki yang sama.

