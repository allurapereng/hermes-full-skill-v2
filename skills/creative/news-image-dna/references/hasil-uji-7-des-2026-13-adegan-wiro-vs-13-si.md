# Hasil uji 7 Des 2026: 13 ADEGAN (Wiro) vs 13 SIMBOL — sinyal arah, bukan skor liga

## Hasil uji 7 Des 2026: 13 ADEGAN (Wiro) vs 13 SIMBOL — sinyal arah, bukan skor liga

Halaman identik kata-per-kata, dua render, satu variabel: 13 adegan Seedream 5.5 (flat editorial vector,
21:9, dipotong ke pita kartu 316×40 px) melawan 13 simbol gambar tangan (perlakuan v5 = 98,2336 % di
news-image-20261128). Angka uji:

| ukuran | hasil |
|---|---|
| uji berpasangan brief juri rumah, urutan dibalik | **7 dari 8 panggilan memilih ADEGAN** |
| zai-org/GLM-5.3-Flash (keluarga juri rumah) | 4/4 memilih adegan, margin 3 dan 2 |
| NVIDIA Nemotron-3.5-Super-VL | 3/4 memilih adegan (1 panggilan bias posisi) |
| biaya byte | adegan 943.782 B vs simbol 669.373 B = **+41 %** |
| gerbang produksi | 23/23 lulus, dua build byte-identik, 13 scene berbeda |

Bacaan: adegan menang pada mata juri **selama byte tidak menjadi tie-break** — kalau skor seri, aturan
memilih file lebih kecil, dan simbol lebih kecil 41 %. Jadi adegan layak dikejar hanya kalau ia memang
menaikkan kelas halaman, bukan sebagai hiasan.

**Yang membuat adegan terbaca di pita 40 px** (bukan foto, bukan ikon):
- prompt: "flat editorial vector illustration, one wide panoramic strip, bold simplified shapes, thick
  clean outlines, limited palette of five flat colours, subject centred on the horizon, nothing important
  near the top or bottom edge, no lettering, no words, no captions, no text";
- adegan ditulis sebagai **aktor + tempat + aksi** ("a pilot's parachute drifting over a narrow strait at
  dawn, an unmanned rescue boat speeding toward the water, two tankers on the horizon"), bukan topik;
- 21:9 dari generator, dipotong tengah 198/672 tinggi (fokus 0,46) supaya horizon tetap di tengah pita;
- tag region·bidang ditaruh di atas **selubung hitam 52 %** setinggi 11 px dengan teks putih 6,4 px —
  tanpa selubung, teks hilang di atas gambar;
- panel lead 250×78 px memakai adegan yang sama dengan potongan berbeda + label tempat putih di selubung.

**Jebakan venue (mahal, 7 Des 2026).** Bounty target ($4, deadline 16:15Z, 808 entri) DIHAPUS pemilik
antara 00:46 dan 02:06 UTC; entri kita yang sudah "checked, passed" ikut lenyap (`no competition`,
`no submission`, halaman `/bounty/<slug>` → 404) sehingga skor dev tidak pernah ada. Pelajaran: kalau
bounty bergantung berita hari itu, kirim versi pertama SEBESAR MUNGKIN CEPAT (2–3 jam berita cukup untuk
37 cerita), jangan tunggu 12 jam berita demi kelengkapan; entri yang sudah diterima bisa hilang bersama
bountynya, dan kuota/kredit tetap terpakai.

**Pipeline yang dipakai (siap diulang untuk hari apa pun):** `panen7.py` (17 feed RSS, hanya item yang
tanggalnya jatuh di hari itu) → `edisi.json` (kata ditulis tangan per cerita) → `edisi2py.py` →
`buat-gambar.py` (13 prompt spesifik, lewati gambar yang sudah ada) → `render7.py` → `gate7.py`
(23 gerbang: PNG utuh CRC+inflate, 1024², ≤1 MiB, 0 string meluber, 13 scene berbeda, 13 pin,
dua build byte-identik) → repo `main.ts` (copy + bukti utuh) → bundle/check/submit.
Berkas kerja: `/root/makefun/b7/`, laporan: `/root/makefun/b7/LAPORAN-7DES.md`.

