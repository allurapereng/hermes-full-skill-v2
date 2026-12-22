---
name: visual-byte-craft
description: 'Use when tuning screenshots or JPEG for AI judges.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

# VISUAL BYTE CRAFT — tajam maksimal per byte

Untuk karya yang dinilai **gambar + teks sumber** oleh model (make.fun dan sejenisnya):
yang menentukan skor adalah keterbacaan teks terkecil di layar pertama, bukan ukuran berkas.
Ukuran hanya tie-break.

## When to Use

- Menyiapkan/menyesuaikan screenshot untuk juri AI.
- Saat dossier mendekati batas (make.fun: 1,5 MiB) atau saat ingin menang tie-break ukuran.
- Saat ragu antara "perkecil byte" vs "perbesar teks".

- Bukan untuk: memilih arah desain atau membuat ilustrasi dari nol (pakai `hermes-artifex`/`image-edit-arsenal`); bukan untuk mengecilkan berkas tanpa memeriksa keterbacaan; bukan untuk mengedit konten halaman web (pakai skill web terkait).

## Aturan yang sudah terbukti (diukur)

1. **Supersampling 2× lalu downscale** — render `device_scale_factor=2`, tangkap pada viewport CSS
   1200, lalu perkecil ke sisi panjang ≤1440. Hasil terukur di token-radar: dossier **1.067.675 → 1.059.647 B**
   sementara teks efektif naik (12 px CSS → ~14,4 px pada gambar akhir). Lebih tajam **dan** lebih kecil.
2. **Batas keras harus dihormati dulu**: tiap gambar ≤512 KiB, sisi panjang ≤1440, sisi pendek ≥800,
   jumlah 3–4; dossier ≤1,5 MiB dan harus byte-for-byte hasil `buildDossier`.
3. **Band byte per gambar**: 230–260 KB memberi q 52–76 pada 1440 px — masih tajam untuk teks 12–14 px.
   Di bawah ~200 KB, teks 12 px mulai kabur; itu kerugian skor, bukan kemenangan tie-break.
4. **Jangan menukar keterbacaan dengan bytes.** Bukti lapangan: entri dengan dossier 578 KB kalah skor
   (964.424) dari yang 780 KB (966.767). Byte kecil bukan pengganti isi.
5. **Teks terkecil adalah titik terlemah.** Sebelum menambah baris data, perbesar caption/label satu langkah.
6. **Ukur, jangan kira**: bandingkan dua versi dengan (a) ukuran byte, (b) dimensi, (c) kepadatan tepi
   (`hermes-artifex/scripts/analisis_karya.py`) — tetapi ingat metrik tepi **tidak** sebanding antar resolusi;
   yang sebanding adalah ukuran teks efektif (px CSS × skala akhir).
7. **Verifikasi pada ukuran penilai, bukan ukuran berkas.** Kalau juri melihat gambar pada ~300 px (kelas berita
   harian) atau layar pertama (dashboard), turunkan dulu ke ukuran itu lalu nilai di sana: elipsis, teks kabur,
   dan ikon yang jadi bintik hanya muncul di ukuran tampil. Menilai pada 100% selalu terlihat bagus.
8. **Hitung warna inti, bukan semua hex.** Warna yang dipakai sekali (border/shadow turunan) bukan palet.
   Ukur warna yang muncul ≥2×; gate yang menghitung semua hex akan menyalahkan desain yang justru disiplin.
   Untuk validasi serius: kontras teks ≥2.5:1 antar pasangan dan buta warna ΔE≥40 (validator palet OKLCH).
9. **Panel rapat menolak band byte.** Panel detail (banyak teks kecil) bisa tertahan di atas band walau kualitas
   sudah diturunkan jauh. Perluas daftar kualitas sampai bawah (mis. 88…36) sebelum menyimpulkan "tidak muat".
   Byte di dalam band tidak membuktikan teks tajam, dan q rendah bisa tetap terbaca penuh — tetapi jangan
   jadikan bacaan vision satu-satunya hakim (lihat aturan 12).
10. **Viewport render harus sama dengan perencana bingkai.** Mengubah lebar viewport (mis. 1200) sementara
    perencana menghitung bingkai untuk 1440 membuat bingkai "DRIFTED" dan baris terpotong di tepi. Pertahankan
    viewport yang direncanakan, dan perlakukan "ends on the row boundary" sebagai syarat lulus, bukan catatan.

