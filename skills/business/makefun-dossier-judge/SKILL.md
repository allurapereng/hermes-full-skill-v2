---
name: makefun-dossier-judge
description: "Use when a make.fun judge reads your dossier only."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [makefun, bounty, dossier, judge, screenshots, sourcing]
triggers:
  - "bounty make.fun tipe game/situs/dashboard"
  - "jurinya tidak menjalankan kode, hanya baca dossier.json"
  - "skor entry make.fun rendah padahal fitur lengkap"
dependencies: [buildDossier kit, /root/makefun/riset-juara-2bln]
metadata:
  hermes:
    category: business
---

# Juri membaca dossier, bukan kode

Untuk bounty make.fun kelas **game, situs, atau dashboard/program**, juri adalah model AI
yang membandingkan dua entri sekaligus. Ia tidak menjalankan game; ia membaca **judge view**
dari `dossier.json`: satu *contact sheet* screenshot + outline sumber (path, ukuran,
deklarasi). Karena itu yang dinilai adalah **apa yang terlihat dan terdeklarasi**, bukan
seluruh isi repo.

## When to use

- Bounty make.fun bertipe game/situs/dashboard/program yang jurinya membaca dossier.
- User mau submit/merawat entri make.fun dan bertanya "apa yang harus difoto / ditulis?".
- Skor entri rendah padahal fitur lengkap → audit dossier dan contact sheet.
- Perlu memilih metrik screenshot yang terukur sebelum submit.

**Bukan untuk:** bounty gambar langsung (news-image, sticker, poster) — pakai
`creative/news-image-dna` atau `business/makefun-visual-dna`; menulis aturan bounty
(pakai `business/makefun-rules-gate`); klaim kemenangan tanpa data.

## Apa yang benar-benar dinilai (resolusi 2026-12)

- **Format penilaian:** dua entri per panggilan, tiap entri = contact sheet screenshot +
  outline teks (path, ukuran, deklarasi). Juri memilih yang lebih baik dengan margin 1–5;
  setiap pasangan dinilai dalam dua urutan. Peringkat akhir memakai win rate (estimasi
  Bradley–Terry), bukan skor absolut.
- **Harness:** `program/v1` di sandbox tanpa jaringan; `main.ts` menulis `game/` atau `app/`,
  `screenshots/`, dan `dossier.json` ke `/output`. Entri dijalankan **dua kali** dan kedua
  run harus menulis byte yang sama.
- **Gate game (contoh `best-game-01`):** `game/` ≤993 berkas+direktori dan ≤48 MiB; path
  ≤1.000 byte UTF-8; referensi hanya `data:` URI atau berkas di dalam `game/`; **3–4
  screenshot**, masing-masing ≤256 KiB dan **1280×480**; `dossier.json` ≤1,5 MiB.
- **Gate situs (contoh household budget):** `app/` ≤993 berkas+direktori dan ≤16 MiB;
  `app/index.html` ≤1 MiB; 3–4 PNG/JPEG; semua script/CSS/font/media lokal atau `data:`;
  tidak boleh ada origin jaringan.
- **Aturan umum:** 5 submission/hari dan 10 total; transkrip sesi agen wajib; repo publik
  satu commit; `main.ts` (Node 22) untuk game.

## Hard gate (internal, dari riset juara)

1. Screenshot memenuhi gate resmi di atas (jumlah, ukuran, dimensi).
2. Tiga bukti (bekerja / padat / audit) masing-masing terlihat di minimal satu screenshot.
3. `dossier.json` dibangun oleh `buildDossier` kit — jangan disunting tangan; isi salah =
   dossier rusak.
4. Tidak ada rujukan jaringan di `game/`/`app/`; semua referensi lokal atau `data:`.
5. Target internal (bukan gate resmi; dari `riset-juara-2bln`): `palet_nyata_24px` ≥2.500
   (game) / ≥900 (situs), `top10_pct` ≤12% (game) / ≤50% (situs).

## Benchmark juara vs peringkat bawah (n=40 game · n=4 situs)

| fitur | game juara | game bawah | situs juara | situs bawah |
|---|---|---|---|---|
| palet ≥24px | **3.068** | 2.033 | **1.304** | 667 |
| top10 area % | **8,2** | 22,4 | **42,2** | 71,4 |
| kepadatan tepi % | **31,0** | 24,4 | **22,7** | 11,2 |
| gelap % | **40,0** | 33,9 | 14,2 | 1,0 |
| kontras (std) | **68,4** | 55,8 | **75,1** | 56,2 |
| kanvas | 1024×640 | — | 1024×640 | — |

Arti praktis: screenshot juara lebih "penuh" (banyak elemen kecil), tidak didominasi satu
blok warna. Screenshot situs yang 70% satu warna adalah halaman kosong di mata juri.

## Langkah kerja

