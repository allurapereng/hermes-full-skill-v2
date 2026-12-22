---
name: news-image-dna
description: 'Use when building a make.fun news-image entry.'
vendor: impor
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [makefun, news-image, banner, ilustrasi, komposisi, png]
triggers:
  - "bikin atau perbaiki entri bounty news-image make.fun (PNG 1024x1024)"
  - "menilai apakah satu iterasi kartu berita layak dibakar atau sudah plafon"
  - "mengatur jumlah kartu, briefs, peta, dan ilustrasi agar tetap terbaca"
  - "mengecek deadline bounty news harian sebelum mulai merender"
metadata:
  hermes:
    category: creative
---

> Gambar/ilustrasi: semua pembuatan dan edit gambar lewat skill `wiro-seedream` (`python3 /root/.hermes/skills/creative/wiro-seedream/scripts/wiro_image.py gen|edit`).

# DNA JUARA news-image (dibedah dari artefak 98,74% & 98,65%)

## When to Use

- Membangun atau memperbaiki entri bounty **news-image** make.fun (PNG 1024×1024, ≤1 MiB).
- Memilih struktur blok, ukuran kartu, jumlah cerita/briefs, palet, ilustrasi, peta.
- Memutuskan apakah satu iterasi layak dibakar atau plafon susunan sudah tercapai.

Sumber: `karya-juara/news27-top10/01-mang-98.74.webp`, `03-renggo-98.65.webp`, `05-gua-98.65.webp`,
`news-image-20261126` juara 98,88%. Semua 1024×1024.

- Bukan untuk: poster/thumbnail bergaya bebas (`hermes-artifex`), ilustrasi editorial non-bounty (`editorial-illustration`), atau entri jenis lain di make.fun (`makefun-site-dna`, `makefun-game-dna`).

## Alur kerja

1. **Baca deadline dulu**: `GET /api/competitions/<slug>` → `status`, `deadline`, `submissionCount`. Sisa waktu < 60–90 menit = jangan mulai.
2. **Kunci struktur dari juara**: 13 kartu (1–13) + 38 briefs (14–38) dua kolom + 6 angka kanan atas + peta berpin + ticker 5 timestamp.
3. **Tetapkan anggaran ruang**: kartu harus ≥235×250 px; kurangi foto (maks 4) dan perbesar grafik/ikon bila ingin banyak kartu.
4. **Panen berita**: 3 berita utama untuk ringkasan atas, sisanya masuk brief satu baris; tiap item wajib punya sumber.
5. **Buat ilustrasi**: minimum 4, flat geometris (bukan ikon garis, bukan kartun), lewat `wiro-seedream`; ukur dan potong di luar kotak teks.
6. **Render satu halaman** 1024×1024, periksa keterbacaan pada skala penuh dan skala 50%.
7. **Gate sebelum submit**: cek ukuran/format PNG, jumlah kartu, tidak ada teks terpotong, lalu bandingkan skor dengan bounty yang sama (bukan antar-bounty).
8. **Catat hasil** ke `references/skor-per-versi.md` bila skor baru masuk.

## Struktur juara (hitungan, bukan kesan)

```
13 kartu besar bernomor 1–13   (tiap kartu: ILUSTRASI GRAFIS + tag status + headline + ringkasan 1–2 kalimat + sumber)
38 briefs bernomor 14–38       (dua kolom, satu baris masing-masing)
6 angka di kolom "THE DAY IN NUMBERS" kanan atas  (800,000 · 2 · 7,000 · €45bn · 300+ · $18bn)
peta dunia dengan pin 1–38     (nomor pin = nomor kartu/brief)
ticker 5 timestamp di bawah header ("THE DAY IN 1ST")
label status: REPORTED (kuning) / ONGOING (merah) / CONFIRMED / CLAIMED
tanggal sebagai elemen terbesar di header
```

**Hierarki mata:** tanggal → ringkasan utama (3 berita besar) → angka kanan atas → kartu visual →
briefs dua kolom → peta.

## Kenapa juara bisa banyak kartu tanpa menyusut

Kartu juara memakai **ilustrasi grafis kecil**, bukan foto. Foto memaksa kotak besar; grafik vektor
bisa mengisi 1/3 kartu. Itu sebabnya v20 kita (38 cerita + sidebar kolom + foto) jatuh ke 95,23:
fotonya menuntut ruang, kartu menyusut ke 185 px, dan seluruh halaman kehilangan keterbacaan.

Aturan turunan: **kalau ingin 13 kartu, kurangi foto (maks 4), perbesar grafik/ikon** — jangan
menambah kartu sambil mempertahankan 9 foto. Sudah dibuktikan dua kali: v20 (9 foto, kartu 185 px) = 96,72,
dan v25 (13 kartu + 9 foto → 4 kartu dipendekkan 100 px) = **97,47**, lebih rendah dari v23 yang hanya 8 kartu.
Jumlah kartu BUKAN tujuan; kartu yang tetap ≥235×250 px itulah tujuannya.

