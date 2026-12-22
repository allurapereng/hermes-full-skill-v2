---
name: futuristic
description: 'Use when sci-fi HUD panels, mono readouts, neon states.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, futuristic, sci-fi, hud, dark, monospace]
triggers: ["sci-fi UI", "HUD", "futuristic dashboard", "holographic", "neon interface"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Futuristic — panel HUD yang terasa hidup, tetapi tetap bisa dioperasikan

Antarmuka sci-fi membawa tiga pelajaran nyata: status sistem harus langsung terlihat, tata letak
spasial membantu memahami data, dan aturan visual yang diulang menciptakan dunia yang konsisten.
Jebakannya adalah meniru film: label mungil, kontras rendah, gerak tanpa henti, dan data dekoratif.
Ambil bahasanya, buang drama yang menghalangi penggunaan.

## When to use

- Dasbor pemantauan, alat keamanan, kontrol perangkat, game bertema luar angkasa, atau situs peluncuran teknologi.
- Brief menyebut "sci-fi", "HUD", "hologram", "futuristik", "cyber", atau "neon".
- Butuh tampilan status real-time (suhu, sinyal, progres, alert) dengan latar gelap.
- Ingin menyampaikan kesan presisi dan teknologi tinggi, bukan kehangatan.

Bukan untuk: situs kafe/restoran (`cafe`); dokumen atau jurnal (`claude`, `basic`); UI ramah
konsumen (`friendly`, `fiction`); konsol perusahaan yang mengutamakan kepadatan tenang (`enterprise`).

## Aturan inti (ambang, bukan selera)

1. **Palet terbatas dan bermakna**: latar `#04070D`, cyan `#00E5FF` (13.1:1), teks pale
   `#7FDBFF` (12.9:1), amber `#FFB300` (11.2:1) dan merah `#FF3D00` **hanya untuk state** (warning,
   critical), bukan dekorasi. Panel memakai isi transparan 5–10% (`rgba(0,229,255,.08)`).
2. **Sudut terpotong, bukan bulat**: pakai `clip-path` dengan potongan 45° atau chamfer 8–12px;
   hindari radius bulat, itu mengubah bahasa menjadi konsumen.
3. **Tipografi teknis**: judul Rajdhani/Orbitron/Michroma, uppercase, bobot 500–600, tracking 0.15em;
   readout memakai mono (Share Tech Mono/JetBrains Mono) 11–13px; body minimal 16px.
   Skala contoh: readout 12, body 16, h3 16, h2 24, h1 40.
4. **Grid 4px**: semua jarak kelipatan 4; komponen sejajar pada garis yang sama sehingga terasa
   seperti instrumen, bukan poster.
5. **Kontras tetap aksesibel**: teks ≥ 4.5:1, teks besar ≥ 3:1; jangan meniru HUD film yang redup.
   Animasi/glow tidak boleh menjadi satu-satunya pembawa status.
6. **Gerak punya tugas**: scan line, progress ring, atau pulse hanya untuk menunjukkan aktivitas
   nyata; durasi 400–1200ms, maksimal 2 animasi aktif; sediakan `prefers-reduced-motion`.
7. **Angka memakai `tabular-nums`** dan satuan eksplisit; readout tidak boleh berganti lebar saat
   nilai berubah.

## Langkah kerja

1. Tetapkan peran warna: latar, panel, teks, aksen, warning, critical; hitung kontras.
2. Bangun kerangka grid 12 kolom dengan modul KPI dan panel; gunakan sudut terpotong konsisten.
3. Rancang readout: label uppercase mono kecil, nilai besar mono, satuan, dan tren.
4. Tambahkan visual status: ring, bar segmen, atau indikator titik; selalu dengan label teks.
5. Pasang gerak fungsional (scan/pulse) hanya di panel yang benar-benar live.
6. Uji keyboard, screen reader, reduced-motion, dan layar 1280px.

## Contoh

```css
:root {
  --bg: #04070d;
  --panel: rgb(0 229 255 / 0.06);
  --line: rgb(0 229 255 / 0.28);
  --cyan: #00e5ff;          /* 13.1:1 di bg */
  --text: #7fdbff;          /* 12.9:1 di bg */
  --amber: #ffb300;         /* state warning */
  --red: #ff3d00;           /* state critical */
}
body {
  background:
    radial-gradient(ellipse at 50% 40%, transparent 45%, rgb(0 0 0 / .6)) fixed,
    var(--bg);
  color: var(--text);
  font: 400 16px/1.5 "Rajdhani", system-ui, sans-serif;
}
.panel {
  background: var(--panel);
  border: 1px solid var(--line);
  clip-path: polygon(12px 0, 100% 0, 100% calc(100% - 12px), calc(100% - 12px) 100%, 0 100%, 0 12px);
  padding: 16px;
}
.label { font: 500 12px/1 "Share Tech Mono", ui-monospace, monospace; letter-spacing: 0.15em; text-transform: uppercase; color: var(--cyan); }
.readout { font: 400 28px/1.1 "Share Tech Mono", monospace; font-variant-numeric: tabular-nums; color: var(--text); }
.readout[data-state="warn"] { color: var(--amber); }
.readout[data-state="crit"] { color: var(--red); }
.grid { display: grid; grid-template-columns: repeat(12, 1fr); gap: 8px; }  /* kelipatan 4 */
.meter { height: 6px; background: rgb(127 219 255 / .15); }
.meter > span { display: block; height: 100%; background: var(--cyan); animation: pulse 1.2s ease-in-out infinite; }
@keyframes pulse { 50% { opacity: .55; } }
@media (prefers-reduced-motion: reduce) { .meter > span { animation: none; } }
```

## Edge cases

- **Glow teks**: `text-shadow` menurunkan ketajaman; pakai hanya pada judul, bukan body/readout.
- **Data tidak live**: jangan menampilkan angka palsu atau gerak scan; tampilkan "offline"/"terakhir
  diperbarui".
- **Panel di atas video/gambar**: tambahkan latar semi-opak `rgb(4 7 13 / .75)` agar teks tetap
  terbaca.
- **Layar proyektor**: cyan di latar gelap bisa terlalu terang; sediakan tema "low-light" dengan
  aksen lebih redup tetapi kontras tetap.
- **Font display gagal dimuat**: fallback ke sans system-ui; jangan biarkan huruf kecil semua
  karena uppercase adalah bagian dari bahasa.
- **Ambang status**: jangan membedakan warning/critical hanya dengan warna; sertakan ikon dan teks.

## Guardrail

- Jangan memakai amber/merah sebagai dekorasi; hanya untuk state nyata.
- Jangan memakai radius bulat; gunakan `clip-path` chamfer yang konsisten.
- Jangan membuat label di bawah 11px; body minimal 16px.
- Jangan menambah lebih dari 2 animasi aktif; tidak ada animasi tanpa fungsi.
- Jangan meniru kontras rendah HUD film; semua teks harus lolos 4.5:1.
- Jangan memakai neon berlapis-lapis atau bayangan berwarna di belakang body.

## Kriteria selesai

- [ ] Palet 1 latar + 1 aksen + 2 warna state; amber/merah hanya untuk state.
- [ ] Sudut chamfer konsisten (clip-path), tanpa radius bulat.
- [ ] Grid 4px; judul uppercase tracking 0.15em; readout mono 11–13px.
- [ ] Semua teks ≥ 4.5:1; angka `tabular-nums`.
- [ ] Maksimal 2 animasi aktif, semuanya fungsional; reduced-motion tersedia.
- [ ] Status punya label/ikon, tidak hanya warna.

## Sumber

Dibuka 21 Des 2026. Query: "futuristic UI design sci-fi HUD"; "futuristic web design trends
technology"; "sci-fi interface design typography accessibility".

- designforai — Sci-fi HUD prompt (latar `#04070d`, cyan `#00e5ff`, amber `#ffb300`, merah `#ff3d00`,
  teks `#7fdbff`, panel `rgba(0,229,255,.08)`; Rajdhani/Orbitron uppercase 0.15em, mono readout
  11–13px; chamfer, bukan radius; amber/merah hanya state):
  https://designforai.dev/style/sci-fi-hud
- Macmyths — 14 sci-fi designs (pelajaran: state visibility, spatial thinking, sistem konsisten;
  jebakan film: label mungil, kontras rendah, gerak konstan, data dekoratif; wajib aksesibilitas
  dan reduced motion): https://macmyths.com/14-top-sci-fi-designs-to-inspire-your-next-interface
- Dribbble — Top design trends 2027 (grid 4px ketat, skala tipe tetap, baseline-aligned prices
  sebagai craft yang bertahan): https://dribbble.com/stories/2026/12/15/top-design-trends-2027
