---
name: online-game-build
description: 'Use when building a playable browser game in one session.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

# Online Game Build

Membuat game browser yang **bisa dimainkan** dan **bisa dibuktikan** dalam satu
sesi: loop waktu tetap, input keyboard + mouse, RNG ber-seed, kamera & tumbukan
yang benar, HUD terbaca di 1280×720 dan 390 px, lalu 3–4 tangkapan layar di bawah
262.144 B per berkas. Aturan platform (gate berkas, transkrip, skor) ada di
`makefun-rules-gate`; pola visual juara ada di `makefun-game-dna`; skill ini
soal mesin dan buktinya.

## When to Use

- Bos ku minta "buat game" (bounty make.fun, halaman sendiri, demo panel).
- Game sudah ada tapi: karakter menembus dinding, gerak tergantung fps, atau
  tangkapan layar kosong/statis.
- Perlu membuktikan ke juri bahwa yang dikirim benar-benar game (mulai → main → akhir).
- Perlu menambah layar judul, kondisi menang/kalah, atau HUD yang terbaca di HP.
- Bukan untuk: halaman marketing statis tanpa simulasi, atau urusan gate
  pengiriman/berkas make.fun (pakai `makefun-rules-gate`); pola visual juara ada
  di `makefun-game-dna`; game 3D di luar three.js punya jalurnya sendiri
  (`threejs-web3d-arsenal`).

## 0. Angka platform yang mengikat (kit make.fun, terverifikasi)

| Hal | Batas |
|---|---|
| Berkas di `game/` | ≤ 993 berkas+direktori, ≤ 48 MiB, path ≤ 1.000 byte |
| `game/index.html` | ≤ 1 MiB, `game/` hanya berkas biasa (tanpa symlink) |
| Tangkapan layar | **3 atau 4**, PNG/JPEG, **≤ 262.144 B** per berkas, yang pertama menurut nama = sampul |
| Program | `main.ts` Node 22, stdlib saja, **dua kali jalan harus byte-identik**, 10 detik, 1 CPU, 1 GB |
| Dossier | teks sumber ≤ 163.840 B (contoh entri kita: 115.500 B di dossier 990.604 B) |

## Alur kerja

1. Tulis loop waktu tetap + input + RNG ber-seed (bagian 1–3 reference) **sebelum** seni.
2. Buat satu level/ronde bisa diselesaikan; pastikan "menang" dan "kalah" keduanya
   mungkin (juri membaca keduanya).
3. Pindahkan HUD ke HTML di atas kanvas (bagian 5).
4. `game_smoke.py <dir> --frames 4 --ketat` → perbaiki sampai LULUS.
5. Cek versi HP: `--lebar 390 --tinggi 844`; pastikan HUD masih terbaca.
6. Determinisme: jalankan smoke dua kali, bandingkan hash shot-2/shot-4.
7. Simpan 3–4 tangkapan + keluaran smoke di laporan; sebut byte tiap berkas.

## Perintah

```bash
S=~/.hermes/skills/creative/online-game-build/scripts
python3 $S/game_smoke.py /root/makefun/repo-gelanggang/out/game --outdir shots --ketat
python3 $S/game_smoke.py dist --lebar 390 --tinggi 844 --frames 3 --outdir shots-hp
grep -rnE 'Math\.random|Date\.now' game/ --include=*.js | grep -v vendor
python3 $S/game_smoke.py dist --json | python3 -c "import json,sys; d=json.load(sys.stdin); print([round(s['byte']/1024,1) for s in d['jepretan']])"
```

## Gerbang keras

- [ ] `game_smoke.py --ketat` keluar 0: ada kanvas, terisi, sim berjalan, 0 galat, fps ≥ 20.
- [ ] Semua tangkapan ≤ 262.144 B (dan 3–4 berkas, bukan 1, bukan 6).
- [ ] Tidak ada `Math.random`/`Date.now` di jalur simulasi (grep).
- [ ] Dua kali jalan menghasilkan hash piksel yang sama untuk frame ke-2 dan ke-4.
- [ ] HUD terbaca di 1440 dan 390 px (tangkap keduanya, lihat sendiri).
- [ ] `index.html` ≤ 1 MiB, tidak ada aset dari CDN, tidak ada `fetch` ke luar.