## Riwayat skor kita vs bentuk (bukti)

Tabel lengkap v16→v11 news-28 + bentuk juara 98,74/99,07 ada di `references/skor-per-versi.md`. Ringkasnya: satu-satunya
perubahan yang pernah NAIK adalah struktur (angka ke atas + why per kartu + peta bersebelahan wire = 98,23); semua
perubahan lain (breadth, ukuran angka, kartu gelap, ilustrasi lebih besar, teks lebih tajam) TURUN 0,05–0,63.

## Kalibrasi kolam: skor yang sama, peringkat yang jauh berbeda

Sebelum menyimpulkan "karyanya kurang", bandingkan skor dengan **ukuran kolam**: 97,96 dari kolam 8.239
menempati peringkat ~536–620 (top 6,5%), sedangkan 97,60 dari kolam 29.821 hanya ~10.600–11.100 (top 36%).
Jadi: (a) dua entri di bounty berbeda tidak bisa dibandingkan mentah; (b) perbaikan harus dinilai dari
**selisih skor di bounty yang sama**; (c) entri terbaik per bounty dicatat lengkap dengan kolamnya.

## Gerbang waktu: baca deadline SEBELUM mulai membangun

Bounty news harian tutup 00:00Z hari berikutnya, dan permintaan bisa datang beberapa menit sebelum tutup. Mulai
selalu dengan `GET /api/competitions/<slug>` → `status`, `deadline`, `submissionCount`. Bila sisa waktu lebih
kecil dari waktu bangun (panen + render + gate + bundle + submit ≈ 60–90 menit), **jangan mulai**: laporkan sisa
waktunya dan tawarkan bounty yang masih terbuka. Membangun entri yang pintunya sudah menutup = kerja hangus
(pernah: permintaan masuk 2 menit sebelum tutup, seluruh persiapan tidak bisa dipakai).

## Perintah nyata

```sh
# 1. Cek status + deadline bounty sebelum menyentuh kanvas
curl -s "https://make.fun/api/competitions/news-image" \
  | python3 -c "import json,sys; d=json.load(sys.stdin); print(d.get('status'), d.get('deadline'), d.get('submissionCount'))"

# 2. Ilustrasi flat geometris (Wiro, tanpa API key di chat; kredensial dari env)
python3 /root/.hermes/skills/creative/wiro-seedream/scripts/wiro_image.py gen \
  --prompt "flat geometric editorial illustration, 2 colors, no text, no faces, square" \
  --out /tmp/news/kartu-01.png --resolution 1k --aspect 1:1

# 3. Gate ukuran/format: harus 1024x1024 dan <= 1 MiB
python3 - <<'PY'
from PIL import Image; import os
p = "/tmp/news/entri.png"
im = Image.open(p)
print(im.format, im.size, round(os.path.getsize(p)/1048576, 2), "MiB")
assert im.size == (1024, 1024) and os.path.getsize(p) <= 1048576
PY
```

## Jebakan

- Menambah kartu sambil mempertahankan 9 foto selalu menurunkan skor; yang dijaga adalah ukuran kartu ≥235×250 px.
- Deadline dibaca setelah mulai = kerja hangus; cek `deadline` di langkah pertama.
- Skor antar-bounty tidak sebanding; bandingkan hanya di kolam yang sama.
- Foto memaksa kotak besar; ilustrasi grafis kecil bisa mengisi 1/3 kartu.
- Teks yang tampak tajam di layar bisa hilang saat di-downscale penilai; cek pada 50%.
- Jangan mengklaim "plafon" tanpa tabel `references/skor-per-versi.md` yang mendukung.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Entri final: `PIL` melaporkan `PNG (1024, 1024)` dan ukuran ≤1 MiB; hitung kartu (1–13) dan briefs (14–38) cocok dengan peta pin.

## Detail references
- `references/juara-puncak-98-93-dan-99-07-ukuran-kartu-bu.md` — Juara puncak (98,93% dan 99,07%): ukuran kartu BUKAN pembeda — empat hal ini yang menjadi pembeda
- `references/hasil-uji-7-des-2026-13-adegan-wiro-vs-13-si.md` — Hasil uji 7 Des 2026: 13 ADEGAN (Wiro) vs 13 SIMBOL — sinyal arah, bukan skor liga
- `references/ilustrasi-resep-flat-geometris-juara-bukan-i.md` — Ilustrasi: resep flat geometris juara (bukan ikon garis, bukan kartun)

## Rujukan lanjutan

- `references/format-disetujui-operator-5-des-2026-pakai-i.md`
- `references/pola-juara-terukur-riset-2-bulan-rank-1-2.md`
- `references/detail-references.md`
- `references/skor-per-versi.md`
- `references/checklist-sebelum-kirim.md`

## Sumber

- https://make.fun
- https://make.fun/desk
- https://wiro.ai/models
