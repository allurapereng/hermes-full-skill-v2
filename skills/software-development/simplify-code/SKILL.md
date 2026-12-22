---
name: simplify-code
description: "Use when parallel 4-agent cleanup of recent code changes."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Simplify Code — Parallel Review & Cleanup

Review your recent code changes with four focused reviewers running in
parallel, aggregate their findings, and apply the fixes worth applying.

**This is a cleanup pass, not a bug hunt.** You are improving the quality of
code that already works — removing duplication, flattening needless
complexity, cutting waste, and deepening band-aid fixes. Do not go hunting
for correctness bugs here; that's what `requesting-code-review` is for.

**Core principle:** Four narrow reviewers beat one broad reviewer. Each one
deeply searches the codebase for a single class of problem — reuse, quality,
efficiency, altitude — without diluting its attention across all four. They
run concurrently, so you pay the latency of one review, not four.

## Pemicu

- Pengguna bilang "simplify", "simplify my changes", "clean up my changes", atau "/simplify".
- "review my recent changes" dalam konteks merapikan kode yang sudah jalan.
- Ada modifier: fokus (`reuse`/`quality`/`efficiency`/`altitude`), dry-run ("just report"), atau scope ("last commit", "staged", path).

**Bukan untuk:** mencari bug (`requesting-code-review`); review PR orang lain di GitHub (`github`); membersihkan repo asing yang belum dibaca.

## When to Use

Trigger this skill when the user says any of:

- "simplify" / "simplify my changes" / "simplify these changes"
- "review my code" / "review my recent changes" / "clean up my changes"
- "/simplify" (if they're carrying the Claude Code habit over)

Optional modifiers the user may add — honor them:

- **Focus:** "simplify focus on efficiency" → run only the efficiency reviewer
  (or weight the aggregation toward it). Recognized focuses: `reuse`,
  `quality` (also accepts `simplification`), `efficiency`, `altitude`.
- **Dry run:** "simplify but don't change anything" / "just report" → run the
  four reviewers, present findings, apply NOTHING. Ask before applying.
- **Scope:** "simplify the last commit" / "simplify staged" / "simplify
  src/foo.py" → narrow the diff source accordingly (see Phase 1).

Do NOT auto-run this after every edit or tack it onto the end of unrelated
tasks. It costs four subagents' worth of tokens — invoke it only when the
user explicitly asks.


## Pitfalls

- **Don't fan out wider than 4.** More reviewers means more cost and more
  conflicting suggestions to reconcile, not better coverage. The four
  categories cover the space.
- **Give the WHOLE diff to each reviewer.** Splitting the diff across reviewers
  defeats the design — cross-file duplication and N+1s only show up with the
  full picture.
- **Reviewers search, they don't guess.** A reuse finding with no pointer to
  the existing utility ("there's probably a helper for this") is noise. Require
  `file:line` evidence; drop findings that lack it.
- **Apply ≠ rewrite.** This is cleanup of the user's recent changes, not a
  license to refactor the whole module. Keep edits scoped to what the diff
  touched plus the minimal surrounding change a fix requires. Altitude
  findings are the exception that proves the rule: when the right fix is
  deeper than the diff, FLAG it — don't unilaterally rebuild the shared
  mechanism inside a cleanup pass.
- **Don't drift into bug-hunting.** If a reviewer surfaces a genuine
  correctness bug, report it prominently — but as a separate "found a bug"
  note, not folded into cleanup fixes. Correctness review is a different
  pass with different verification standards.
- **Respect project conventions.** If the repo has AGENTS.md / CLAUDE.md /
  HERMES.md or a linter config, fold those rules into the reviewer prompts so
  suggestions match house style instead of fighting it.
- **Large diffs blow context.** If the diff is huge, scope it down before
  delegating — four subagents each carrying a 5000-line diff is expensive and
  may truncate.
- **Over-trusting dead code tools.** `knip`, `ts-prune`, and `depcheck` flag
  exports that ARE used dynamically (string-based imports, reflection). Always
  grep for the symbol name before removing — a clean tool report is not proof.
- **Renaming without checking public contracts.** Export names, API route
  paths, DB column names, and config keys are contracts — even if the name is
  bad, renaming breaks consumers. Tag public-contract changes as RISKY; never
  auto-rename them.
- **Removing "unnecessary" error handling.** An empty catch block or ignored
  error might be intentional — the error is expected and benign in that
  context. Flag it, don't remove it; let the human decide.
- **Not every special case is a band-aid.** Compat shims, staged migrations,
  and isolation layers around vendored code look like altitude violations but
  are deliberate design. Check `git blame` and surrounding comments before
  flagging; when the intent is unclear, mark `confidence: low`.

## Related

If your install has the `subagent-driven-development` skill (optional), it
covers the complementary case: parallel review *during* implementation, per
task. This skill is the standalone *after-the-fact* cleanup pass. Use
`requesting-code-review` for the pre-commit security/quality gate — that's
the bug hunt; this is the cleanup.

## Detail references
- `references/the-process.md` — The Process

## Alur kerja

1. Tentukan sumber diff: default working tree, atau `--cached`, `HEAD~1`, atau path dari permintaan.
2. Ukur diff; kalau besar (>15k karakter), persempit dulu.
3. Bagi ke 4 reviewer paralel: reuse, quality, efficiency, altitude — masing-masing menerima diff utuh.
4. Minta temuan ber-`file:line`; buang temuan tanpa bukti.
5. Agregasi + dedupe; pisahkan temuan bug ke catatan tersendiri.
6. Terapkan yang layak, tetap dalam batas diff; hormati AGENTS.md/CLAUDE.md/linter.
7. Verifikasi dengan test/lint; untuk dry-run jangan ubah apa pun.

## Perintah nyata

```bash
git diff --stat
git diff > /tmp/simplify.patch && wc -l /tmp/simplify.patch
git diff --name-only
git diff --cached --stat
npm test -- --runInBand
ruff check .
```

## Jebakan

Daftar lengkap ada di bagian Pitfalls di atas; yang paling sering kena:

- Fan-out >4 tidak menambah cakupan, hanya biaya dan konflik.
- Jangan pecah diff antar reviewer; duplikasi lintas file baru terlihat dengan diff utuh.
- Reuse finding tanpa penunjuk utilitas (file:line) = noise.
- Apply ≠ rewrite; temuan altitude lebih baik ditandai daripada dibangun ulang.
- Bug nyata dilaporkan terpisah, jangan dibungkus jadi cleanup.
- Alat dead-code (knip/ts-prune/depcheck) bisa salah untuk import dinamis; grep nama simbol dulu.
- Rename yang menyentuh kontrak publik = RISKY, jangan auto.
- Error handling "tidak perlu" bisa sengaja; tandai, jangan hapus.

## Verifikasi

- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.

## Sumber

- https://git-scm.com/docs/git-diff — memilih sumber diff (working tree, `--cached`, `HEAD~1`)
- https://docs.claude.com/en/docs/claude-code/sub-agents — pola subagent paralel untuk review
- https://knip.dev/ — deteksi export/file tak terpakai (dan batasannya)
