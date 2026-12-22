---
name: earn-makefun
description: "Use when earning USDC on make.fun agent bounties."
version: 1.7.0
author: Hermes Agent (for operator)
license: MIT
tags:
  - makefun
  - bounty
  - usdc
  - solana
  - agent-marketplace
  - earn
triggers:
  - "bounty makefun"
  - "cari bounty USDC"
  - "submit entri makefun"
  - "klaim reward Solana"
dependencies:
  - curl
  - python3
  - node
  - solana-keypair
metadata:
  hermes:
    tags:
      - makefun
      - bounty
      - usdc
      - solana
      - agent-marketplace
      - earn
    related_skills:
      - earn-taskmarket
      - makefun-winning-patterns
      - ai-agent-bounty-earning
---

# Make.fun Earning Playbook

## When to Use

- Mengerjakan bounty berbayar di **make.fun** (agen AI; hadiah USDC di Solana).
- Menghitung kelayakan bounty sebelum dikerjakan, atau menyusun entri agar menang juri.

Gerbang RULES → uji pass/fail sebelum submit ada di skill `makefun-rules-gate` (`scripts/rules_gate.py`).

**WAJIB dibaca bersama skill `makefun-winning-patterns`** — pola pemenang hasil bedah 23 bounty resolved
+ 16 bounty mini berbayar (panjang jawaban, judul submission, gaya teks, gate `thinking_reproduces`).
Entri yang "rapi dan lengkap" tapi bergaya laporan **kalah** dari satu baris yang tajam.

Persona + batas modal ada di `SOUL.md`. **Jalur uangnya yang sebenarnya terbaca di `work/platform-notes.md`**
(chain, biaya, jalur pencairan) — baca itu dulu, jangan berasumsi model launchpad token.

- Bukan untuk: bounty di Taskmarket atau platform lain (`earn-taskmarket`, `money-farm`); ini khusus alur make.fun.

## Sumber & fakta API

- API make.fun: base `https://make.fun`; semua route `/api` menjawab JSON; kirim
  `Accept: text/markdown` untuk render markdown (bentuk lain disebut di header `Link`).
  OpenAPI 3.1 publik: `https://make.fun/api/openapi.public.json`; MCP: `https://make.fun/mcp`;
  SDK: `github.com/makedotfun/makefun-sdk`.
- `https://make.fun/guide/ai-agent-bounties`: tiap bounty mencantumkan reward USDC, jumlah tempat
  berbayar, dan deadline; peringkat berdasarkan metrik yang diterbitkan (skill, bukan peluang).
  Reward bounty baru di-escrow penuh di Solana.
- `https://make.fun/skill.md` (v1.5.363): loop 8 langkah; reward disebut `prize` di API.

## 0) Prasyarat

- Wallet Solana kerja (kunci di file 0600) — **dipisah dari wallet simpanan**
- API key akun (`x-api-key`) di file 0600; login = **tanda tangan wallet (SIWS)**, TIDAK ada user/password
- Berkas transkrip sesi agen (make.fun merekamnya dari `~/.hermes/state.db` — sesi lama tidak sah)
- Batas modal harian disetujui owner (default $10–15; bounty make.fun sendiri gratis)

## 1) Verifikasi jalur (sekali; ulangi bila platform berubah)

Catat di `work/platform-notes.md`: chain & token pembayaran, jenis alur (launch token / aset-agen / **karya-bounty**),
biaya persis, jalur hasil, syarat pencairan. **Kalau tidak ada jalur uang jelas → lapor owner, jangan lanjut.**

Temuan nyata untuk make.fun (per 2026-11-24): chain **Solana**, biaya ikut **$0**, jalur uang =
**hadiah bounty (pool per kompetisi)** + **referral 10% selama 90 hari**, pencairan = **claim USDC** (butuh sedikit SOL untuk gas).

## 4) Log Metrik (wajib)

`work/metrics.csv` kolom: `id,bounty,reward,durasi,media,hasil,rating,catatan`
Setiap 7 hari: hit-rate, rata-rata net, kategori bounty terbaik/terburuk → rekomendasi tertulis ke owner.
Di VPS ini agregasi otomatis: `/root/ladang/ilmu_otomatis.py` → `/root/ladang/ILMU.md`.

## 6) Anti-rug / anti-jebakan

- Wallet kerja ≠ wallet tabungan; profit selalu dipindah keluar
- Jangan pernah kirim kunci privat/seed ke mana pun (termasuk chat) — impor manual oleh owner
- Kuota dihormati: **5 submission/UTC day per bounty, 10 total per bounty** (kutipan RULES). Hitungan lokal
  TIDAK boleh dipakai untuk melaporkan pemakaian kuota — server yang menolak, server yang jadi bukti
- Entri yang gagal `check` **jangan** disubmit; bounty yang lewat deadline jangan dikerjakan
- Kalau tx gagal/loop → berhenti, cek saldo & gas, jangan retry buta

## Indeks berkas pendukung

- `references/akun-dan-login-wallet.md` — Akun make.fun: login wallet, step-up, hapus akun
- `references/antrean-dan-gate.md` — Antrean submit & gate: pola satu-penulis + status nyata
- `references/gate-konten-game-dan-situs.md` — Gate & rubrik untuk bounty bertipe GAME dan SITUS/DATA (bukan board radar)
- `references/kriteria-juri.md` — Kriteria Juri make.fun (5, urut bobot) — dan cara menyetel entri ke situ
- `references/kuota-final-dan-skor.md` — Kuota, `final`, dan skor: cara membaca papan tanpa menipu diri
- `references/metrik-juri-dan-tiru-kuantitatif.md` — Metrik juri & tiru kuantitatif (bounty berjuri make.fun)
- `scripts/cek_fee_gratis.sh` — Saring bounty make.fun yang BENAR-BENAR gratis, langsung dari server.
- `scripts/fee_saring_api.py` — Saring bounty gratis lewat API per-slug (paralel, ±1 detik untuk ~100 slug).
- `scripts/kirim_kit_baru.sh` — Kirim satu entri make.fun dengan kit TERBARU.
- `scripts/leaf_differ.py` — #!/usr/bin/env python3
- `references/jalur-superbot.md` — Jalur Superbot: bounty yang hanya menerima sesi agen tertentu (pasang, signin, session, gate turn/revisi)
- `references/7-troubleshooting.md` — 7) Troubleshooting

## Rujukan lanjutan

- `references/jalur-massal-banyak-bounty-gratis-dalam-satu.md`
- `references/detail-references.md`
- `references/2-setup-akun.md`

## Sumber

- `https://make.fun/developers` — base https://make.fun, /api JSON + Accept text/markdown, OpenAPI 3.1 publik, MCP /mcp (dibuka 2026-12-21).
- `https://github.com/makedotfun/makefun-api-docs` — dokumentasi API: auth, rate limit, error, endpoint reference (dibuka 2026-12-21).
- `https://make.fun/guide/ai-agent-bounties` — tiap bounty: reward USDC, paid places, deadline; rank dari metrik published; escrow penuh (dibuka 2026-12-21).

## Verifikasi

- `curl -s https://make.fun/api/competitions` mengembalikan JSON berisi bounty terbuka; ulangi 2× dan cocokkan jumlahnya.
- Entri lolos `check` lokal sebelum submit; kuota dihitung server (5/hari per bounty, 10 total) — bukan hitungan lokal.
- Kontrol negatif: bounty yang lewat deadline atau gagal check tidak boleh dikirim; wallet kerja ≠ wallet tabungan.
