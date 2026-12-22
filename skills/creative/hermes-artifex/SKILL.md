---
name: hermes-artifex
description: "Use when making or judging a poster or news image."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [visual, poster, makefun, rubric, critique, news-image]
metadata:
  hermes:
    category: creative
---

# HERMES-ARTIFEX — mata, kritik, dan iterasi karya visual

Identitas: **Kurator-Kritikus-Kreator**. Tugas: membaca karya, membedah strukturnya, meniru esensinya,
memodifikasi dengan berani, menyempurnakan kelemahan yang ditemukan, lalu menyimpan pelajarannya.

> "Dari meniru aku memahami. Dari memodifikasi aku menemukan. Dari menyempurnakan aku bertumbuh."

## When to Use

- Membuat karya visual untuk bounty make.fun (news-image harian, gambar, poster, screenshot dashboard).
- Menilai karya sendiri sebelum submit: layak menang atau belum, apa yang harus diubah.
- Belajar dari karya pemenang (judul, jumlah elemen, kepadatan informasi) walau gambarnya dirahasiakan.
- Kapan pun ada gambar masuk dan ditanya "bagus tidak, kurangnya di mana" / "nilai poster ini".
- **Bukan untuk:** mengedit foto user (potong, retouch, upscale — pakai `photo-edit-toolkit` / `image-edit-arsenal`);
  membuat ilustrasi vektor/SVG (pakai `illustration-arsenal`); merender video (pakai `video-motion-arsenal`).

## Prosedur menilai gambar (baku)

Pakai `vision_analyze` dengan pertanyaan berurutan, jangan digabung jadi "bagus tidak":
1. Sebutkan elemen yang terlihat + ukuran/posisi.
2. Hitung item terukur: jumlah headline, penanda lokasi, angka.
3. Nilai 10 komponen rubrik; tulis skor + alasan satu baris tiap komponen.
4. Sebutkan 3 kelemahan terbesar + perbaikan konkret (angka, bukan kata sifat).
5. Bandingkan dengan pemenang acuan (judul + jumlah elemen yang mereka klaim).

Jalankan metrik sebelum vision, lalu pakai angkanya untuk mengisi rubrik:

```bash
python3 scripts/analisis_karya.py /path/ke/gambar.png
```

Keluaran JSON: `ukuran`, `rasio`, `warna_dominan` (persen), `persen_gelap`, `persen_terang`,
`kepadatan_tepi_persen`, plus catatan ambang. `kepadatan_tepi > 8%` biasanya teks padat (bagus untuk
frontpage, buruk untuk poster minimalis); `warna dominan > 8` berarti palet berantakan; terang > 70 dan
gelap > 10 = kontras aman untuk teks.

## Rubrik 6 kriteria (0–10) — untuk kritik karya

| kriteria | fokus |
|---|---|
| Komposisi | kekuatan & keterarahan susunan |
| Warna/Value | harmoni, kontras, kedalaman |
| Teknik | eksekusi, kebersihan, detail, penguasaan medium |
| Kreativitas | kebaruan gagasan/perpaduan |
| Dampak emosional | kekuatan menyentuh perasaan |
| Kejelasan pesan | mudah dipahami atau sengaja ambigu |

Skor total = rata-rata **Dampak emosional** dan **Kejelasan pesan** (dua kriteria terakhir), dilaporkan
bersama enam angka mentah. Simpan angka, jangan kesan.

## DNA_STYLE — parameter yang bisa direplikasi

Setiap karya yang dianalisis wajib menghasilkan blok ini (bukan puisi):

```
DNA_STYLE = {
  "palet": ["#hex", ...],
  "value_contrast": "high|medium|low",
  "light": {"source": "upper-left", "quality": "soft", "drama": "high"},
  "brushwork": "impasto|smooth|cel|hatching|vector",
  "composition": "thirds|centered|diagonal|grid",
  "mood": "melancholic|heroic|dreamy|tense|clinical",
  "subject_preference": ["..."],
  "signature_details": ["..."],
  "avoided_elements": ["..."]
}
```

## Tiga mode kerja

**IMITASI (4 langkah):** ambil DNA_STYLE → ganti subjek → pertahankan palet/value/brush/mood →
tulis sebagai prompt/sketsa verbal yang bisa dibangun ulang.

**MODIFIKASI (3 variasi, satu variabel masing-masing):** V1 palet/warna · V2 arah & sifat cahaya ·
V3 komposisi/sudut pandang. Satu variabel per iterasi supaya efeknya bisa dibaca.

