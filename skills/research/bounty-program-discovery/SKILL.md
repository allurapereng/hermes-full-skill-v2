---
name: bounty-program-discovery
description: "Use when finding fresh, free bounty programs and gates."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [bug-bounty, hackenproof, yeswehack, bugcrowd, triage, scoring]
metadata:
  hermes:
    category: research
---

# Sapuan program bug bounty fresh

## When to Use

- Operator minta rekomendasi program bug bounty baru ("masih fresh, belum banyak yang main") — sweep API program
  resmi, urutkan terbaru, saring menurut biaya submit + gerbang poin, laporkan jujur.
- Tanya balik "program apa yang bisa masuk dengan poin saya sekarang".
- Perlu mengecek apakah kolam "gratis & gerbang lolos" sudah habis dan pengungkit apa yang tersisa
  (naikkan poin / fee kecil / platform lain).
- Butuh bukti kelayakan pendaftaran mandiri (captcha, form SPA) sebelum menjanjikan "bisa dikerjakan".
- **Bukan untuk:** mengerjakan target/hunting itu sendiri (pakai `bb-methodology` / `bug-bounty`);
  menulis laporan temuan (pakai `report-writing`); riset CVE/0-day tanpa program; menilai kelayakan payout
  di platform marketplace non-bounty (pakai `hx-mk-*`).

## Aturan tetap penyaringan (preferensi operator, selalu berlaku)

1. **Biaya submit $0 dulu.** Operator tidak punya dana — program berbayar tetap ditampilkan tapi dengan label biaya;
   jangan menyarankan membayar.
2. **Gerbang ≤ poin operator saat ini** (pakai angka poin terakhir yang tercatat di memory/chat; bandingkan ke
   `min_reputation_points` tiap program).
3. **Usia ≤1 minggu ideal; ≤30 hari masih relevan.** Usia = sekarang − `start_date`.
4. **Proxy "belum banyak yang main": `paid_rewards` = $0** (belum ada yang dibayar di program itu) di HackenProof.
5. **Jangan memaksa rekomendasi.** Kalau NOL program memenuhi fresh + gratis + gerbang lolos, katakan NOL dengan
   angkanya, lalu tawarkan opsi (naikkan poin untuk membuka gerbang lebih tinggi / siapkan fee kecil / platform lain).
6. **Kolam "gratis & gerbang ≤ poin" HABIS = bukan jalan buntu, ganti pengungkit.** Setelah sweep mengembalikan 0,
   jangan menyapu ulang harga/gerbang yang sama; hitung selisih poin ke program berikutnya (mis. terkunci 120 → butuh
   +14 dari poin sekarang) dan pakai laporan SIAP yang gerbangnya sudah lolos untuk menaikkannya (1 Low +10,
   1 Medium +30, 1 High +50). Sebut di laporan: program terdekat + berapa poin yang kurang + laporan mana yang paling
   cepat mengisi selisih itu. Sebelum menjanjikan "bisa dikerjakan", cek juga **permukaan asetnya** dari VPS
   (satu `curl` beranda + satu path acak): target yang beranda 200 tapi path acak 503 = WAF aktif, jadi kelas publik
   akan mahal walau gerbangnya sudah terbuka.

## Sweep otomatis + gerbang kelayakan mandiri (WAJIB sebelum "bisa dikerjakan sendiri")

Mesin sweep permanen sudah ada — jangan menulis pembaca baru tiap sesi:
`/root/ladang-dana/panen_bounty.py` (hackenproof + yeswehack + bugcrowd + sherlock + cantina + 13 halaman vendor)
· PM2 **`ladang-bounty`** (`loop_bounty.sh`, putaran 6 jam) · antrean append-only `BOUNTY-ANTREAN.jsonl`
(dedup `platform+slug`) · notifikasi Telegram hanya untuk program baru bernilai ≥$1.000 (`BOUNTY-BARU.jsonl`) ·
saklar `BOUNTY-STOP`. Ukuran kolam acuan: ~467 program pada sweep pertama.

**Jangan menjanjikan "agen bisa daftar & submit sendiri" dari harga/gerbang program.** Gerbang itu milik
**platform**, bukan milik program: harga boleh $300k tapi pendaftarannya berkunci captcha. Uji dulu di halaman
pendaftaran, dan uji lewat **nama field di form**, bukan grep teks beranda:
`g-recaptcha-response-data[registration]` (reCAPTCHA), `cf-turnstile` (Turnstile), `arkose`, `hcaptcha`.
Hasil per platform disimpan di `BOUNTY-KELAYAKAN.json` (field `daftar`/`kirim`/`bukti`) dan itu yang dilaporkan ke
operator — bukan daftar program berharga tinggi yang belum tentu bisa dimasuki.

Resep pendaftaran mandiri, bukti login tanpa form SPA, dan batas yang tidak boleh diterobos:
`references/pendaftaran-dan-gerbang-platform.md`.

## Alur kerja

