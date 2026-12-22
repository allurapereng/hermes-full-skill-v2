---
name: makefun-game-dna
description: "Use when designing a make.fun game frame judges can read."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: business
tags: [makefun, game, judging, hud, screenshot]
triggers:
  - "make.fun game entry"
  - "HUD game untuk dinilai juri"
  - "contact sheet game"
dependencies: []
---

# DNA Juara Game make.fun

Pola yang menang dibedah dari artefak juara (`gta6-01` 93,53%, `roblox-brainrot-01` 91,38%,
`threejs-fps-02` 88,74%, `best-game-01` 86,93%, `makefun-frontend-01` 88,42%). Inti: juri menilai
apa yang **terlihat di frame** dalam waktu singkat, bukan kode.

## When to use

- Membangun entri game make.fun dengan HUD padat, contact sheet, atau bukti progres berangka.
- Memilih pola A (single frame) vs B (contact sheet) sesuai RULES bounty.
- Menyiapkan screenshot game untuk juri yang hanya melihat gambar.

Bukan untuk: bounty non-game (site/dossier → `makefun-site-dna`), atau mekanika fee/kuota
(`makefun-rules-gate`), atau mencegah regresi (`makefun-no-regression`).

## Langkah kerja

1. **Baca RULES** bounty: pola yang diminta (A/B), ukuran, batas byte, jumlah panel, larangan aset.
2. **Bedah 1–2 artefak juara** di referensi; catat apa yang terbaca di frame. Kalau belum ada
   benchmark, tulis "belum tersedia" dan jangan menebak dari selera.
3. **Pilih pola**:
   - **C** bukti progres berangka (total, laju per detik, level/rebirth, dua penghitung koleksi);
   - **F** penanda hasil (panel A/B, centang, `6 TO GO`, timer, skor, multiplier, ringkasan teks);
   - **D** variabel tersembunyi dibuat terlihat (kerucut pandang, alarm WARY, concealment);
   - **E** panel pemantau AI (daftar musuh + status + kamera).
4. **Bangun HUD dari state nyata**: health, ammo, uang, waktu, jarak. Tidak ada angka hiasan.
5. **Ukur kontras** dan cetak hasilnya (XAG 102: 4,5:1 teks normal, 3:1 teks besar/elemen UI;
   jangan andalkan merah/hijau saja — pasangkan bentuk/ikon).
6. **Render contact sheet**: tiap panel berbeda; autoplay membuktikan ≥2 misi selesai + 1 gagal.
7. **Optimalkan** ≤256 KiB, 1280×720 (atau sesuai RULES), tanpa referensi jaringan.
8. **Kirim ke chat dulu** (screenshot + commit + ukuran); tunggu perintah submit operator.

## Contoh pengukuran kontras

```bash
python3 ~/.hermes/skills/business/makefun-game-dna/scripts/hud_contrast.py shot.png   # jika tersedia
# manual: rasio = (L1+0.05)/(L2+0.05); target >=4.5 teks kecil, >=3.0 teks besar/ikon
```

## Edge case

- Game tanpa end screen di contact sheet = kriteria "selesai/main" hilang; selalu sertakan panel akhir.
- HUD sanggup tapi state tidak berubah: juri melihat angka diam → dianggap palsu.
- Aset 3D: `wiro-seedream` prompt "16-bit pixel art, 32x32 grid, 16 colours, no anti-aliasing,
  transparent background", lalu perbesar integer ×4.
- Font tipis di atas latar ramai: naikkan kontras atau beri plate gelap di belakang teks.
- Satu panel "bagus" saja: juri itch.io melihat cover 315:250 dan 3–5 screenshot; panel pertama
  harus menunjukkan gameplay, bukan menu.
- Waktu evaluasi juri ~5 menit termasuk loading/tutorial (Sandbox): taruh aksi inti di 10 detik pertama.

## Guardrail

- Jangan submit otomatis bila bounty sudah punya entri berjalan; operator memilih versi final.
- Jangan hardcode angka HUD untuk memoles skor; semua dari state.
- Jangan pakai aset berlisensi tanpa bukti; jangan menyalin entri lain.
- Jangan mengecilkan screenshot dengan merusak keterbacaan (kompresi berlebih).

## Kriteria selesai

- [ ] Benchmark dibedah atau dinyatakan belum tersedia.
- [ ] Pola dipilih sesuai RULES; tiap panel berbeda.
- [ ] Angka HUD dari state nyata, kontras diukur dan dicetak.
- [ ] Autoplay membuktikan ≥2 misi selesai + 1 gagal (bila ada misi).
- [ ] Ukuran/format sesuai; tanpa referensi jaringan; dua build byte-identik.

## Sumber

- https://docs.xbox.com/build/game-principles/accessibility/xag-deep-dives/xag-102-contrast — rasio kontras HUD/teks dan jebakan merah-hijau.
- https://studio-docs.sandbox.game/game-jams/game-jam-judging-rules — jendela evaluasi ~5 menit, loading/tutorial dihitung.
- https://itch.io/docs/creators/getting-started — cover 315:250 (min 630×500), 3–5 screenshot.

## Referensi

- `references/dua-pola-yang-menang-pilih-sesuai-rules-jang.md`, `references/pola-juara-2-bulan-terukur-2026-12-06.md`
- `references/pola-d-variabel-tersembunyi-dibuat-terlihat-.md`, `references/pola-e-panel-pemantau-ai-juara-best-heist-ga.md`
- `references/pola-g-skuad-3d-ber-tulang-naik-dari-kanvas-.md`, `references/gerbang-transkrip-saat-submit-game-wajib-buk.md`
- `references/benchmark-dulu-kirim-kemudian.md`, `references/aturan-yang-lahir-dari-bukti.md`
