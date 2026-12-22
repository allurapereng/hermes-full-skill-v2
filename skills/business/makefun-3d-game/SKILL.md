---
name: makefun-3d-game
description: 'Use when building a make.fun 3D browser game.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: business
---

# Game 3D untuk make.fun (bounty $500–$1.666)

## When to Use

- Bounty `best-*-game`, `threejs-*`, `gta6-*`, `roblox-*`, game browser apa pun di make.fun.
- Sebelum menulis kode game: baca §1 — juri menilai dari **screenshot**, bukan dari kode.
- Game 2D/runner/escape (mis. kelas `turkey-run-game-01`) memakai hukum yang sama; kriteria verbatim, desain
  pembeda, dan gate-nya ada di `references/escape-runner-bounty.md`.

- Bukan untuk: membuat gambar/cover dari nol → `creative/wiro-seedream` atau `creative/illustration-3d-master`; menulis dossier naratif → `business/makefun-expert`; game 2D sederhana → `creative/online-game-build`.

**Pemicu tambahan:**
- Bounty game browser 3D di make.fun (flight, chase, open world) sebelum menulis kode.
- Screenshot terlihat bagus tetapi peringkat papan tetap rendah.
- Butuh contact sheet / screenshot yang lolos kriteria juri.

## 1. Hukum yang terbukti (jangan diulang)

- **Juri melihat game terutama dari screenshot + outline kode.** RULES flight verbatim: *"the judge sees your game
  mostly through its screenshots"* dan kriteria 1 menghitung *"a cockpit or chase view over recognisable terrain,
  the aircraft in frame with instruments lit, a runway or a target ring ahead, and altitude, speed and heading on
  the HUD"*.
- Bukti kita: entri flight dengan **cockpit tanpa pesawat** dinilai vision 7/10; versi **chase dengan pesawat
  terlihat + HUD menyala** 8/10. Namun di papan tetap **6231/6258** — screenshot bagus tidak menyelamatkan game
  yang isinya tipis. **Isi dulu, baru gambar.**
- Juara kelas ini menang lewat **skala isi berangka** di judul: `36 story missions`, `5v5 plant-and-defuse`,
  `60 carnival brainrots, 8 rarities, 8 mutations`.

## 1b. Dua bentuk yang menang — pilih dari RULES, bukan kebiasaan

- **Contact sheet lengkap** (title + run dengan HUD + stage tersulit + end screen + replay strip) dipakai bila
  RULES menyebut title/run/end secara eksplisit (kelas flight/turkey).
- **Satu frame padat** dipakai bila RULES menilai "seberapa lengkap sistemnya terlihat". Juara satu bounty
  memuat dalam SATU tangkapan: misi + stage + progres, uang, wanted level, rank, loadout `15/120`, **daftar musuh
  berjarak dan berstatus** (`RAMMING 7m · FIRING 9m · ROADBLOCK 27m`), minimap, health/shield, dialog hint taktis,
  dan speedometer `126 KM/H` + gigi + radio. Yang menang adalah kepadatan informasi yang terbaca, bukan grafisnya.
- Jangan mengirim contact sheet ke bounty yang dinilai dari satu frame (atau sebaliknya): setiap panel tambahan
  mengecilkan panel lain dan juri hanya punya beberapa detik.

DNA kedua bentuk, plus pola "bukti progres berangka" (`$109M · +$6,39M/s · PRIZE BOOK 41/60`):
skill `business/makefun-game-dna`.

## 2. Skala isi: angka yang harus ada sebelum menulis judul

Pilih dan penuhi minimal tiga dari daftar ini — angka ini yang masuk judul:

| dimensi | minimum yang layak | contoh juara |
|---|---|---|
| misi/level | **≥ 8** (idealnya 20–36) | `36 story missions` |
| mode | ≥ 2 (mis. run + landing + low pass) | `5v5 plant-and-defuse` |
| variasi objek | ≥ 20 dengan kelas/rarity | `60 brainrots, 8 rarities` |
| senjata/alat | ≥ 5 dengan perilaku beda | — |
| peta/area | ≥ 3 area yang bisa dibedakan dari screenshot | — |
| kondisi gagal/menang | ≥ 2 tiap sisi (crash, stall, overspeed, hard landing) | — |

Jangan mengarang angka: setiap angka di judul harus bisa dihitung dari data game (array misi, array item).

## 3. Struktur repo yang dinilai

```
main.ts                 # Node 22, stdlib saja: salin game/ + screenshots/ ke /output, tulis dossier.json
LICENSE                 # OSI (MIT)
README.md               # 1 paragraf: apa yang dimainkan, kontrol, dan isi berangka
game/index.html         # satu halaman, tanpa CDN (three.js di-vendor atau WebGL tulisan sendiri)
game/src/*.js           # satu berkas satu tugas: mathx, terrain, flight, hud, shots, main
screenshots/1..4.jpg    # 3–4 gambar; CAP WAJIB DIBACA DARI RULES (pernah 262.144 B, pernah 512 KiB)
```

Aturan kode (dari gerbang juri): nama berkas & fungsi harus menyebut apa yang dilakukannya (outline kode
menampilkan deklarasi), `vendor/` tidak dihitung sebagai karyamu, dan entrypoint wajib punya baris authored.

## 4. Kontrol & rasa (yang membuat screenshot terlihat "game jadi")

- Kamera: **chase default** (pesawat/karakter terlihat), tombol `C` untuk cockpit, `V` untuk wing.
- HUD wajib: dua angka utama (kecepatan, ketinggian/jarak), satu tape arah, satu status mesin/tenaga,
  satu indikator vertikal (sink/velocity), dan satu baris misi.