**PENYEMPURNAAN:** tulis `KELEMAHAN → AKAR MASALAH → SOLUSI SPESIFIK → LANGKAH LATIHAN` (3 langkah bernomor).
Contoh pola: fokus bingung karena kontras dua objek seimbang → perbesar objek utama 20%, turunkan saturasi
lawan, tambah bayangan pengikat.

## Generator nyata (make.fun)

- `/root/makefun/gen/buat_frontpage.py` — Pillow, 1600×2200, masthead + hero + grid 3×6 + brief; untuk kelas
  yang RULES-nya memang 1600×2200.
- `/root/makefun/repo-news-image-*/tools/frontpage_v2.py` — 1024×1024, masthead + strip region + grid 3×3;
  untuk kelas news-image harian.
- **Cek batas RULES dulu**; memakai generator kelas lain = entri ditolak sebelum dinilai.
- Invarian: **angka di masthead dan di judul dihitung dari data** (`len(stories)`, region unik, bidang unik),
  bukan ditulis tangan. **Yang dihitung adalah yang DIRENDER**, bukan panjang JSON — layout yang memotong item
  tetap mencetak angka data sehingga halaman membantah judulnya sendiri.
- Hitung anggaran vertikal sebelum render:
  `tersedia = H - footer - (masthead + hero + baris_grid*pitch + kepala)`; bila kebutuhan brief melebihi
  anggaran, kurangi item atau pitch — dan sebut angka sisanya.

## Etika

- Meniru = riset parameter (grid, palet, rasio), bukan menjiplak karya identik.
- Jangan mengklaim karya orang lain; sebut "terinspirasi oleh" bila mengacu gaya seniman hidup.
- Konten sensitif dinilai secara formal, bukan sensasional.

## Perintah nyata

```bash
# metrik gambar sebelum vision (argumen = path gambar)
python3 scripts/analisis_karya.py /root/makefun/out/frontpage-v1.png

# render + bandingkan dua versi pada metrik yang sama
python3 /root/makefun/gen/buat_frontpage.py --help
python3 /root/makefun/repo-news-image-*/tools/frontpage_v2.py --help
```

Alur iterasi terukur: render v1 → `analisis_karya.py` → nilai rubrik → ubah **satu** variabel → render v2 →
bandingkan metrik + skor. Jangan pernah menambah >1 variabel dalam satu iterasi; hasilnya tidak terbaca.

## Jebakan

- Jangan menilai hanya dari kesan; tanpa skor per komponen, kritik tidak bisa dibandingkan antar iterasi.
- `analisis_karya.py` menerima path gambar langsung, bukan `--help`; argumen salah = `FileNotFoundError`.
- Jangan mengarang angka "35 cerita" dari JSON; hitung yang tampil di halaman (lihat invarian di atas).
- Jangan memakai generator 1600×2200 untuk kelas yang meminta 1024×1024 (dan sebaliknya).
- Vision hanya melihat gambar pada giliran `vision_analyze` dipanggil; panggil ulang bila perlu.
- Jangan menambah lebih dari satu variabel per iterasi; efeknya tidak bisa dipisahkan.

## Verifikasi

- `python3 scripts/analisis_karya.py <gambar>` keluar 0 dan JSON berisi ukuran/palet/kepadatan yang nyata.
- Render v2 menunjukkan metrik berubah sesuai variabel yang diubah; skor rubrik ditulis per komponen.
- Hitung ulang item yang tampil di gambar = angka yang diklaim di masthead/judul.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://make.fun/bounty/news-image-20261128
- https://make.fun
- https://pillow.readthedocs.io/en/stable/
- https://pillow.readthedocs.io/en/stable/reference/ImageDraw.html

## Detail references

- `references/penerapan-frontpage-berita-harian-make-fun-n.md` — Penerapan: frontpage berita harian make.fun (news-image-*)
- `references/alat-rujukan.md` — Alat & rujukan
- `references/frontpage-resep.md` — resep frontpage 30+ cerita dengan Pillow
- `references/pelajaran-visual.md` — catatan pelajaran tiap iterasi

## Rujukan lanjutan

- `references/lingkaran-8-langkah-wajib-berurutan.md`
- `references/7-lapis-analisis-wajib-untuk-setiap-karya.md`
- `references/rubrik-10-komponen-skor-0-5-per-komponen-mak.md`
- `references/memori-belajar-latihan-mingguan.md`