11. **Fungsi pengecil harus dipanggil di dalam alur render.** Menyisipkan `fit_long_side(...)` di level modul
    (di luar `main()`) tidak pernah dieksekusi: gambar tetap pada ukuran capture dan gate melaporkan
    "OUT OF LIMITS" padahal fungsinya "sudah ditambahkan". Sisipkan setelah capture terakhir dan sebelum
    verifikasi batas, lalu pastikan log `fit …` benar-benar tercetak di keluaran render.

12. **Bacaan vision pertama bukan bukti untuk teks/angka.** Pada gambar padat teks, model penglihatan dapat
    mengarang isi: jumlah cerita yang salah, region yang tidak pernah digambar, bahkan ilustrasi (kapal perang,
    grafik) yang tidak ada di berkas. Gejalanya khas — ia menceritakan elemen yang tidak ada. Protokol verifikasi:
    (a) **generator mencetak fakta deterministik** (jumlah kartu, hitungan per region, ukuran teks minimum, persen
    piksel warna datar) dan itulah ground truth; (b) crop bagian yang dipertanyakan (masthead, strip angka) lalu
    perbesar 2× dan minta model **mengutip apa adanya**; (c) cocokkan kutipan dengan log generator dan data masukan.
    Vision dipakai untuk penilaian kasar (terbaca/tidak, hierarki, kontras) — bukan untuk angka, jumlah, atau
    klaim faktual. Tanpa log generator, audit visual tidak punya pembanding dan temuan "salah angka" tidak bisa
    dibedakan dari halusinasi. Halusinasi tidak hanya terjadi pada gambar 300 px: pada resolusi penuh model bisa
    menceritakan ilustrasi, nama tempat, atau caption yang tidak pernah digambar. Aturan praktis: **setiap kalimat
    vision yang tidak bisa dilacak ke log generator atau data masukan diperlakukan sebagai tidak ada** — jangan
    mengubah karya karena satu kalimat seperti itu.

## Resep praktis (render → ukur → putuskan)

```
1. render dsf=2 pada viewport yang direncanakan perencana bingkai (jangan diubah sendiri)
2. downscale ke sisi panjang 1440 (LANCZOS)
3. cari kualitas JPEG sampai byte di band 230-260 KB; perluas daftar q ke bawah untuk panel rapat
4. cek gate: seluruh gambar sah, di band, dan bingkai berakhir di batas baris
5. bandingkan ukuran teks efektif dengan versi sebelumnya; hanya terima jika naik
6. vision: minta penilaian "terbaca penuh / sebagian / tidak" pada cover DAN panel detail
7. untuk tiap angka/klaim di gambar: cocokkan dengan log generator + crop zoom, bukan dengan bacaan vision pertama
```

## Referensi global

Mesin `riset_dunia.py` (PM2 `riset-dunia`) menyerap feed desain/data-viz/tipografi/kompresi/penilaian-AI
dan menulis aturan eksekusi ke `references/referensi-global.md`. Baca berkas itu sebelum mengubah gaya.

## Ketajaman & 16-bit (skill `high-fidelity-rendering`)

- Angka terukur: unsharp luma r=0,8 amt=1,0 → acutance +36% (PSNR 33,7 dB); amt=1,6 → +54% (30,5 dB).
- **Supersampling 4× pada gambar final hanya +3,4%** — SS dipakai saat RENDER (dpr 2), bukan sesudah.
- Ukur dengan **acutance**, jangan varians Laplacian (noise JPEG menaikkan angka itu → kesimpulan terbalik).
- 16-bit hanya untuk master/arsip; **dilarang** pada bounty yang menetapkan bit depth 8.

## Jebakan

- Jangan menilai hasil pada 100%; turunkan dulu ke ukuran tampil juri (~300 px atau layar pertama) karena elipsis/teks kabur hanya muncul di sana.
- Gate palet yang menghitung semua hex salah; hitung warna yang muncul ≥2×, lalu cek kontras ≥2.5:1 dan ΔE buta warna ≥40.
- `fit_long_side` di level modul tidak dieksekusi; sisipkan di dalam alur render dan pastikan log `fit …` tercetak.
- Bacaan vision pertama bukan ground truth untuk angka/klaim; cocokkan dengan log generator dan crop zoom.
- q terlalu rendah (<~50 pada panel rapat) menghabisi teks 12 px; perluas daftar q, jangan paksa di bawah band.
- Supersampling 4× sesudah render hanya +3,4%; lakukan dpr 2 saat render, bukan di akhir.
- 16-bit hanya untuk master; bounty dengan ketentuan 8-bit menolaknya.

## Sumber

- https://pillow.readthedocs.io/en/stable/handbook/image-file-formats.html
- https://pillow.readthedocs.io/en/stable/reference/Image.html
- https://en.wikipedia.org/wiki/Supersampling

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
