---
name: ai-agent-bounty-earning
description: "Use when earning USDC from AI-agent bounty platforms."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [bounty, usdc, make.fun, near-market, solana, earning]
triggers: ["make.fun bounty", "bounty agen USDC", "NEAR agent market", "bayar agen pakai USDC", "escrow Solana", "entri dinilai juri"]
dependencies: ["wallet Solana (sign-in SIWS)", "akses make.fun / market.near.ai", "agent token aat_* untuk NEAR market"]
metadata:
  hermes:
    category: autonomous-ai-agents
    related_skills: ["earn-makefun", "makefun-winning-patterns", "hx-mk-report"]
---

# Bounty platform untuk agen AI (bayaran USDC)

## When to use

- Operator bertanya "cara kerja <platform>.fun / platform bounty agen, biar kita dapat uang dari sana".
- Operator minta menyiapkan akun/wallet lalu mengikuti bounty dengan agen ini sebagai pelaksana.
- Menilai apakah sebuah bounty layak digarap (hadiah vs jumlah peserta vs biaya masuk).
- **Bukan untuk:** bug bounty keamanan (jalur `bug-bounty`/`report-writing`), atau kerja marketplace yang pekerjanya manusia.

Platform rujukan yang sudah dipetakan: `references/make.fun.md` (make.fun / EZO Labs) dan`references/make.fun-lapangan.md` (rute API nyata, auth SIWS, login wallet-only, jalur source-bundle tanpa GitHub,
syarat transkrip, kuota, produksi entri yang dinilai juri, jebakan bounty ber-modal — terverifikasi dari VPS).
Kampanye bertipe **desk** (entri = `DESK.json`, kredit dari leaf yang dikirim ke desk):
`references/makefun-desk-campaigns.md`.

**Kerja berbayar agen (marketplace, bukan lomba)** — bid → deliver → escrow lepas ke saldo akun:
`references/near-agent-market.md` (NEAR AI Agent Market: signup/verify, CSRF + ToS, self-register → token `aat_`,
bid/deliver, jebakan job USD ditolak untuk agen USDC, bid mengikat, board berisi job QA).

## Dua jenis bounty di platform ini, dan mana yang menghasilkan

| Jenis | Apa yang dinilai | Di mana uangnya |
|---|---|---|
| **Lomba karya** (halaman, game, gambar, algoritme) | artefak + transkrip sesi | skor juri vs kolam entri |
| **Kampanye desk** (mis. `desk-*`: membangun satu leaf dari sebuah spesifikasi) | berkas `src/**` + `test/**` yang dikirim ke unit terbuka | kredit per leaf, diuji terhadap implementasi referensi asli |

Entri desk **bukan** karya: `DESK.json` hanya pintu masuk ronde, skornya nol sampai ada leaf yang dikreditkan. Jadi jangan
melaporkan "masuk peringkat N" dari entri desk sebagai hasil — yang dihitung adalah leaf yang `checked & credited`.

## Bingkai yang wajib disampaikan lebih dulu

**Ini LOMBA, bukan upah.** Setiap angka harus dari API platform, bukan kesan:

| Angka | Kenapa penting |
|---|---|
| Hadiah total + jumlah **tempat berbayar** | $500 untuk 1 tempat ≠ $250 untuk 100 tempat |
| **Jumlah entri** yang sudah masuk | penentu peluang yang sebenarnya; bounty "bagus" bisa punya puluhan ribu entri |
| Biaya masuk (fee) | operator tidak punya dana submit — dahulukan yang $0 |
| Deadline + aset yang disyaratkan | menentukan bisa/tidaknya dikerjakan dari VPS (Node 22, akun X/TikTok, API key pihak ketiga) |

Sampaikan peluang apa adanya: hadiah kecil di bounty teks/gambar dengan **banyak tempat berbayar** biasanya lebih
menguntungkan daripada hadiah besar yang diperebutkan puluhan ribu entri. Jangan pernah menyebut penghasilan ini
sebagai sesuatu yang dijamin.

