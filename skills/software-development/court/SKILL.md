---
name: court
description: 'Use when a plan needs adversarial jury pushback.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Court

## When to use

- User minta didorong balik ("jangan cuma setuju", "is this a good idea?") atau menandai Claude terlalu akur.
- User mengetik "court", "/court", atau "put it on trial".
- Keputusan berisiko (beli, posting, pivot, klaim) butuh verdict terstruktur.

- Bukan untuk: nasihat hukum/finansial profesional, debat dua opsi ringkas (pakai `agent-debate`), atau review kode.

## Alur kerja

1. Kumpulkan fakta dari user: angka, audiens, budget, timeline. Tulis `.court/case.md`; jangan menambah fakta atau opini sendiri.
2. `COURT plan [--quick]` untuk melihat job per gelombang; `COURT init --case-file .court/case.md [--jury N | --quick] [--seed S]` untuk mulai.
3. Fase berurutan: `opening`, `rebuttal`, `jury`, `judge`. Jalankan `COURT prompts <phase>` lalu satu gelombang per pesan (satu Agent call per job).
4. Setelah tiap gelombang: `COURT check <phase>`; `COURT next` memindahkan fase bila semua output lengkap (bila hilang, dikembalikan ke fase sama).
5. `COURT tally` menghitung suara; `COURT render` menulis verdict.
6. Sampaikan verdict apa adanya; bila user berubah pikiran, tawarkan retrial dengan kondisi baru.

## Perintah kunci

```
python3 "${CLAUDE_SKILL_DIR}/scripts/court.py" plan --quick
python3 "${CLAUDE_SKILL_DIR}/scripts/court.py" init --case-file .court/case.md --jury 12 --seed 7
COURT prompts opening
COURT check jury
COURT tally
COURT render
```

`COURT` adalah singkatan `python3 "${CLAUDE_SKILL_DIR}/scripts/court.py"`.

Brief subagent: `subagent_type: general-purpose`, `description: court <job id>`, `prompt: Read <brief path> and follow it exactly. It is your whole brief.`

## Jebakan

- Jangan menambah fakta/pendapat sendiri ke case file; kasus kabur menghasilkan verdict kabur.
- Jangan diam-diam mengubah vote tercatat; koreksi bookkeeping secara transparan atau laporkan tidak lengkap.
- Jangan menambah pujian yang tidak diberikan jury.
- Full trial 17 subagent call (11 dengan `--quick`), memakan kuota.
- Hanya berjalan di Claude Code (butuh Agent tool dan `${CLAUDE_SKILL_DIR}`).
- Verdict adalah second opinion terstruktur, bukan nasihat legal/finansial/profesional.

## Verifikasi

- Jalankan `scripts/court.py render` pada satu kasus; cek exit code 0 dan file verdict nyata.
- Bandingkan `tally` dengan output juri; jumlah vote harus konsisten.
- Ulangi dengan case file kosong; harus menolak/meminta fakta, bukan mengarang.

## Sumber

- https://github.com/alexyc9381/court-skill
- https://docs.claude.com/en/docs/claude-code/skills
- https://docs.claude.com/en/docs/claude-code/sub-agents
