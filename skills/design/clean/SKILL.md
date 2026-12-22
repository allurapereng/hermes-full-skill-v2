---
name: clean
description: 'Use when a calm UI needs disciplined constraints.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, clean, whitespace, restraint, cognitive-load, ui]
triggers: ["clean ui", "tampilan kalem", "rapikan interface", "kurangi kekacauan visual"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Clean — tenang lewat aturan, bukan sekadar mengurangi elemen

Clean adalah disiplin: satu aksen, satu radius, skala tipe kecil, satu keluarga ikon, satu aksi
jelas per layar, satu bahasa pemisah. Ini berbeda dari `minimal` yang menekankan ruang kosong dan
satu ide per section; clean menekankan default yang konsisten dan beban kognitif rendah.

## When to use

- Aplikasi/landing yang terasa berisik: terlalu banyak warna, ukuran, border, dan CTA.
- Brief minta "clean", "calm", "tidak ramai", "gampang dipakai".
- Dashboard atau setting page yang perlu dipindai cepat tanpa kehilangan karakter brand.

Bukan untuk: tampilan editorial majalah (`modern`); sistem Material formal (`material`); UI tanpa
tekanan visual sama sekali (`minimal`); halaman cetak bertekstur (`paper`).

## Aturan inti (ambang, bukan selera)

1. **Satu aksen + tint**: aksen hanya untuk aksi utama, state aktif, seleksi, fokus, data kunci;
   sisanya ramp netral. Warna tambahan hanya untuk status (sukses/warning/danger).
2. **Satu radius** (mis. 10px) untuk semua kontrol/kartu; **satu bayangan** maksimal, boleh nol.
3. **Skala tipe kecil**: 4-5 ukuran total (mis. 13/16/20/28/36), 1 keluarga utama + 1 mono opsional.
4. **Satu keluarga ikon**, satu bobot (mis. 1.75px stroke), ukuran 16/20/24.
5. **Satu aksi utama per layar**; aksi sekunder berbentuk teks/outline. Jangan dua tombol solid
   bersebelahan.
6. **Satu bahasa pemisah**: pilih garis 1px `border` atau jarak/permukaan, jangan keduanya di item
   yang sama.
7. **Beban kognitif**: maks 5-7 item navigasi utama; sembunyikan opsi lanjutan di balik expander;
   label konsisten di seluruh aplikasi; posisi tombol utama konsisten.
8. **Kontras**: teks >= 4.5:1; ikon/border >= 3:1; focus 2px terlihat; target >= 44px.

## Langkah kerja

1. Inventaris: hitung jumlah warna unik, ukuran font, radius, shadow, ikon, dan CTA per layar.
2. Pangkas ke ketentuan di atas; ganti aksen sekunder dengan tint dari aksen utama.
3. Tulis token (`--accent`, `--neutral-*`, `--radius`, `--space-*`) dan larang raw hex di komponen.
4. Susun ulang tiap layar: 1 aksi utama, 1 blok bukti, 1 penutup; pindahkan sisanya ke halaman lain.
5. Sederhanakan form: satu kolom, label di atas, bantuan singkat, error di dekat field.
6. Uji 5 pengguna/ 5 tugas atau minimal heuristik: apakah langkah berikutnya jelas dalam 3 detik?

## Contoh

```css
:root {
  --accent:#2563eb; --accent-soft:#eff6ff;
  --bg:#ffffff; --surface:#f8fafc; --line:#e2e8f0;
  --ink:#0f172a; --muted:#475569;
  --radius:10px; --space:8px;
  --shadow: 0 1px 2px rgb(15 23 42 / .06);
  --font: "Inter", system-ui, sans-serif;
}
.card { background:var(--surface); border:1px solid var(--line); border-radius:var(--radius);
        padding:calc(var(--space)*3); box-shadow:none; }
.btn-primary { background:var(--accent); color:#fff; border-radius:var(--radius);
               padding:.625rem 1rem; border:0; }
.btn-primary:hover { background:#1d4ed8; }
.btn-primary:focus-visible { outline:2px solid var(--accent); outline-offset:2px; }
.icon { width:20px; height:20px; stroke:currentColor; stroke-width:1.75; fill:none; }
```

## Edge cases

- **Tabel banyak kolom**: clean bukan menghapus data; pertahankan header, ratakan angka, sembunyikan
  kolom sekunder di mobile dengan detail yang bisa dibuka.
- **Brand butuh dua warna**: pakai satu sebagai aksen, satu sebagai tint/status; jangan dua-duanya
  untuk CTA.
- **Halaman pengaturan panjang**: kelompokkan ke 3-5 section bernomor/berjudul; progressive disclosure.
- **Dark mode**: satu ramp netral gelap; aksen tetap satu; jangan menambah shadow untuk elevasi.
- **Klien minta "lebih hidup"**: tambahkan satu momen berkarakter (ilustrasi/empty state), bukan
  warna dan font baru.

## Guardrail

- Jangan menyembunyikan label, teks bantuan, atau focus ring demi kesederhanaan.
- Jangan memakai lebih dari 1 aksen dan 2 status warna; jangan menjadikan status sebagai dekorasi.
- Jangan mencampur garis pemisah dan permukaan kartu pada item yang sama.
- Jangan menambah font/ikon/radius baru untuk satu komponen "khusus".

## Kriteria selesai

- [ ] 1 aksen + netral; 1 radius; maks 1 bayangan; 4-5 ukuran tipe.
- [ ] 1 aksi utama per layar; maks 7 item navigasi utama.
- [ ] Semua teks >= 4.5:1; ikon/border >= 3:1; focus 2px; target >= 44px.
- [ ] Form satu kolom, label di atas, error di dekat field.
- [ ] 360px tanpa scroll horizontal; state kosong/loading/error ada.

## Sumber

Dibuka 21 Des 2026 (query: "clean web design principles whitespace hierarchy",
"clean ui design system guidelines", "simple interface design cognitive load"):

- Clean App Design — satu aksen, whitespace, satu radius, skala tipe kecil, satu keluarga ikon,
  satu aksi per layar: https://saglitz.com/design/clean-app-design
- NN/g — Minimize Cognitive Load to Maximize Usability (beban kerja memori, batas kapasitas):
  https://www.nngroup.com/articles/minimize-cognitive-load/
