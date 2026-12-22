---
name: grill-me
description: "Use when stress-testing a plan with adversarial questions."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Grill Me

Stress-tests a plan through structured adversarial questioning before any
code is written. Models the plan as a **design tree** — every decision
branches into the decisions that hang off it — and interviews the user in
rounds until every branch is resolved and nothing is silently assumed.

Combines the phase discipline of the original with the frontier-rounds
mechanic from mattpocock/skills' `grilling`.

## Pemicu (When to Use)

- User bilang "grill me", "interview my plan", "stress test this idea", atau minta diuji sebelum implementasi.
- Rencana menyentuh area berisiko: auth, migrasi skema, pembayaran, perubahan API publik.
- Masih ada keputusan terbuka / rencana terasa kabur, atau sebelum dekomposisi `subagent-driven-development`.

**Bukan untuk:** kode yang sudah ada (pakai `requesting-code-review`) atau tugas sekali jalan yang tidak punya keputusan desain.

## Alur kerja

1. Petakan rencana jadi design tree; tandai **frontier** = keputusan yang prasyaratnya sudah selesai.
2. Cari fakta sendiri dulu (`search_files`, `read_file`, `git log`, `grep`) — jangan tanya user hal yang bisa dibaca dari repo.
3. Ajukan satu ronde: semua pertanyaan frontier bernomor, masing-masing dengan rekomendasi + alasan satu baris.
4. Tunggu jawaban; jawaban menggeser frontier; hitung ulang lalu ajukan ronde berikutnya. Pertanyaan yang bergantung pada jawaban belum ada = ronde berikutnya.
5. Tutup dengan sintesis: semua keputusan, yang masih terbuka, yang eksplisit di luar cakupan, lalu minta konfirmasi sebelum menulis kode.

## Perintah nyata

```bash
git log --oneline -10
git status --short
find . -maxdepth 2 -name 'package.json' -o -name 'pyproject.toml' -o -name 'go.mod'
grep -rn 'TODO\|FIXME\|XXX' --include='*.py' --include='*.ts' . | head -20
# 1 ronde frontier (format yang dipakai):
# Q1 - <judul>: <pertanyaan>  -> Rekomendasi: <jawaban + alasan 1 baris>
```

## Prerequisites

None. The skill works on any plan or raw idea.

## Core Mechanic: Frontier Rounds

Map the plan as a design tree. The **frontier** is every decision whose
prerequisites are already settled — the questions you can ask NOW without
guessing at answers you haven't heard yet.

Work in **rounds**: ask the whole current frontier in one message, numbered,
each question carrying your recommended answer. Then wait. A question whose
answer depends on another question still open in this round belongs to a
LATER round, not this one.

Format each round like so:

```
❓ Q1 — <question title>: <question body, options if relevant>
➡️ Recommendation: <your recommended answer + one-line why>

❓ Q2 — <question title>: <question body>
➡️ Recommendation: <...>
```

Each answer reshapes the tree: settled decisions push the frontier outward
and unblock dependent questions. Recompute the frontier and ask the next
round.

**Facts are your job; decisions are the user's.** When a frontier question
needs a fact from the environment (codebase, filesystem, config, docs), find
it yourself with `search_files` / `read_file` / `terminal` — or dispatch a
subagent via `delegate_task` for a heavy exploration. Never ask the user for
anything you could look up. Don't block on an exploration: only the questions
downstream of it wait; ask the rest of the frontier now.

## Question Coverage (work these branches into the tree)

**Understanding** — the real goal and boundaries:
- What is the ACTUAL objective? What is explicitly IN and OUT of scope?
- What are the constraints (time, tech, team, budget)? Who are the users?

**Technical decisions** — for each architectural choice:
- "Why this approach and not X?" / "What happens if Y fails?"
- "What's the worst case?" / "How would you roll back?"
- Cross-reference the existing codebase; if the project already has a
  pattern for this, call it out.

**Edge cases:**
- "What happens if the user does Z?" / "What if dependency X goes down?"
- "What if volume is 100x expected?" / "What are the security implications?"

## Synthesis (when the frontier is empty)

1. Summarize ALL decisions in bullet points
2. List anything left open, and what is explicitly OUT of scope
3. Ask: "Aligned? Should I start implementing, or adjust anything?"

Do not act on the plan until the user confirms shared understanding.

## Pitfalls


- Mengajukan pertanyaan di luar urutan dependensi -> pertanyaan itu tebakan berkedok tanya; tunda ke ronde berikutnya.
- Melewati kode: menanyakan user hal yang ada di repo -> boros dan terlihat malas; cari sendiri dengan tool.
- Menerima "tidak tahu" sebagai jawaban final -> tawarkan opsi, trade-off, dan rekomendasi.
- Menulis kode saat interogasi -> hanya alignment; kode setelah lampu hijau eksplisit.
- Terlalu setuju -> tugasnya menemukan masalah; kalau semua tampak baik, periksa lebih keras.
- Tidak mengikuti bahasa user -> wawancara dalam bahasa yang dipakai user.
- Rekomendasi kosong -> tiap pertanyaan wajib punya rekomendasi + alasan singkat.
1. **Asking questions out of dependency order.** A question that depends on
   an unanswered question is a guess wearing a question mark. Keep it for a
   later round.
2. **Skipping the codebase.** Find facts in code with Hermes tools instead of
   asking the user.
3. **Accepting "I don't know" as final.** Suggest options, explain
   trade-offs, make a recommendation.
4. **Writing code during the interrogation.** Alignment only — code after the
   explicit green light.
5. **Being too agreeable.** Your job is to find problems. If everything looks
   fine, look harder.
6. **Not adapting to the user's language.** Interview in whatever language
   the user speaks.

## Verifikasi
- [ ] Every question in a round had all its prerequisites already settled
- [ ] Provided a recommendation with each question
- [ ] Explored the codebase for facts instead of asking the user
- [ ] Frontier empty (no branch silently assumed) before synthesizing
- [ ] Produced a clear summary of all decisions and open items
- [ ] Confirmed user alignment before stopping

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://github.com/mattpocock/skills — mekanik frontier-rounds `grilling` yang diadaptasi
- https://martinfowler.com/articles/designDead.html — kenapa keputusan desain harus diuji sebelum kode
