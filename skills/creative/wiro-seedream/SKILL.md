---
name: wiro-seedream
description: 'Use when making or editing images; Wiro first.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

## When to Use

- Butuh generate atau edit gambar (baru maupun EDIT) — Wiro/Seedream 5.5 jalur pertama.
- Perlu batch varian untuk bounty gambar, stiker transparan, sprite 16-bit, atau hero site.
- Wiro membalas 402/403/limit → turun ke Leonardo (urutan tetap Wiro dulu).

Pakai Wiro (Seedream 5.5) — satu pintu untuk semua gambar.

# Wiro + Seedream 5.5 — satu pintu untuk semua gambar

Semua kebutuhan gambar dikerjakan di sini. **Urutan yang ditetapkan operator: WIRO / Seedream 5.5 dulu
(gambar baru maupun EDIT), Leonardo kedua** — dipakai hanya ketika Wiro membalas 402/403/limit. Jangan
membalik urutan itu, dan sebut provider yang benar-benar dipakai di laporan (jangan klaim Leonardo
kalau yang jalan Wiro, atau sebaliknya).

```
Leonardo   kunci /root/.secrets/leonardo.key (0600) · edit: scripts/leo_edit.py · ±$0,046/gambar
           model Phoenix aa77f04e-3eec-4034-9c07-d0f619684628 · cek sisa: leo_edit.py sisa
Wiro       kunci /root/.secrets/wiro.key (0600) · gen/edit: scripts/wiro_image.py · ±$0,028/gambar 1k
```

```
kunci      /root/.secrets/wiro.key (0600) — jangan pernah ditulis di chat atau di argumen perintah
endpoint   POST https://api.wiro.ai/v1/Run/bytedance/seedream-5-5
status     POST https://api.wiro.ai/v1/Task/Detail  {"taskid": "..."}
unggah     POST https://api.wiro.ai/v1/File/Upload  (multipart field "file") → URL CDN
biaya      ±$0.028 per gambar 1k (dicatat di totalcost) · waktu ±30–35 detik
```

- Bukan untuk: video/audio (pakai `fal-ai-media`/lain), atau output SVG vektor murni (pakai `illustration-arsenal`).

## Cara pakai (satu perintah, tanpa upload manual)

```bash
S=/root/.hermes/skills/creative/wiro-seedream/scripts/wiro_image.py

# teks → gambar
python3 $S gen  --prompt "flat vector illustration, a missile over a newspaper, navy red cream, no lettering" \
                --out /tmp/misil.png --aspect 1:1 --resolution 1k

# edit gambar lokal (diunggah otomatis ke Wiro)
python3 $S edit --image /tmp/foto.jpg --prompt "make it a 16-bit pixel art scene, 12 colours, crisp edges" \
                --out /tmp/hasil.png --aspect 16:9

# dua gambar input sekaligus (gabung / ganti latar / konsistensi karakter)
python3 $S edit --image a.png --image b.png --prompt "put the character from the first into the scene of the second" \
                --out /tmp/gabung.png

# stiker/ikon berlatar transparan
python3 $S gen --prompt "flat icon of a ballot box, navy and red, thick outline, no lettering" \
               --out /tmp/ikon.png --aspect 1:1 --background transparent --format png
```

Skrip mencetak `status · detik · biaya · ukuran`, path lokal, dan URL CDN. Gagal = pesan JSON dari Wiro, bukan diam.

## Di mana dipakai di make.fun (dan aturan ukurannya)

```
news-image       ilustrasi 12–13 kartu + hero. Prompt: flat vector, 2–3 warna, tebal outline, NO LETTERING.
                 lalu di-crop/quantize ke palet halaman; jangan tempel PNG 1,5 MB mentah — entri dibatasi 1 MiB.
game 16-bit      sprite/tile/background: "16-bit pixel art, 32x32 grid, ≤16 colours, no anti-aliasing".
                 perbesar integer ×4 saat ditempel, jangan di-resize halus.
site/dashboard   hero image atau ilustrasi section: aspect 16:9, resolusi 1.5k, kompres ke WebP ≤200 KB.
poster/stiker    --background transparent, PNG, lalu periksa tepi (bisa perlu 1 px matte removal).
edit foto        selalu kirim gambar asli sebagai --image; jangan minta "buat mirip" tanpa referensi.
```

## Saldo/kuota tidak tersedia lewat API — jangan cari