## Jebakan

- Karakter menembus dinding saat fps turun → posisi diubah di handler input atau
  `dt` variabel; pakai akumulator + gerak di `simulasi(TICK)`, maks 5 langkah/frame.
- Tangkapan layar kosong/hitam → kanvas belum digambar atau Chrome headless tidak
  menyajikan frame WebGL. Ambil ulang lewat `/root/hermes3d/cdp_shot.py` sebelum
  menyalahkan kode; `chrome --screenshot` tidak selalu menyajikan frame WebGL.
- Semua tangkapan > 262.144 B → PNG 24-bit 1280×720 = 480–517 KB; konversi
  terindeks 192 warna (142/104 KB, PSNR 31–33 dB).
- HUD tak terbaca di HP → jangan gambar di dalam kanvas yang menyusut; pakai HUD
  HTML `clamp(14px,2.6vw,22px)`.
- Space menggulir halaman → `preventDefault()` pada keydown Space/panah.
- Dua kali jalan beda byte padahal kelihatan sama → urutan `Object.keys`/waktu
  nyata; pakai array, seed tetap, tanpa `Date`.
- Smoke lulus tapi juri bilang bukan game → tidak ada keadaan mulai/akhir; tambah
  layar judul + baris hasil.
- Halaman memuat penanda gagal dan jam diam di 00:00 padahal entrypoint lebih
  besar → build mati di tengah; simpan salinan terverifikasi sebelum rebuild,
  pulihkan bila `chrome --headless --dump-dom | grep -c 'FAILED TO LOAD'` ≠ 0.
- Tangkapan menampilkan aplikasi lain → `python3 -m http.server` lama di port
  yang sama; pilih port baru dan buktikan `curl -s http://127.0.0.1:$PORT/index.html | grep -c "<penanda>"` ≥ 1.
- File game > 993 entri → `node_modules`/aset mentah ikut; vendor sebagai satu `*.min.js`.

## Verifikasi

- Jalankan `scripts/game_smoke.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
  Uji negatif: folder tanpa kanvas harus melaporkan `"pelanggaran": ["tidak ada <canvas>"]`
  di keluaran `--json` (terukur pada `/root/makefun`), bukan lolos diam-diam.
- Jalankan ulang perintah kunci 2×; hash shot-2/shot-4 harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://developer.mozilla.org/en-US/docs/Web/API/Window/requestAnimationFrame
- https://threejs.org/docs/
- https://github.com/mrdoob/three.js
- https://github.com/majidmanzarpour/threejs-game-skills

## Detail references
- `references/11-jebakan-gejala-sebab-perbaikan.md` — 11. Jebakan (gejala → sebab → perbaikan)
- `references/8-bila-bos-bilang-kuno-naik-ke-3d-three-js.md` — 8. Bila bos bilang "kuno": naik ke 3D three.js
- `references/6-tangkapan-layar-3-4-di-bawah-262-144-b.md` — 6. Tangkapan layar: 3–4, di bawah 262.144 B
- `references/12-sumber-upstream-terverifikasi-12-repo-kil.md` — 12. Sumber upstream terverifikasi (12 REPO KILLER)
- `references/13-alur-kerja-yang-diminta-bos-ku-visual-gam.md` — 13. Alur kerja yang diminta bos ku (visual & game bounty)

## Rujukan lanjutan

- `references/referensi.md`
- `references/5-hud-terbaca-di-1280-720-dan-390-px.md`
- `references/1-loop-waktu-tetap-jangan-pakai-delta-variab.md`
- `references/7-checklist-ini-game-bukan-gambar.md`
- `references/4-tumbukan-kamera.md`
- `references/3-determinisme-tidak-ada-math-random-date-di.md`
- `references/2-input-keyboard-dan-mouse.md`