- Umpan balik: pesan status besar (TOUCHDOWN / STALL / CRASH) + alasan gagal dalam 3–4 kata.
- Fisika sederhana tapi konsisten: gravitasi, stall saat pitch tinggi & lambat, overspeed saat menukik.
- Tanpa library eksternal, tanpa jaringan: satu-satunya sumber daya adalah berkas di repo.

## 5. Screenshot: tiga yang wajib, satu cadangan

1. **Cover**: chase view, target/landasan di depan, HUD menyala, terrain punya penanda (gunung, pantai, kota).
2. **Aksi**: satu momen khas (ring pass, touchdown dengan chip SOFT/FIRM/HARD, tembakan).
3. **Detail sistem**: panel misi/skor atau peta, sesuatu yang membuktikan isi berangka.
4. Cadangan: kondisi gagal (crash) dengan alasan.

**Replay strip = bukti "game utuh" dalam satu frame.** Di end screen, tempel 3 thumbnail hasil **menyalin canvas
saat kejadian** (lepas landas, near-miss, touchdown/caught) — bukan gambar ulang. Ini menunjukkan run yang benar-
benar terjadi tanpa perlu juri memainkan game, dan banyak pesaing hanya mengirim title screen.

Ukur sebelum kirim: pesawat/objek terlihat, tiap angka di HUD terbaca di skala 50%, tidak ada smear.

## 9. Checklist sebelum submit

- [ ] minimal 3 angka skala isi terpenuhi dan muncul di judul
- [ ] chase view default, objek terlihat di cover, HUD lengkap — dan cover memuat semua elemen kriteria #1
- [ ] contact sheet memuat title + run (HUD) + aksi/stage sulit + end screen: banyak pesaing hanya mengirim title
      screen, jadi kelengkapan sheet itu sendiri sudah menjadi pembeda
- [ ] 3–4 screenshot ≤512 KiB, isi berbeda, semuanya dari build terakhir
- [ ] kondisi menang & gagal punya pesan + alasan
- [ ] `flight_check`-style uji otomatis: kontrol, fisika, HUD, tanpa error konsol di 5 lebar layar
- [ ] repo bersih, commit == yang dikirim, dossier ter-build ulang

## Ketajaman visual game (skill `high-fidelity-rendering`)

- Screenshot game: render pada `devicePixelRatio 2` (supersampling saat render), lalu turunkan — bukan
  menajamkan PNG hasil tangkapan.
- HUD/teks: jangan unsharp agresif (huruf pecah); amt 0,6 maksimum untuk label <12 px.
- Ukur acutance sebelum/sesudah dan tulis angkanya di dossier; jangan klaim "lebih tajam" tanpa angka.

## Alur Kerja

1. **Baca RULES + papan juara** sebelum desain; catat 3 kriteria verbatim yang dinilai.
2. **Tentukan bentuk bukti** (contact sheet vs satu frame padat) menurut isi RULES (§1b).
3. **Skala isi dulu**: jumlah mission/stage/senjata/rarity → baru judul dan HUD.
4. **Bangun loop inti** (kontrol, fisika, menang/kalah) dalam satu scene; cek FPS di CPU.
5. **Ambil 3-4 screenshot dari build terakhir**: title, run+HUD, stage tersulit, end screen.
6. **Uji otomatis** kontrol/HUD/error konsol di 5 lebar layar; render `devicePixelRatio 2`.
7. **Susun dossier** dari angka + screenshot; cek tiap berkas ≤512 KiB; submit.

## Perintah

```bash
npm create vite@latest game -- --template vanilla-ts
cd game && npm i three && npm i -D playwright
npm run build && npx vite preview --port 4173 &
node scripts/shot.mjs        # 1600x900, deviceScaleFactor 2, beberapa state
python3 -c "from PIL import Image; im=Image.open('shot.png'); im.thumbnail((1280,720)); im.save('shot.jpg', quality=85)"
ls -l shots/; du -k shots/*
```

```js
// scripts/shot.mjs
import { chromium } from 'playwright';
const b = await chromium.launch();
const ctx = await b.newContext({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 2 });
const p = await ctx.newPage();
await p.goto('http://localhost:4173');
await p.keyboard.press('Space'); await p.waitForTimeout(400);
await p.screenshot({ path: 'shots/run.png' });
await b.close();
```

## Jebakan

- Screenshot diambil dari build lama atau hot-reload; selalu `npm run build` lalu preview.
- Empat gambar hampir identik = dihitung satu bukti; tiap gambar harus menunjukkan state berbeda.
- Judul tanpa angka skala isi (mission/stage/item) kalah dari yang berangka.
- Hanya mengirim title screen; juri butuh run dengan HUD dan end screen.
- HUD tanpa nilai dinamis (altitude/speed/score) terbaca sebagai mockup.
- Berkas >512 KiB ditolak; kompres dengan `thumbnail` + JPEG q85, cek `ls -l`.
- Klaim "60 missions" tanpa isi yang bisa dimainkan → skor jebol saat dimainkan.
- Cover tanpa objek utama di frame (mis. cockpit tanpa pesawat) turun nilai vision.

## Sumber

- https://make.fun
- https://threejs.org/docs/
- https://playwright.dev/docs/screenshots
- https://github.com/mrdoob/three.js

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/6-gate-jebakan.md` — 6. Gate & jebakan
- `references/8-manusia-bukan-koin-standar-3d-yang-diterim.md` — 8. Manusia, bukan koin: standar 3D yang diterima operator
