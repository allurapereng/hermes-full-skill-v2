# Bounty game 2D / runner / escape (mis. `turkey-run-game-01`)

Kelas ini memakai kanvas 2D + canvas/DOM, bukan three.js. Hukum §1–§7 SKILL.md tetap berlaku; yang berbeda
adalah kriteria juri dan bentuk pembeda yang terbukti.

## Kriteria juri (verbatim, urut — yang lebih awal menentukan)

1. **Game lengkap yang tampak di screenshot**: pemain adalah tokoh yang melarikan diri (mis. turkey menghindari
   jadi hidangan Thanksgiving), **dikejar pengejar**, menghindari bahaya khas tema (oven, pisau ukir), dengan
   **title screen**, **run dengan HUD (score/distance/lives)**, dan **end screen caught ATAU escaped + restart**.
   Bukan game playable = kalah dari yang playable.
2. **Fun & depth**: pilihan yang butuh skill (dodge, jump, hide, outrun), pengejar yang **mengejar, mencari, dan
   menyudutkan**, bahaya & stage yang makin sulit (mis. farmyard → kitchen), alasan main lagi.
3. **Feel & polish**: kontrol responsif, umpan balik jelas saat terlihat/kena/tertangkap/lolos, **suara**, menu,
   tuning yang membuat lolos tipis terasa adil.
4. **Look & originality**: seni tema sendiri (tokoh, pengejar, latar), palet koheren, comic timing, adegan terbaca
   sekali lihat. Menyalin nama/karakter/art/musik game komersial = kalah.
5. **Structure**: sumber dipecah per file satu tugas, nama file/fungsi menjelaskan isinya (outline kode dibaca juri).

## Pembeda yang terbukti (dari artefak pesaing vs entri kita)

- Pesaing yang kubuka contact sheet-nya mengirim **hanya title screen** — tidak ada HUD run, tidak ada end screen,
  bahaya tema tidak terlihat. Jadi **kelengkapan sheet itu sendiri** sudah menang di kriteria #1 sebelum isi dinilai.
- Sheet minimum yang menang: `1-title` · `2-run` (HUD hidup: jarak/skor/nyawa/stamina + indikator "SPOTTED") ·
  `3-stage tersulit` (bahaya tema aktif: oven menyala, pisau berayun, slide di bawahnya) · `4-end` (skor, rekor,
  tombol restart; bila bisa, jepretan ending kedua di dalamnya).
- Pengejar tiga state jauh lebih kuat daripada pengejar yang mengekor: **chase** (melihat) → **search** (titik
  terakhir terlihat) → **corner** (memotong jalur di depan, mis. menancapkan garpu setinggi dada sehingga satu-
  satunya jalan adalah slide, yang membuatnya terhuyung dan memberi bonus). Satu pilihan skill harus punya jawaban
  yang bisa dibaca dari layar.
- Tiga stage dengan **geometri hindaran berbeda per kelas bahaya** (lompat vs slide) dan generator yang menjaga
  jarak antar-kelas (mis. ≥500 px, slide→slide ≥560) supaya run bisa tuntut tanpa hit — tuning adil = kriteria #3.
- Suara dibuat **di kode** (WebAudio): langkah, lompat, kena, tertangkap, lolos, musik menu. Tanpa file jaringan.

## Struktur yang dinilai outline

`game/src/` satu tugas per file: `main.js`, `loop.js`, `player.js`, `farmer.js`, `stage.js`, `hazards.js`,
`hud.js`, `audio.js`, `screens.js`, `art.js`. Nama fungsi menyebut perilakunya (`cornerPose`, `slideUnder`,
`spawnHazardBand`), karena juri hanya melihat deklarasi.

## Gate & bukti

- Screenshot 3–4, tiap **≤256 KiB**, long side ≤1280, short side ≥480 — batas ini milik bounty situs/game kecil;
  selalu baca `competition.yaml` karena game lain memakai ≤512 KiB/1440.
- `game/` ≤993 entri & ≤48 MiB, `index.html` ≤1 MiB, tanpa referensi jaringan (`data:`/berkas lokal saja),
  `dossier.json` dibangun `buildDossier` dan **byte-identik** dua kali.
- Bukti playable = **autoplayer headless**, bukan klaim: `tools/playtest.py` (Playwright + Chrome
  `/opt/google/chrome/chrome`) memutar sampai end screen dan mencetak jarak/skor/stage/`pageerror`
  (contoh lulus: "ESCAPED 1.072 m · 3 stage · skor 6.715 · 0 page error"). Mekanik khusus diuji terpisah dan
  angkanya dicetak (mis. `slipCount 1`, `stagger`, bonus +300).
- `tools/selfcheck.py` sebelum submit: format/dimensi/ukuran tiap screenshot, dossier byte-identik, jumlah entri
  dan total byte `game/`, tidak ada `http` di `game/src`. Laporan memakai barisnya (`all checks passed`).
- Node di VPS ini sering exit 134 setelah menulis hasil — verifikasi dari berkas, bukan exit code.
- Setelah screenshot diganti, **build ulang** entrypoint supaya dossier memuat gambar baru; lalu bundle SEMUA sesi
  repo, kit level terbaru, dan `--commit` sha 40 karakter penuh.
