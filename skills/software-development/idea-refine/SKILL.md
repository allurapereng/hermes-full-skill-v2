---
name: idea-refine
description: "Use when a vague idea needs shaping into a one-pager."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [ideation, refinement, hmw, assumptions, mvp, one-pager]
triggers:
  - "ide yang masih kabur perlu dipertajam jadi konsep yang bisa dibangun"
  - "stress-test rencana dan asumsi sebelum mulai implementasi"
  - "butuh 5-8 variasi ide lalu dipersempit ke 2-3 arah"
  - "menyusun one-pager berisi keputusan, asumsi, MVP scope, dan not-doing"
metadata:
  hermes:
    category: software-development
---
# Idea refine

## When to Use

- "Help me refine this idea", "Ideate on [concept]", "Stress-test my plan" — ide masih kabur dan butuh dipertajam sebelum masuk perencanaan.
- Butuh variasi yang benar-benar berbeda (bukan 20 varian dangkal), lalu cluster dan uji asumsi tersembunyi.
- Ingin keluaran satu halaman markdown: Problem Statement, Recommended Direction, Key Assumptions, MVP Scope, Not Doing, Open Questions.

- Bukan untuk: eksekusi implementasi atau penulisan PRD lengkap (`plan`, `product-manager-toolkit`), riset pasar berbukti (`market-research`), atau keputusan investasi dengan angka (`dcf-model`). Untuk perdebatan dua opsi pakai `agent-debate`.

## Alur kerja

1. **Restate** ide menjadi satu kalimat "How Might We …" yang tajam; tulis siapa penggunanya dan masalahnya.
2. **Ask 3-5 pertanyaan penajam** saja: siapa targetnya, apa arti sukses, batasan nyata (waktu, teknis, biaya).
3. **Divergen**: hasilkan 5-8 variasi dengan lensa dari `frameworks.md` (SCAMPER, HMW, first principles, dsb.) — pilih lensa yang cocok, jangan jalankan semuanya mekanis.
4. **Cluster** variasi yang resonates menjadi 2-3 arah yang berbeda secara substansi, bukan sekadar kosmetik.
5. **Stress-test** tiap arah: kriteria di `refinement-criteria.md`, cari asumsi tersembunyi dan cara mengujinya.
6. **Converge**: pilih satu arah, tulis alasan dan trade-off; masukkan yang sengaja tidak dikerjakan.
7. **Ship**: tulis one-pager di `docs/ideas/<nama>.md`; tandai asumsi yang harus diuji lebih dulu.

## Perintah nyata

```sh
bash scripts/idea-refine.sh          # buat docs/ideas/ dan cetak {"status":"ready",...}
ls -la docs/ideas/
cat docs/ideas/<nama>.md             # tinjau one-pager yang dihasilkan
```

```sh
# bila ingin memulai dari kerangka yang ada
sed -n '1,80p' frameworks.md
sed -n '1,80p' refinement-criteria.md
```

## Template one-pager

```md
# [Idea Name]

## Problem Statement
[One-sentence "How Might We" framing]

## Recommended Direction
[The chosen direction and why — 2-3 paragraphs max]

## Key Assumptions to Validate
- [ ] [Assumption 1 — how to test it]
- [ ] [Assumption 2 — how to test it]

## MVP Scope
[The minimum version that tests the core assumption. What's in, what's out.]

## Not Doing (and Why)
- [Thing 1] — [reason]

## Open Questions
- [Question that needs answering before building]
```

## Jebakan

- **Don't generate 20+ ideas.** 5-8 variasi yang dipertimbangkan lebih baik dari 20 dangkal.
- **Don't be a yes-machine.** Tolak ide lemah dengan spesifik dan sopan; tunjukkan masa depan, bukan kuda yang lebih cepat.
- **Don't skip "who is this for".** Setiap ide baik mulai dari orang dan masalahnya.
- **Don't produce a plan without surfacing assumptions.** Asumsi yang tidak diuji adalah pembunuh ide nomor satu.
- **Don't over-engineer the process.** Tiga fase, masing-masing satu tugas; jangan tambah langkah.
- **Don't just list ideas — tell a story.** Tiap variasi punya alasan keberadaannya.
- **Don't ignore the codebase.** Arsitektur yang ada adalah batasan sekaligus peluang.
- Simplicity is the ultimate sophistication: dorong versi paling sederhana yang masih menyelesaikan masalah nyata.
- Say no to 1,000 things; fokus mengalahkan keluasan.

## Verifikasi

- `bash scripts/idea-refine.sh` exit 0 dan `docs/ideas/` ada (atau pesan "already exists").
- One-pager memuat minimal 3 asumsi dengan cara ujinya dan daftar Not Doing.
- Uji satu ide yang lemah: output harus menolak/mengoreksi dengan spesifik, bukan menerima semua.

## Rujukan

- frameworks.md
- refinement-criteria.md
- examples.md
- references/asli.md
- scripts/idea-refine.sh

## Sumber

- https://github.com/addyosmani/agent-skills/tree/main/skills/idea-refine
- https://github.com/addyosmani/agent-skills/blob/main/skills/idea-refine/SKILL.md
- https://github.com/addyosmani/agent-skills/blob/main/skills/idea-refine/refinement-criteria.md
- https://github.com/addyosmani/agent-skills/blob/main/skills/idea-refine/frameworks.md
