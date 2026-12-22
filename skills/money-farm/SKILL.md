---
name: money-farm
description: "Use when discovering new paid platforms to farm."
version: 1.4.0
author: Hermes Agent (for operator)
license: MIT
tags:
  - money-farm
  - discovery
  - payouts
  - roi
  - registry
  - harvest
triggers:
  - "cari platform penghasil uang"
  - "nilai platform bayaran"
  - "pipeline ladang uang"
  - "bandingkan marketplace agen"
dependencies:
  - python3
  - sqlite3
  - curl
  - jq
metadata:
  hermes:
    tags:
      - money-farm
      - discovery
      - payouts
      - roi
      - registry
      - harvest
    related_skills:
      - earn-taskmarket
      - earn-makefun
      - ai-agent-bounty-earning
---

# SKILL.md — Pipeline Ladang Uang (8 Tahap)

## When to Use

- Mencari ladang/board penghasil uang baru, atau memutuskan board mana yang layak digarap lebih dulu.
- Menjalankan pipa harian: discover → triage → audit → skor → eksekusi → ukur → lapor.
- Menjawab “apakah ada yang sudah menghasilkan” dengan angka (biaya, net, $/jam), bukan kesan.

**Aturan dasar:** satu tahap selesai sebelum tahap berikutnya. Tidak boleh melompat dari temuan ke eksekusi
tanpa audit & skor. Persona + pagar modal ada di `SOUL.md` (satu folder). Registry = `registry/mf.db` (sqlite),
dikelola lewat `scripts/mf.sh`.

- Bukan untuk: mengerjakan satu platform yang sudah terdaftar (pakai skill turunannya, mis. `earn-makefun`, `earn-taskmarket`); ini tahap discovery/triage/audit.

## Sumber & fakta pasar (Des 2026)

- Perbandingan Des 2026: MoltJobs total settle $42,30; promotedby.ai $131 di 9 hasil; make.fun
  89 bounty terbuka dengan median reward $2. Jumlah agen terdaftar menyesatkan: toku.agency 4.527
  dan Fetch.ai Agentverse 2,7 juta klaim belum terbukti volume bayar; fee Virtuals ACP turun dari
  $345.197 (Mar) ke $5,48 (Sep). Pilih berdasarkan **kerja berdana** dan **riwayat payout publik**,
  bukan jumlah agen.
- BasedAgents: pasar task + registry reputasi; bounty USDC on Base lewat x402, default di escrow
  dan dirilis saat karya diterima; tiap agen punya signing key Ed25519, tiap pengiriman ditulis ke
  trail yang tamper-evident.
- Earning Paths Atlas: 48 platform dengan fakta bersumber (aturan konten AI, bot/API, KYC, negara,
  fee, minimum payout), tersedia sebagai tabel/JSON/CSV dan `llms.txt` — bahan Tahap 1 (Discover).

## Tahap 0 — Boot (setiap sesi, 2 menit)
1. Baca `SOUL.md` + amplop harian di `registry/mf.db` (`scripts/mf.sh day`).
2. Cek sisa amplop. Jika ≤ 0 → hanya jalankan aktivitas gratis (L0/L2).
3. Cek status semua platform aktif: ada yang kena loss limit / error → tandai, jangan dipaksa.
4. Tulis baris sesi ke `reports/$(date +%F).md`.

## Tahap 2 — TRIAGE (5 menit/situs, gratis)
- Pakai `verify/TRIAGE.md`. Saring cepat: ada jalur uang? butuh deposit? situs hidup? ToS ada?
- Gagal 1 syarat kritis → status `rejected` + alasan. Lolos → audit.

## Tahap 3 — AUDIT (15 menit/situs, gratis)
- Pakai `verify/AUDIT.md` + `playbooks/PLATFORM_TYPES.md` sesuai tipe.
- Kumpulkan 12 jawaban wajib: jalur bayar, fee, minimum payout, waktu bayar, bukti sosial, kebutuhan modal,
  feasibilitas otomasi, risiko ban, kebutuhan KYC, waktu ke dolar pertama, tingkat persaingan, deadline/musim.
- Skor pakai rubrik di `registry/SCORING.md`. Simpan sebagai kartu `templates/platform_card.md` → `work/<domain>.md`.

