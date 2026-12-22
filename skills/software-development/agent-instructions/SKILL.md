---
name: agent-instructions
description: 'Use when authoring repo agent instruction files.'
vendor: impor
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [agents-md, claude-md, instruction, router, repo, dokumentasi]
triggers:
  - "menulis atau merapikan AGENTS.md / CLAUDE.md / instruction file repo"
  - "memecah aturan panjang jadi router + file operatif yang bisa ditemukan"
  - "mengecek file instruksi masih reachable dan di bawah budget kata"
  - "memindahkan aturan yang sering terlewat dari prosa ke kode"
metadata:
  hermes:
    category: software-development
---

# Agent instructions

## When to use

- Menyusun atau memelihara file instruksi agen di root repo (AGENTS.md, CLAUDE.md, GEMINI.md).
- Aturan repo sudah menumpuk dan perlu dipisah jadi entry file + router + file operatif.
- Bukan untuk: menulis SKILL.md Hermes (`hermes-skill-creator`), dokumentasi produk biasa (`docs-governance`), atau aturan global lintas repo yang tidak spesifik proyek.

## Alur kerja

1. **Baca file instruksi yang ada** sebelum rencana pertama; catat aturan unik yang hanya ada di situ.
2. **Tentukan entry file**: hanya memuat apa yang setiap sesi perlu (Section 1 mekanik, Section 2 produk).
3. **Buat router**: baris "ketika kamu…" → aturan yang mudah terlewat + file + bagian yang dibuka.
4. **Pindahkan kedalaman** ke `docs/` atau skill; jangan duplikasi prosedur ke atas.
5. **Pastikan semua file reachable** dari entry file di hari dibuat; jalankan `scripts/check_reachable.py`.
6. **Anggarkan kata** tiap file area baru; jalankan `scripts/check_budgets.py --root <repo>`.
7. **Ubah aturan yang bergantung ingatan jadi kode**: test, script, atau argumen wajib.
8. **Uji dengan sesi baru**: minta sesi segar mengutip satu aturan unik dari entry file.

## Alur

- **The entry file routes; the depth lives where the moment sends you.** A rule the agent is not looking at when it acts does not exist for that act.
- **Make rules that depend on memory at decisive moments into code paths.** Use a test, script or required argument, because prose loses that contest.
- **Maintain the file at every release and fix every mistake with its receipt.** Maintain it rather than accumulating rules.
- Operational boundaries
- The shape: a chain, not a manual
- The entry file: two sections
- Make sure it loads
- The router — what opens when
- Where each thing goes
- Always-on rules: an admission test and a cap
- Budgets: every file short enough to read in full
- Prose vs. code

## Aturan kerja

- **No workflow content duplicates upward.** When a procedure appears in two layers, the upper copy is wrong within a month.
- **Make every file reachable from the entry file the day it is created.** `scripts/check_reachable.py` holds this (§ Files).
- **Section 1 wins on mechanics; Section 2 wins on product.** What neither says follows skill defaults. Where those are silent too, decide and say so in the summary.
- **When a library's default conflicts with the file, the file wins.** Say this in the file wherever a vendored skill or quickstart would teach otherwise.
- **After changing either file, ask a fresh session to quote its unique rule.** Choose a rule only the entry file holds.
- **Put the rule that is easy to miss in the rule column.** Keep it to one or two lines; the file holds the depth.
- **The open column names the file — and the section — to read before acting.** Several rows can hold at once; open every one that matches.
- **Give every rule placed in a doc a row, with one exception.** It needs none if it lives in the file the agent is already editing when it applies.
- **Index material with no moment in the docs' own index.** Worked examples and release history belong there, not in the router.
- it fires after task classification, so no router row would catch it;
- missing it does material harm;
- there is evidence it was missed repeatedly;
- it fits in two lines;
- nothing mechanical can enforce it — if something can, it becomes code instead.
- **Budget every new area file the day it is made.** Except data such as receipts, research and tables that no session is told to read in full.
- **Read the instruction file before the first plan.**

## Perintah nyata

```
entry file (loaded every session)   — routes; holds only what every session needs
 └─ router rows: "when you are…"    — the rule that is easy to miss, and what to open
     └─ operative files (docs/, skills) — the procedure, the depth, the gotchas
         └─ evidence                — receipts, tables, postmortems, case studies
```
```
python <skill dir>/scripts/check_reachable.py <repo>                       # docs/ and knowledge/ by default
python <skill dir>/scripts/check_reachable.py <repo> --scope .claude/skills --exclude "docs/screenshots/**"
python <skill dir>/scripts/check_reachable.py <repo> --why docs/TESTS.md   # print the chain that reaches it
python <skill dir>/scripts/check_budgets.py --root <repo>                  # words per file, past review dates
```

```sh
# Cek file instruksi di root repo dan ukurannya
ls -l AGENTS.md CLAUDE.md GEMINI.md 2>/dev/null
wc -l AGENTS.md docs/*.md 2>/dev/null | tail -n 5

# Commit yang memuat deskripsi panjang harap pakai heredoc (aman dari backtick)
git commit -F - <<'MSG'
docs(agents): route deploy rule to docs/DEPLOY.md
MSG
```

## Jebakan

- **Use the words a user would use, never a topic label.** For example: “pushing a branch that deploys (*just push it* is this row)”, “fixing a bug”, “touching sign-in, roles or a permission”.
- **Commit messages go through a heredoc (`git commit -F -`), never `-m "…"`.** A backtick inside `-m` is command substitution, and the text vanishes silently.
- **When a flag's meaning widens, rename it to what it does.** Don't name it for one of its reasons.
- **Include tests and doc lines in the change, never a later step.**
- **Date what a platform did or required and correct its line when it changes.** Use “verified on” or “observed”; never leave the old line beside the new.
- Aturan yang butuh ingatan di momen penting akan kalah dari prosa; jadikan test/script/argumen wajib.
- Prosedur yang disalin ke dua lapisan: salinan atas pasti basi dalam sebulan.
- File operatif yang tidak tertaut dari entry file tidak akan pernah dibaca agen.
- Baris router dengan label topik ("deployment", "auth") tidak memicu; tulis kalimat yang diucapkan user.

## Rujukan

- references/agents-md-skeleton.md
- references/asli.md
- references/maintenance.md
- references/prose-vs-code.md
- references/router.md
- references/working-rules.md
- scripts/check_budgets.py
- scripts/check_reachable.py

## Verifikasi

- Jalankan `scripts/check_budgets.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Sesi segar bisa mengutip satu aturan unik yang hanya ada di entry file.

## Sumber

- https://agents.md/
- https://code.claude.com/docs/en/memory
- https://github.com/phuryn/product-engineering
