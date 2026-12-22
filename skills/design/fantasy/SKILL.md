---
name: fantasy
description: 'Use when dark-fantasy RPG UI: ornate frame, muted myth.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, fantasy, game-ui, dark, typography, accessibility]
triggers: ["fantasy UI", "RPG interface", "dark fantasy", "medieval font", "game HUD"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Fantasy — dunia gelap yang megah, tapi HUD tetap bisa dibaca

Fantasy gelap dibangun dari materialitas kuno: batu, besi, kulit, perkamen. Kuncinya **kemegahan
yang ditahan**—satu aksen emas atau merah di atas gelap yang luas—dan kontras yang disisihkan untuk
hal penting. Pedang, sihir, dan rune boleh dekoratif; angka HP dan reticle tidak.

## When to use

- UI game RPG, tabletop digital, situs worldbuilding, atau pengalaman naratif bertema abad pertengahan.
- Brief menyebut "fantasy", "medieval", "dark fantasy", "RPG", "gothic", atau "kastil".
- Butuh bingkai ornamen, tipografi blackletter untuk judul, dan palet gelap berkabut.
- Ada HUD (health, mana, minimap) yang harus terbaca di atas latar dunia yang berubah-ubah.

Bukan untuk: produk SaaS perusahaan (`enterprise`, `corporate`); situs kafe hangat (`cafe`);
antarmuka sci-fi (`futuristic`); kartun ramah anak (`fiction`).

## Aturan inti (ambang, bukan selera)

1. **Palet 4 netral gelap + 2 aksen**: Void Black `#0A0A0F`, Dungeon Stone `#1A1A24`, Fortress Grey
   `#2A2A38`, Smoke `#4A4A5A`; aksen emas dan crimson. Emas dan merah hanya untuk hal penting;
   kemegahan muncul dari kelangkaan.
2. **Kontras untuk HUD, bukan untuk dekorasi**: angka/status ≥ 4.5:1; teks besar ≥ 3:1. Smoke
   `#4A4A5A` di atas Void Black hanya **2.27:1**—jangan dipakai untuk body; pakai `#9A9AAB` atau
   lebih terang.
3. **Blackletter hanya untuk display**: judul, nama tempat, atau cap; ukuran ≥ 32px. Body memakai
   serif yang tenang (mis. companion Grenze/roman serif) ≥ 16px dengan line-height 1.5.
4. **Aksesibilitas game**: sekitar 2.9 miliar orang hidup dengan low vision; kontras harus cukup
   pada HUD meter, reticle, dan indikator damage. Sediakan opsi kontras yang bisa diatur—sebagian
   pemain dengan disabilitas kognitif justru terganggu kontras sangat tinggi.
5. **Materialitas halus**: tekstur batu/kulit/perkamen sebagai overlay ≤ 8–10% opasitas; bayangan
   dalam dan tepi gelap, bukan blur lembut.
6. **Satu bahasa bingkai**: sudut dan ornamen memakai satu motif (mis. ukiran sudut, garis emas
   tipis); jangan mencampur bingkai bulat, kartu modern, dan glyph emoji.
7. **Jangan mengandalkan warna**: musuh/sekutu, rarity, atau status memakai bentuk/ikon + label.

## Langkah kerja

1. Tetapkan 4 warna netral gelap dan 2 aksen; hitung kontras untuk teks HUD.
2. Pilih dua font: blackletter display (judul saja) + serif body yang terbaca.
3. Rancang bingkai: border ganda tipis, sudut berukir SVG, atau garis emas 1px; simpan sebagai
   komponen agar konsisten.
4. Susun HUD: posisi tetap (kiri atas health, kanan atas minimap), target ≥ 24px, angka tabular.
5. Tambahkan tekstur dan pencahayaan: vignette gelap, gambar desaturasi rendah, sorot rune lokal.
6. Uji di atas latar paling terang dan paling gelap; uji dengan opsi kontras tinggi dan reduced motion.

## Contoh

```css
:root {
  --void: #0a0a0f;
  --stone: #1a1a24;
  --fortress: #2a2a38;
  --smoke: #4a4a5a;        /* 2.27:1 di void — dekorasi saja */
  --text: #e8e4d8;         /* di atas stone: 13.6:1 */
  --text-2: #b9b3a3;       /* di atas stone: 8.3:1 */
  --gold: #c9a227;
  --crimson: #8e1c1c;
  --serif-body: "Crimson Pro", Georgia, serif;
  --display: "Grenze Gotisch", "Cinzel", Georgia, serif;
}
body { background: var(--void); color: var(--text); font: 400 18px/1.6 var(--serif-body); }
h1 { font-family: var(--display); font-weight: 600; font-size: clamp(2.5rem, 6vw, 4.5rem); letter-spacing: 0.02em; }
.panel {
  background: linear-gradient(180deg, var(--stone), #12121a);
  border: 1px solid #3a3a4a;
  box-shadow: inset 0 0 0 1px #0a0a0f, inset 0 0 24px rgb(0 0 0 / 0.6);
  padding: 20px;
}
.panel::before { content: ""; position: absolute; inset: 6px; border: 1px solid rgb(201 162 39 / 0.35); pointer-events: none; }
.hud-number { font-family: "Cinzel", serif; font-variant-numeric: tabular-nums; color: var(--gold); text-shadow: 0 1px 0 #000; }
.hud-btn { min-width: 32px; min-height: 32px; background: var(--fortress); border: 1px solid var(--gold); color: var(--text); }
.hud-btn:focus-visible { outline: 2px solid var(--gold); outline-offset: 2px; }
```

## Edge cases

- **Latar game terang (salju/padang)**: HUD butuh scrim gelap lokal atau bayangan teks; jangan
  hanya mengandalkan warna emas.
- **Blackletter panjang**: kata Jerman/Inggris dengan huruf rapat sulit dibaca; pakai hanya untuk
  1–4 kata; jangan untuk menu navigasi atau harga.
- **Terlalu banyak ornamen**: kurangi; satu bingkai + satu tekstur per layar sudah cukup.
- **Opsi kontras**: sediakan toggle "kontras tinggi" yang menaikkan teks dan menebalkan outline;
  jangan menghapus tekstur sepenuhnya bila itu bagian dari identitas.
- **Font blackletter tidak tersedia**: fallback ke serif kapital (Cinzel/Trajan-like) agar tetap
  berkarakter tanpa kehilangan keterbacaan.
- **Animasi api/run**: batasi pada `opacity`/`transform`, sediakan mode gerak dikurangi.

## Guardrail

- Jangan memakai Smoke `#4A4A5A` untuk teks body di atas Void Black (2.27:1).
- Jangan memakai blackletter untuk body, menu, atau di bawah 32px.
- Jangan menambah lebih dari dua aksen (emas + crimson); jangan tiga warna cerah sekaligus.
- Jangan memakai emoji sebagai ornamen bingkai; gambar SVG atau border.
- Jangan menaruh teks penting hanya di atas gambar ramai tanpa panel/scrim.
- Jangan menutup tombol dengan tekstur atau animasi yang menurunkan kontras.

## Kriteria selesai

- [ ] Palet 4 netral + 2 aksen; emas/crimson hanya untuk elemen penting.
- [ ] Body ≥ 4.5:1; HUD dan target ≥ 24px; ada opsi kontras tinggi.
- [ ] Blackletter hanya display ≥ 32px; body serif ≥ 16px.
- [ ] Satu motif bingkai dan satu tekstur ≤ 10% opasitas.
- [ ] Status memakai ikon/bentuk + label, bukan warna saja.
- [ ] Diuji di latar terang dan gelap; motion dikurangi tersedia.

## Sumber

Dibuka 21 Des 2026. Query: "fantasy game UI design ornate typography"; "fantasy web design medieval
typography"; "game UI fantasy readability accessibility".

- Chris Lemke — Dark Fantasy design reference (Void Black `#0A0A0F`, Dungeon Stone `#1A1A24`,
  Fortress Grey `#2A2A38`, Smoke `#4A4A5A`; restrained opulence; materialitas kuno; kontras lewat
  kelangkaan): https://chrislemke.github.io/website_designs/designs/Dark_Fantasy.html
- Xbox Accessibility Guideline 102 — Contrast (2.9 miliar orang low vision; periksa HUD meter,
  reticle, indikator damage; kontras sangat tinggi bisa menyulitkan sebagian pemain, jadi harus bisa
  diatur): https://docs.xbox.com/build/game-principles/accessibility/xag-deep-dives/xag-102-contrast
- Fluxes — 70 free fantasy fonts (blackletter untuk display, pasangan serif yang lebih terbaca untuk
  body; Cinzel Roman capitals): https://freebies.fluxes.com/blog/best-free-fantasy-style-fonts