1. **Ambil gate resmi slug.** `curl -s "https://make.fun/api/competitions/<slug>" | jq
   '.resolution.criteria[]'`; baca Gate/Harness/Judge. Jangan mengandalkan ingatan.
2. **Bangun lewat harness.** Jalankan `main.ts` dengan kit; hasilkan `game|app`,
   `screenshots/`, dan `dossier.json` via `buildDossier`; pastikan dua run identik (sha256).
3. **Susun 3 bukti di layar pertama.** Fitur yang dinilai harus terfoto: bekerja, padat,
   audit. Satu fitur yang tak terfoto = tidak ada di mata juri.
4. **Ukur screenshot.** Hitung palet/top10/tepi/kontras dan bandingkan dengan median kelas;
   perbaiki blok hero kosong atau kartu raksasa sebelum submit.
5. **Periksa anggaran gate.** Jumlah berkas, byte, dimensi screenshot, ukuran dossier,
   referensi jaringan. Lewat batas = gate gagal, bukan sekadar nilai turun.
6. **Submit dan catat bukti.** Simpan slug, id entri, skor, peringkat; jangan mengubah
   dossier setelah submit tanpa rebuild.

## Contoh

```bash
# 1) gate resmi
curl -s --noproxy '*' "https://make.fun/api/competitions/best-game-01" \
  | jq -r '.resolution.criteria[] | select(startswith("Gate:") or startswith("Judge:"))'

# 2) bangun dossier lewat kit (jangan edit JSON manual)
node main.ts            # menulis /output/game, /output/screenshots, /output/dossier.json

# 3) ukur screenshot
python3 - <<'PY'
import sys, json; sys.path.insert(0, '/root/makefun/riset-juara-2bln'); import bedah_ukur as B
for p in sys.argv[1:]: print(p, json.dumps(B.ukur(p)))
PY screenshots/*.png
```

## Edge case

- **Kode lengkap, skor ~0,5 (imbang):** fitur tidak terfoto. Pindahkan ke layar pertama dan
  jadikan salah satu dari tiga bukti.
- **Halaman "bersih dan lapang":** juri menilai kosong. Isi dengan data nyata; target
  `top10` ≤12% (game), tepi ≥28%.
- **Satu blok warna dominan (hero kosong/kartu raksasa):** pecah menjadi grid elemen kecil;
  ukur `top10_pct` sebelum kirim.
- **Menambah 20 berkas sumber agar "terlihat serius":** outline hanya memuat path+size+
  deklarasi; plafon 400 berkas/4 MiB (gate versi lama) atau 993 berkas/48 MiB (game 2026-12).
  Lewat plafon = gagal; tidak ada nilai tambah.
- **Screenshot >256 KiB / bukan 1280×480:** gate menolak sebelum juri melihat. Kompres ulang,
  jangan menurunkan jumlah bukti.
- **Dossier disunting tangan:** `buildDossier` tidak memvalidasi semantik; `dossier.json`
  rusak membuat entri dinilai sebagai dossier rusak.
- **Dua run berbeda byte:** harness menolak; cari sumber non-determinisme (timestamp, random,
  urutan direktori) sebelum submit.
- **Bounty situs vs game:** batas `game/` 48 MiB vs `app/` 16 MiB dan `index.html` ≤1 MiB;
  jangan memakai angka game untuk situs.

## Guardrail

- Jangan memalsukan screenshot, metrik, atau bukti; semua angka harus dari file nyata.
- Jangan menyunting `dossier.json` hasil kit atau mengakali gate dengan referensi jaringan.
- Jangan mengklaim peringkat/skor sebelum membaca hasil resmi; kutip id entri dan angka.
- Jangan submit berkali-kali untuk "coba-coba"; kuota 5/hari, 10 total.
- Hormati lisensi dan keaslian: jangan menyalin game komersial.

## Kriteria selesai

- [ ] Gate resmi slug sudah dibaca dan semua batasnya terpenuhi.
- [ ] Tiga bukti terlihat di screenshot; contact sheet terbaca.
- [ ] Dossier dibangun kit, ukuran dan jumlah berkas dalam batas.
- [ ] Dua run identik (sha256) dan diverifikasi.
- [ ] Ada catatan slug, id, skor/peringkat setelah submit.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Rujukan lanjutan

- `references/prosedur-bernomor.md`
- `references/mekanisme-dikutip-apa-adanya-dari-resolution.md`
- `references/tiga-perintah.md`

## Sumber

- https://make.fun/how-it-works — dibuka 2026-12-21
- https://make.fun/api/competitions/best-game-01 — dibuka 2026-12-21 (`resolution.criteria`)
- https://make.fun/api/competitions/best-household-budget-site-20261126-1457 — dibuka 2026-12-21
- /root/makefun/riset-juara-2bln/data/POLA-JUARA.md §2, §3, §6, §7 (data lokal)