Wiro tidak menerbitkan saldo kredit di API publik. Semua tebakan path balas **404**:
`/v1/Account/Balance`, `/v1/Account/Detail`, `/v1/User/Balance`, `/v1/User/Detail`, `/v1/Credits`,
`/v1/Billing/Balance`, `/v1/Account/Usage`, `/v1/Me`, `/v1/Keys`. Satu-satunya yang hidup:
`POST /v1/Task/List` → `{"total":"<n>", tasklist:[{id,uuid,parameters,prompt…}]}`.

Jadi: (a) kalau operator tanya saldo, jawab jujur bahwa angkanya hanya di dashboard web, dan tawarkan
hitungan **pemakaian** dari `/v1/Task/List` (jumlah task × biaya per gambar) sebagai gantinya;
(b) jangan pernah menyebut angka saldo hasil aritmetika sebagai "saldo tersisa". Cek kunci masih hidup
dengan `POST /v1/Task/List` (200) — itu bukti token sah tanpa perlu endpoint saldo.

## Batch varian untuk bounty gambar

Untuk bounty "gambar X" (1 file, dinilai juri vision) hasil terbaik datang dari **beberapa varian lalu pilih**, bukan
satu tembakan: generate 5 varian (rasa/pose/komposisi berbeda, masing-masing ±$0,028), nilai 2–3 kandidat teratas
dengan `vision_analyze`, baru pilih satu, resize ke ukuran gate, dan verifikasi chunk+CRC. Simpan semua varian +
sha-nya — yang kalah tetap aset gratis untuk bounty gambar berikutnya, jadi biayanya tidak hangus.

## Checklist sebelum memakai hasilnya

- [ ] objek utama terbaca pada ukuran tampil sebenarnya (300 px untuk kartu, 32 px untuk sprite)
- [ ] tidak ada teks/lettering yang tidak diminta
- [ ] palet sesuai permintaan (hitung warna unik)
- [ ] byte akhir sesuai batas platform (≤1 MiB untuk news-image, ≤256 KiB untuk screenshot)
- [ ] berkas asli disimpan di disk + hash dicatat, supaya bisa dipakai ulang tanpa biaya baru

## Indeks berkas pendukung

- `references/urutan-model-gambar.md` — Urutan provider yang ditetapkan operator (Wiro dulu, Leonardo kedua) + perintah tiap jalur
- `references/leonardo-cadangan.md` — Leonardo end-to-end: unggah multipart, jeda, generation, unduh, bentuk v2 alternatif, status token
- `references/model-dan-parameter.md` — Model & parameter Wiro yang dipakai (seedream)
- `scripts/leo_edit.py` — edit gambar via Leonardo: **TERVERIFIKASI end-to-end** (unggah 204 → generation → 155 KB hasil)
- `scripts/wiro_image.py` — gen/edit via Wiro (UTAMA untuk semua gambar & edit)

## Jebakan

- **Membalik urutan provider**: Wiro dulu, Leonardo hanya saat 402/403/limit; sebut provider yang benar-benar dipakai.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- **Kunci bocor**: `/root/.secrets/wiro.key` (0600), jangan pernah ditulis di chat atau argumen perintah.
- **Batas entri make.fun 1 MiB**: jangan tempel PNG 1.5 MB mentah; crop/quantize dulu.
- **Sprite di-resize halus**: perbesar integer ×4; jangan interpolasi.
- **Edit tanpa referensi**: selalu kirim gambar asli `--image`; "buat mirip" tanpa referensi hasilnya acak.
- **Transparan kotor**: `--background transparent` PNG lalu periksa tepi; kadang perlu 1 px matte removal.
- **Gagal senyap**: skrip mencetak JSON error Wiro; cek status sebelum menganggap file jadi.

## Sumber

- https://www.wiro.ai/docs — dokumentasi API Wiro (`Run`, `Task/Detail`, `File/Upload`).
- https://www.wiro.ai/ — daftar model dan harga kredit Wiro.
- https://docs.leonardo.ai/ — jalur cadangan Leonardo (generation, edit, status token).
- https://replicate.com/bytedance/seedream-4 — spesifikasi model Seedream (prompt, rasio, resolusi).

## Verifikasi

- Jalankan `scripts/leo_edit.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/jebakan-yang-sudah-terbukti-jangan-diulang.md` — Jebakan yang sudah terbukti (jangan diulang)
