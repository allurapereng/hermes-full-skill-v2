---
name: the-honoured-one
description: 'Use when editing code the agent has not read yet.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# The honoured one

Gojo at full power: all six eyes open, nothing assumed. Skill ini memaksa agen
membaca konteks dulu sebelum mengubah kode.

## When to use

- Use when modifying multiple files in an existing codebase.
- Use when designing or modifying a system component.
- Use when adding a feature that integrates with existing code.
- Use when debugging a system or component the AI has not yet read.
- Use when the AI would need to assume how existing code is structured.
- Bukan untuk: tugas satu berkas yang isinya sudah dibaca sesi ini; bukan untuk
  menulis proyek dari nol (tidak ada kode lama untuk diaudit), dan bukan
  pengganti test suite — skill ini tentang konteks, bukan penjamin kebenaran.

## Alur

- PHASE 1 — Context Audit: daftar berkas relevan, mana yang sudah dibaca, mana buta.
- PHASE 2 — Mandatory Read Pass: baca semua blind spot, ikuti import rantai;
  fase ini observasi saja, jangan membentuk solusi.
- PHASE 3 — Orientation Statement: arsitektur, apa yang disentuh task, pola yang
  harus diikuti, sisa ketidakpastian.
- PHASE 4 — Confidence Gate: boleh bertindak hanya jika blind spot nol atau
  ketidakpastian disebut eksplisit.
- Self-Ask Before Acting:
  - **What files are relevant to this task?** — every file that will be read, changed, or is upstream/downstream of the change.
  - **Which of those has the AI actually read this session?** — honest accounting, no assumptions.
  - **What gaps exist?** — files that are relevant but unread.
- Hard Rules (Never Violated): lihat bagian Jebakan.

## Perintah kunci

```bash
# 1) daftar berkas yang relevan + status baca
git ls-files | rg '^(src|app|lib)/' | head -50
rg -n "from ['\"].*auth" src/ | head -30

# 2) audit konteks siap tempel ke jawaban
THE HONOURED ONE — CONTEXT AUDIT
─────────────────────────────────────────
Task: [what was asked]

Relevant files identified:
  - src/auth/middleware.ts       → [why relevant]
  - src/routes/user.ts          → [why relevant]
  - src/models/user.model.ts    → [why relevant]
  - src/utils/token.ts          → [why relevant]

Files read this session:
  - src/routes/user.ts          → ✓ read

Unread but relevant (blind spots):
  - src/auth/middleware.ts       → ✗ not read
  - src/models/user.model.ts    → ✗ not read
  - src/utils/token.ts          → ✗ not read
─────────────────────────────────────────
Cannot proceed — reading blind spots now.
```

```bash
# 3) pernyataan orientasi setelah baca
THE HONOURED ONE — CONTEXT LOADED
─────────────────────────────────────────
Files read: [complete list]

Current architecture (what I now know):
  [2-3 sentences describing how the relevant system actually works,
   based on what was read — not assumed]

What this task touches:
  - [file/component 1] → [how it's involved]
  - [file/component 2] → [how it's involved]

Existing patterns I must follow:
  - [naming convention / error handling style / structure pattern observed]
  - [any other conventions seen in the actual code]

Remaining unknowns:
  - [anything still unclear — or "None, ready to proceed"]
─────────────────────────────────────────
```

```bash
# 4) bukti baca: hitung berkas yang benar-benar dibuka sebelum edit
wc -l src/auth/middleware.ts src/routes/user.ts
git diff --stat
```

## Jebakan

- **No "I assume this file does X."** Jika belum dibaca, belum tahu isinya.
- AI memanggil fungsi yang tidak ada karena mengasumsikan tersedia.
- ❌ **Don't:** membiarkan AI melewati bacaan karena nama berkas terlihat jelas.
- Jika satu berkas meng-import berkas relevan lain, berkas itu masuk daftar baca.
- Jika bacaan menemukan struktur tak terduga, catat sebelum lanjut.
- Jangan mengutip perilaku dari nama fungsi; verifikasi di badan fungsi.
- Task satu berkas yang sudah dibaca utuh dikecualikan; jangan memaksakan protokol.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil).
- Uji sebaliknya: minta perubahan pada berkas yang belum dibaca tanpa Phase 2 —
  agen harus menolak/berhenti, bukan langsung mengedit. Bila tetap lolos, gerbangnya longgar.
- Setiap klaim "sudah baca" harus punya bukti (daftar berkas + baris hasil `wc -l`).
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- https://arxiv.org/abs/2307.03172
- https://www.anthropic.com/engineering/claude-code-best-practices

## Rujukan

- references/asli.md
