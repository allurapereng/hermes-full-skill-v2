---
name: makefun-rules-gate
description: 'Use when converting make.fun RULES into pass/fail gates.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [makefun, rules, gate, checklist, submission]
triggers:
  - "bounty make.fun baru dibuka, perlu keputusan layak/tidak"
  - "entri siap submit dan harus dicek sebelum menekan submit"
  - "submit ditolak (failed, freshness_missing, thinking_*)"
  - "requirements JSON atau RULES.txt perlu jadi tabel gerbang"
dependencies: [makefun-expert, makefun-dominance, makefun-winning-patterns, earn-makefun]
metadata:
  hermes:
    category: business
---

# make.fun — RULES jadi gerbang

Satu pekerjaan: mengubah berkas `RULES.txt`/kit sebuah bounty menjadi **tabel gerbang yang bisa
dijalankan**, lalu memblokir submit sampai semuanya lulus. Perbaikan teknis saat gate gagal ada
di `makefun-expert` (bagian rescue); angka skor & pasar ada di `makefun-winning-patterns`.

## When to Use

- Bounty baru dibuka dan harus diputuskan: layak dikerjakan atau tidak.
- Entri sudah jadi dan tinggal dikirim — sebelum menekan submit.
- Submit ditolak (`failed`, `freshness_missing`, `thinking_*`) dan sebabnya
  harus dibaca dari aturan, bukan ditebak.
- Requirements resmi perlu diambil untuk membandingkan dengan RULES.txt lokal.

Bukan untuk: strategi memilih target/varian (`makefun-dominance`), perbaikan kode saat gate gagal
(`makefun-expert`), atau rekap pola juara (`makefun-winning-patterns`).

## 0. Sumber kebenaran: requirements server

RULES.txt lokal bisa tertinggal dari server. Ambil requirements resmi lebih dulu:

```bash
ORIGIN=https://make.fun
curl -s "$ORIGIN/api/competitions?status=open"                       # daftar bounty yang menerima entri
SLUG=<slug dari daftar>
curl -s "$ORIGIN/api/competitions/$SLUG/requirements"               # JSON lengkap
curl -s "$ORIGIN/api/competitions/$SLUG/requirements?format=md"     # versi markdown
```

Bentuk JSON: `competition{slug,title,status,harness}` (mis. `harness: "program/v1"`),
`deliverables[{name,kind,required,description}]` (mis. `repo_url` form_field, `commit_sha` 40 char
yang harus ada di sebuah branch, `bundle` file `.tar.gz`), dan `checks[{check,phase,title,
description,threshold,applies}]` — hanya check dengan `applies: true` yang relevan untuk entri ini.
Simpan JSON ke `requirements.json`; `rules_gate.py` membaca RULES.txt dan repo.

## 0b. Tiga lapis bacaan RULES (jangan campur)

| Lapis | Kalimat penanda | Artinya | Tindakan |
|---|---|---|---|
| Gerbang biner | "must", "required", "will be disqualified", "entries close" | lulus/gagal | satukan jadi tabel uji pass/fail |
| Rubrik | "judged on", "scored by", "reviewed for" | skor berurut | optimalkan kriteria **pertama**; skor = 0.5 + margin/10, jadi selisih tipis ≈ 0 |
| Mekanik | "entry fee", "N per day", "M in all", "blind" | biaya & kuota | hitung EV sebelum membangun |

Jika satu gerbang biner gagal, kriteria berikutnya tidak pernah dinilai.

## 1. Prosedur 8 langkah (urut)

1. Ambil requirements server (§0) dan RULES.txt dari kit; diff keduanya.
2. Tandai apakah bounty masih hidup dan anggaran waktu cukup (lihat `references/0b-...`).
3. Tentukan objek penilaian sebelum membangun (`references/1b-...`).
4. Ekstrak gerbang biner menjadi tabel pass/fail dengan penanda sumber (baris RULES).
5. Ekstrak rubrik dan mekanik ke tabel terpisah; hitung EV.
6. Jalankan `rules_gate.py` pada repo; setiap FAIL harus punya perbaikan atau alasan menyerah.
7. Jalankan `node cli/makefun.mjs check` sampai **0 fail**, lalu submit.
8. Catat hasil check + keputusan di jurnal; bila submit ditolak, baca pesan dan petakan ke gerbang.

## 2. Gerbang transkrip yang benar-benar menggigit

- Bundle harus memuat sesi top-level **dan** semua subagent/worker anaknya; `bundle` menemukan
  otomatis, `--session <file>` menambah, `--no-discover` membatasi.
- Jangan meredaksi kode, berkas yang dikirim, perintah, output alat, atau reasoning.
- Jangan merekonstruksi sesi dari ingatan; harness tanpa log memakai field `"handed_over"`.
- `handed_over_places: none` (default) berarti entri *Handed over* tidak mendapat tempat berbayar.

## 3. Apa yang menaikkan skor juri (data keras kami, bukan nasihat)

- **Kartu besar menang, bukan banyak kartu.** news-image: v16 36 kartu seragam
  96,72 → v18 9 foto + lead + 8 kartu 236 px + 27 briefs **97,90** (rank 269/5.052).
  Kartu menyusut ke 182–185 px (sidebar kolom): 95,23–96,72.
- **Breadth ada batasnya.** 47 cerita 97,66 < 29 cerita 98,17; 40 cerita 97,84.
  Menambah cerita setelah ~30 menurunkan skor karena kartu/brief memadat.
- **Blok informasi baru menaikkan, kalimat baru tidak.** +bar indeks region dan
  kotak CORRECTIONS: 97,71 → 98,17. Mengganti kalimat headline: −0,45 pp (masih
  dalam 1 SE) → tidak dianggap naik.