1. **Ambil snapshot** — jalankan sweep permanen atau curl API; catat `total_items` sebagai ukuran kolam.
2. **Saring** — `submission_cost == 0`, `min_reputation_points <= poin`, `start_date` dalam 30 hari, `paid_rewards == 0`.
3. **Buang yang sudah pernah digarap** — bandingkan `slug` dengan isi workspace (`ls targets/`); jangan sodorkan
   target lama.
4. **Cek leaderboard** — detail program memuat `hacker_ranks`; laporan pemain teratas sedikit (<10) = peluang lebih besar.
5. **Cek kelayakan pendaftaran** — captcha/field form; baca `BOUNTY-KELAYAKAN.json`.
6. **Cek permukaan aset** — satu curl beranda + satu path acak; WAF aktif = kelas publik mahal.
7. **Laporkan** — tabel per platform + blok pilihan A/B/C; jujur bila kosong.

## Perintah nyata

```bash
# snapshot permanen + antrean
ls -la /root/ladang-dana/BOUNTY-ANTREAN.jsonl /root/ladang-dana/BOUNTY-KELAYAKAN.json
pm2 list | grep ladang-bounty
tail -5 /root/ladang-dana/BOUNTY-BARU.jsonl | jq -r '[.platform,.slug,.max_bounty] | @tsv'

# HackenProof: per_page=100 wajib; mulai TANPA parameter page (page=1 selalu 500)
curl -s -A 'Mozilla/5.0' \
 'https://hackenproof.com/programs-api/programs?by_program_type=bug_bounty&by_status=live&per_page=100' \
 | jq '{total: .total_items, n: (.programs|length), next: .programs[0].next_page}'

# filter gratis + gerbang + usia
curl -s -A 'Mozilla/5.0' \
 'https://hackenproof.com/programs-api/programs?by_program_type=bug_bounty&by_status=live&per_page=100' \
 | jq -r '.programs[] | select((.submission_cost // 0) == 0 and .min_reputation_points <= 100) | [.start_date,.slug,.min_reputation_points,.max_bounty,.paid_rewards] | @tsv'

# YesWeHack (tanpa auth, 42 program/halaman)
curl -s -A 'Mozilla/5.0' 'https://api.yeswehack.com/programs?scope=all&page=1' \
 | jq '{n: (.programs|length), keys: (.programs[0]|keys)}'
```

## Format laporan ke operator

Tabel per platform, satu baris per program: `usia hari · fee · gerbang · max bounty · paid_rewards` + slug + satu
kalimat catatan (mis. repo masih privat / sudah pernah digarap). Tutup dengan blok pilihan langkah berhuruf
(A: kerjakan yang gratis sekarang / B: kumpulkan poin untuk buka gerbang / C: siapkan fee kecil) supaya operator cukup
balas satu huruf. Pernyataan jujur wajib bila kriteria ketat menghasilkan kosong.

## Jebakan

- **`&page=1` selalu HTTP 500** di HackenProof; mulai tanpa parameter `page`, lanjutkan dengan `next_page` dari respons.
- `per_page=200`/`limit` tidak bekerja — berhenti di 100; wajib `per_page=100`.
- 500 acak di halaman tengah: retry 3× (jeda 3/6/9 dtk), lalu lompati halaman itu; jangan `break`.
- Respons berupa dict berkunci `programs`, bukan list top-level; jangan iterasi mentah.
- `start_date` format `'%d %b %Y'` (mis. "19 Nov 2026"); parse sebelum hitung usia.
- `total_items` adalah sumber kebenaran ukuran kolam; bandingkan dengan jumlah baris terkumpul sebelum bilang "habis".
- Jangan pakai grep teks beranda untuk menyimpulkan "bisa daftar"; uji nama field form (captcha/arkose/hcaptcha).
- Jangan mengulang sweep dengan harga/gerbang yang sama saat hasil 0; ganti pengungkit (poin/fee/platform).
- Jangan menjanjikan kelayakan submit tanpa cek `BOUNTY-KELAYAKAN.json` dan permukaan aset.

## Verifikasi

- `BOUNTY-ANTREAN.jsonl` bertambah dan tidak ada duplikat `platform+slug`; `total_items` cocok dengan hitungan.
- Program yang dilaporkan lolos filter (biaya 0, gerbang ≤ poin, usia ≤30 hari) — cek satu per satu dengan `jq`.
- `BOUNTY-KELAYAKAN.json` memuat field `daftar`/`kirim`/`bukti` untuk platform yang direkomendasikan.
- Uji satu kasus salah: slug yang sudah ada di `targets/` harus dibuang dari laporan.
- Klaim selesai hanya setelah keluaran alat diperiksa.

## Sumber

- https://hackenproof.com/programs
- https://docs.hackenproof.com/dashboard/mcp-server/available-tools
- https://yeswehack.com/programs
- https://www.bugcrowd.com/bug-bounty-list/

## Detail references

- `references/prosedur-sweep.md` — Prosedur sweep
- `references/pendaftaran-dan-gerbang-platform.md` — Pendaftaran & gerbang platform