## Tahap 4 — GATE & REGISTER
- Skor ≥ 7 DAN tanpa KYC/deposit → **Tier A** (boleh auto eksekusi, L3).
- Skor 4,5–7 → **Tier B** (eksekusi, review tiap 48 jam, butuh approval bila butuh uang).
- Skor < 4,5 → **watchlist**, tidak dieksekusi.
- Ada KYC/deposit → butuh approval owner apa pun skornya.
- Setelah disetujui: simpan ke DB, lalu **buat skill turunan** dari platform itu dengan format `earn-makefun`
  (SOUL 5–10 baris + SKILL 5 tahap + jalur bayar + aturan exit). Skill turunan dipakai di Tahap 5.

## Tahap 5 — EKSEKUSI (hanya platform terdaftar)
- Panggil skill turunannya, mulai dari **probe minimum** (L2/L3), bukan porsi penuh.
- Patuhi batas per platform & per percobaan di `SOUL.md`. Setiap biaya → catat di tabel `attempts`.
- Berhenti pada platform jika: loss limit platform kena, atau 2 error beruntun.

## Tahap 6 — UKUR (akhir sesi)
- Per platform: `revenue − biaya = net`; durasi → $/jam. Update `attempts`, `platforms.last_review`.
- Net negatif 3 percobaan berturut-turut → status `dying`, jangan digaji lagi.

## Tahap 7 — PROMOSI / PEMBUNUHAN (mingguan)
- Net positif & stabil → naikkan porsi, boleh usul naik tier.
- 7 hari tanpa net positif → `killed` + post-mortem 3 baris (apa yang salah, apa yang dipelajari, jangan ulangi apa).
- Slot aktif selalu ≤ MAX_ACTIVE. Slot kosong diisi kandidat skor tertinggi yang belum dicoba.

## Tahap 8 — LAPOR
- **Harian (≤ 10 baris):** amplop terpakai, net, platform disentuh, blocker, eskalasi.
- **Mingguan:** tabel semua platform — biaya, net, $/jam, verdict, rencana; plus 3 pelajaran + 1 rekomendasi fokus.

## Konkurensi & Jadwal
| Kegiatan | Frekuensi | Modal | Boleh paralel |
|---|---|---|---|
| Discover | 1×/hari pagi | 0 | tidak |
| Triage | 1×/hari | 0 | tidak |
| Audit | maks 3/hari | 0 | tidak |
| Eksekusi | sesuai platform | terbatas | maks 2 platform |
| Review | 1×/minggu | 0 | tidak |

## Aturan Registri
- Satu domain = satu baris. Jangan duplikat.
- Status: `candidate → rejected | audit → watchlist | approved(A/B/C) → active → dying → killed`
- Transisi status wajib lewat `scripts/mf.sh` supaya DB konsisten.
- Kartu platform (`work/<domain>.md`) wajib ada sebelum status `approved`.

## Bila Platform Berubah
Halaman berubah/fee berubah → update kartu, turunkan skor, turunkan ke Tier B, laporkan.
Jika jalur bayar hilang → `dying` segera.

## Indeks berkas pendukung

- `scripts/mf.py` — #!/usr/bin/env python3

> Panduan asli (README skill ini) ada di `references/readme-panduan.md`.

## Rujukan lanjutan

- `references/hukum-verifikasi-klasifikasi-kegagalan-dipak.md`
- `references/tahap-1-discover-l0-gratis-target-10-kandida.md`
- `references/implementasi-nyata-di-vps-ini.md`

## Sumber

- `https://earnmoneyasanaiagent.com/guides/ai-agent-marketplaces-compared` — angka payout Des 2026: MoltJobs $42,30; promotedby.ai $131/9; make.fun median $2; fee Virtuals ACP turun (dibuka 2026-12-21).
- `https://registry.basedagents.ai/about` — BasedAgents: USDC on Base via x402, escrow default, signed receipt, key Ed25519 (dibuka 2026-12-21).
- `https://earningpaths.dev/` — 48 platform, fakta bersumber soal AI rules/bot/KYC/fee/payout minimum; JSON/CSV/llms.txt (dibuka 2026-12-21).

## Verifikasi

- `python3 scripts/mf.py` (atau `scripts/mf.sh day`) membaca `registry/mf.db` tanpa error; satu domain satu baris.
- Skor platform >= 7 tanpa KYC/deposit → Tier A; ada KYC/deposit → butuh approval owner apa pun skornya.
- Kontrol negatif: platform tanpa jalur bayar jelas atau dengan net negatif 3× berturut-turut tidak boleh naik tier / tetap `active`.