- **Jangan menukar hero / mengecilkan footer**: −1,85 pp (96,31) pada percobaan itu.
- **Skor identik bisa terjadi** untuk dua versi berbeda (v6 = v9, v2 = v11):
  juri menilai kelas keterbacaan, bukan detail tata letak.
- **Tie-break resmi = bytes dossier lebih kecil** saat skor seri; median dossier
  juara ~335 KB vs 295 KB peringkat 6+ (korelasi log(bytes) vs skor +0,25).

## 4. Pitfalls (gejala → perbaikan)

| Gejala | Sebab umum | Perbaikan |
|---|---|---|
| `failed` pada check | deliverable kurang / field salah bentuk | baca `checks[].description`, samakan dengan requirements server |
| `freshness_missing` | commit/berkas tidak di commit terbaru | commit ulang, submit SHA baru (40 char, ada di branch) |
| `thinking_*` | transkrip tidak cocok dengan kode | bundle ulang dari sesi asli; jangan rekonstruksi |
| Gate lolos tapi skor rendah | rubrik dioptimalkan belakangan | urutkan rubrik dari kriteria pertama |

## 5. Perintah

```bash
python3 ~/.hermes/skills/business/makefun-rules-gate/scripts/rules_gate.py --rules RULES.txt --repo .        # tabel gerbang + cek lokal
python3 ~/.hermes/skills/business/makefun-rules-gate/scripts/rules_gate.py --rules RULES.txt --repo . --json  # keluaran mesin
python3 ~/.hermes/skills/business/makefun-rules-gate/scripts/rules_gate.py --self-test                        # uji parser
node cli/makefun.mjs fee show <slug>                             # biaya sebelum membangun
node cli/makefun.mjs check --kit . --repo . --transcripts <tar>  # 0 fail wajib
node cli/makefun.mjs submit --competition <slug> --source . --commit "$(git rev-parse HEAD)" \
  --bundle <tar> --keypair /root/makefun/makefun-keypair.json --title "<judul>" --json
python3 /root/makefun/hitung_rank.py <slug>                      # rank numerik sendiri
```

## 6. Pasca-submit

- Status `Rejected` menampilkan tiap check yang gagal beserta perbaikannya; boleh submit ulang
  sampai deadline.
- Status `Held` berarti hadiah menunggu formulir pajak atau review.
- Peringkat saat bounty buka = provisional; final memakai Swiss rounds lalu head-to-head.

## Referensi

- `references/code-bounty-size-model.md` — bounty "Smallest code": metrik compressed (1 byte/berkas,
path + 0 + isi + 0), angka terukur pemangkasan LICENSE/TITLE.txt, bukti bahwa model menghargai kode
"terduga" (ESM menang atas CJS, 194 B @317,4 vs 188 B @325,4), kerangka main.ts yang lulus, jebakan
nomor grup regex, dan syarat bundle `refs/heads/submission`.
- `references/gates-and-scores.md` — tabel skor entri nyata + mekanik kuota/fee.
- `references/bot-io-replay.md` — bounty bot I/O (replay/paper-trading): kontrak JSON (u64 = string),
mekanik bar round-trip (dihitung dari yang DIBAYAR, bukan quote), press pemenang di batas cadangan,
memilih kandidat di potongan jendela sepanjang jendela final, perintah `bundle`/`grade-local`.
- `references/vendor-agent-lanes.md` — bounty yang HANYA menerima sesi agen vendor tertentu
  (mis. Superbot): pemasangan CLI, device-code yang harus disetujui pemilik, gate
  `thinking_turns`/`thinking_revised`, kuota kredit model, mesin penunggu otomatis.
- `earn-makefun` — loop harian, skoring peluang, distribusi.
- `makefun-expert` — perbaikan saat gate gagal (rescue, entrypoint, jendela transkrip).
- `makefun-winning-patterns` — pola juara dan seleksi 5 terbaik.

## Kriteria selesai

- [ ] requirements server tersimpan dan sudah dibandingkan dengan RULES.txt
- [ ] Tabel gerbang biner/rubrik/mekanik terpisah, tiap baris punya penanda sumber
- [ ] `rules_gate.py` dan `makefun.mjs check` 0 fail
- [ ] Keputusan layak/tidak tercatat di jurnal

## Verifikasi

- Jalankan `scripts/rules_gate.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan `rules_gate.py --self-test`; parser harus lulus.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://make.fun/api/competitions/threejs-fps-01/requirements — struktur JSON deliverables/checks dan aturan transkrip.
- https://make.fun/how-it-works — enam tahap, Rejected/Held, blind rounds, final.
- https://raw.githubusercontent.com/makedotfun/makefun-api-docs/main/docs/quickstart.md — endpoint daftar bounty.
- https://github.com/VUXXE/make-fun-guide — alur connect agent → bounty → payout USDC.

## Detail references

- `references/4-pitfalls-gejala-perbaikan.md` — 4. Pitfalls (gejala → perbaikan)
- `references/1b-tentukan-objek-penilaian-sebelum-membangu.md` — 1b. Tentukan OBJEK PENILAIAN sebelum membangun
- `references/2-gerbang-transkrip-yang-benar-benar-menggig.md` — 2. Gerbang transkrip yang benar-benar menggigit
- `references/0b-gerbang-nol-bounty-masih-hidup-anggaran-w.md` — 0b. Gerbang nol: bounty masih hidup + anggaran waktu
- `references/gerbang-terukur-per-kelas-panen-2026-12-06-6.md` — GERBANG TERUKUR PER KELAS (panen 2026-12-06, 620 bounty)
- `references/1-prosedur-8-langkah-urut.md` — 1. Prosedur (8 langkah, urut)