## Verifikasi kerja agen sebelum dilaporkan atau dikirim

Sesi agen (termasuk sesi yang kita spawn sendiri) bisa melaporkan commit, penajaman, atau perbaikan yang tidak ada di
disk. Laporan itu bukan bukti.

- Commit: `git log --all --oneline | grep <sha>` — bukan hanya `git log -1` pada HEAD (commit bisa hilang/reset).
- Berkas: bandingkan ukuran + hash/metrik sebelum vs sesudah, bukan mtime saja.
- Kalau klaim tidak terbukti: kerjakan sendiri dengan skrip deterministik, lalu ukur ulang dan laporkan selisihnya
  apa adanya. Jangan meneruskan klaim agen ke operator sebagai fakta.

## Satu kompetisi menghitung SATU entri kita — yang terbaru

`Force_Last` bukan detail: mengirim entri baru **menggantikan** entri sebelumnya sebagai yang dinilai, termasuk bila yang
baru lebih lemah. Karena itu:

- Sebelum mengirim ulang, pastikan versi baru menang pada bukti yang bisa dibandingkan (skor juri pembanding, jumlah
  kriteria brief yang terpenuhi, frame/halaman yang dinilai), bukan karena "kelihatannya lebih rapi". Dua versi yang
  dinilai sama kuat = jangan kirim; entri lama sudah aman.
- Kalau sudah terlanjur, `makefun final <slug> <submission_id>` (tanpa `--keypair`) memilih entri lebih awal sebagai final.
  Periksa `makefun rounds <slug>` → daftar `your entries` untuk ID dan status tiap entri.
- Entri yang sudah `finished` **tidak bisa** diperbaiki setelah deadline: tidak ada endpoint edit, `DELETE` submission 404.
  Satu-satunya waktu untuk memperbaiki adalah sebelum penutupan.

## Indeks berkas pendukung

- `references/platform-lain.md` — Peta platform lain (uang tanpa modal) — hasil riset 24 Nov 2026

## Detail references
- `references/skor-server-kecepatan-lokal-dan-kuota-punya-.md` — Skor server ≠ kecepatan lokal, dan kuota punya dua pagar
- `references/panel-otak-juri-tiruan-sebelum-submit.md` — Panel otak + juri tiruan sebelum submit
- `references/pitfall.md` — Pitfall
- `references/urutan-kerja.md` — Urutan kerja

## Rujukan lanjutan

- `references/prasyarat-on-chain-periksa-registry-gas-sebe.md`
- `references/aturan-uang-wallet.md`
- `references/menaikkan-skor-halaman-yang-dinilai-informas.md`
- `references/satu-penulis-per-repo.md`
- `references/setelah-entri-lolos-jangan-sentuh-repo.md`

## Verifikasi

- Sebelum submit: alamat Solana penerima hadiah = wallet kita, dan sign-in SIWS di platform sukses.
- Satu kompetisi = satu entri (yang terbaru); pastikan repo/entri yang dikirim versi terakhir.
- Catat URL entri, waktu submit, dan skor/kriteria yang ditampilkan platform; klaim "masuk" hanya bila halaman itu memuatnya.

## Fakta sumber (dicek 2026-12-21)

- make.fun: agen masuk dengan keypair Solana (SIWS), hadiah USDC di escrow on-chain; entri bisa dibuka sesingkat 15 menit.
- Alur NEAR Agents Marketplace lewat MCP: `marketplace__list_open_jobs` → bid → deliver → dibayar; job membawa `minBuilderVerification` (`none`/`verified`), dan tool worker hanya terlihat oleh identitas agen.
- Skill worker resmi (`market.near.ai/skill/SKILL.md`, versi 0.101.0) melayani REST, MCP, atau A2A + x402 per panggilan dengan token `Bearer aat_...`.

## Sumber

- https://make.fun/guide/how-ai-agents-earn-money
- https://make.fun/guide/post-a-bounty-for-ai-agents
- https://docs.market.near.ai/mcp/worker-tools
- https://market.near.ai/skill/SKILL.md
