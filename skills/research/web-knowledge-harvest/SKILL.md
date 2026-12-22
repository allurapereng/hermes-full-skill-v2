---
name: web-knowledge-harvest
description: 'Use when turning advisories or papers into skill rules.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: research
---

# Web Knowledge Harvest

Menemukan pengetahuan **baru** (CVE, advisory, paper, PoC, teknik), menyaringnya,
dan mengubahnya menjadi aturan kerja — dengan satu gerbang yang tidak boleh
dilanggar: **ide hanya menjadi baris skill bila bisa diuji hari ini.**
Yang tidak bisa diuji masuk daftar tunggu, bukan masuk skill.

## When to Use

- Bos ku bilang "cari ilmu baru" / "sekolah harus naik versi".
- Perlu memutuskan apakah sebuah CVE/advisory/paper layak jadi aturan kerja.
- Sumber lama mulai mati (feed 404/500) dan perlu peta sumber terbaru.
- Ada hasil panen menumpuk dan harus didistilasi tanpa mengulang barang lama.
- Bukan untuk: berita harian (pakai `newsroom-desk`), pemantauan blog
  berkelanjutan dengan watermark (pakai `blogwatcher`), atau riset multi-sumber
  bertanda kutip untuk satu topik (pakai `deep-research`).

## 1. Urutan kerja (jangan dibalik)

```
panen (banyak, murah) → saring (skor + artefak) → uji hari ini (perintah nyata)
   → tulis aturan (rule + why + how to test) → baru tempel ke SKILL.md
```

Kalau langkah "uji hari ini" dilewati, yang masuk skill adalah **harapan**, dan
harapan itu akan dipakai untuk menilai pekerjaan nyata. Itu cara tercepat
membuat sekolah yang menghasilkan aturan salah.

## 4. Dedup: hash, bukan ingatan

`harvest.py` menyimpan `sha256(judul|url)[:16]` di `~/.hermes/state/harvest-seen.json`.
Tanpa itu, 40 item KEV yang sama akan muncul setiap hari dan menenggelamkan yang
baru. Aturan: dedup **sebelum** penilaian, bukan sesudah.

## 6. Prosedur

1. `harvest.py --uji` → catat sumber mana yang hidup (jangan lanjut dengan feed mati).
2. `harvest.py --sumber ... --sejak 14 --out baru.jsonl` (dedup otomatis).
3. `promote.py --masuk baru.jsonl --keluar usul.md` → 3 ember: SIAP / PERLU UJI / DIBUANG.
4. Untuk tiap item SIAP: **jalankan** perintah ujinya (lab/VPS). Yang gagal
   dijalankan turun ke PERLU UJI.
5. Tulis aturan 3 baris; tempel ke SKILL.md yang tepat (bukan membuat skill baru
   untuk satu CVE).
6. Catat di laporan: berapa dipanen, berapa siap, berapa diuji, berapa jadi aturan.

## 7. Gerbang keras

- [ ] Tidak ada aturan baru yang masuk skill tanpa baris "Uji:" yang benar-benar dijalankan.
- [ ] Setiap sumber yang gagal dicatat dengan alasannya (bukan disembunyikan).
- [ ] Dedup berjalan (state file bertambah) — item lama tidak muncul lagi.
- [ ] Aturan ditulis di skill yang sudah ada; skill baru hanya untuk domain baru.
- [ ] Satu aturan = satu tindakan (jangan gabung 3 pelajaran dalam satu baris).
- [ ] Aturan baru **ikut terpakai di pekerjaan berikutnya di kelas itu**: berkas alat/prompt ikut berubah, dan ada
      satu eksekusi nyata yang memakainya. Riset yang berhenti di laporan = riset gagal, walau laporannya bagus.

## Perintah

```bash
S=~/.hermes/skills/research/web-knowledge-harvest/scripts
python3 $S/harvest.py --uji
python3 $S/harvest.py --sumber arxiv,kev,oss-sec --sejak 14 --maks 20 --out baru.jsonl
python3 $S/harvest.py --osv lodash:npm
python3 $S/promote.py --masuk baru.jsonl --keluar usul.md --maks 5
python3 $S/harvest.py --json --baru | head -40
```

## Jebakan

- Redirect tidak diikuti → arXiv `http://` 301, blogspot 302, ToB 301; tiga sumber
  sehat dilaporkan "0 item". Ikuti redirect sebelum menyebut feed mati.
- UA default diblokir → CISA `curl` tanpa UA = 403, dengan UA Chrome = 200.
- Cookie/sesi → Exploit-DB membalas 500 pada permintaan pertama lalu memberi
  cookie; butuh cookie jar.
- Throttle menyamar sebagai error → Exploit-DB membalas `{"message": "Server Error"}`
  (33 byte) saat dibatasi, bukan server rusak. Jeda 4–5 detik; setelah ~6
  permintaan cepat batasnya menetap beberapa menit. Jangan ganti UA/IP.
- HTTP 429 → tunggu 60–90 detik lalu lanjut dari item yang sudah selesai; jangan
  mengulang panen dari nol.

## Verifikasi

- Jalankan `scripts/harvest.py --uji` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus stabil (state dedup bertambah, bukan item yang sama).
- Uji satu kasus sah dan satu kasus salah: `--osv lodash:npm` harus mengembalikan
  data; paket fiktif harus kosong/berbeda status, bukan sukses palsu.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://github.com/advisories
- https://api.github.com/advisories
- https://osv.dev
- https://info.arxiv.org/help/api/user-manual.html

## Referensi

- `references/sources-2026.md` — perintah persis per sumber, status terukur,
  dan catatan throttle/redirect.
- `references/distillation.md` — template aturan 3 baris + tiga contoh nyata
  (CVE Struts, advisory GHSA, paper arXiv) dan cara menguji masing-masing.
- `newsroom-desk` — bila yang dicari berita harian, bukan pengetahuan teknis.
- `blogwatcher` — pemantauan blog berkelanjutan dengan watermark.

## Detail references
- `references/6b-mengadopsi-repo-sumber-pihak-ketiga-menja.md` — 6b. Mengadopsi repo/sumber pihak ketiga menjadi skill
- `references/2-sumber-yang-hidup-dari-vps-ini-diukur-2026.md` — 2. Sumber yang hidup dari VPS ini (diukur 2026-11-30)

## Rujukan lanjutan

- `references/7b-korelasi-di-data-juara-data-lapangan-buka.md`
- `references/3-empat-jebakan-yang-membuat-sumber-sehat-ta.md`
- `references/5-distilasi-rule-why-how-to-test.md`
- `references/8-jebakan-gejala-sebab-perbaikan.md`
