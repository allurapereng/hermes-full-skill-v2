---
name: hermes-skill-creator
description: 'Use when author, audit, and publish Hermes SKILL.md.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: development
---

# Hermes Advanced Skill Creator

Author, refactor, and audit `SKILL.md` procedure documents for Hermes — spec-accurate frontmatter, fixed section order, verified commands, shipped validator.

## When to Use

- The user asks to create, write, scaffold, refactor, split, or shrink a skill.
- The user pastes an existing `SKILL.md` (or a hub/tap skill) and asks for a review, audit, or "is this good?".
- A repeated workflow in this session is worth freezing into a reusable procedure (capture-once style).
- A skill misfires: never triggers, triggers too often, or the agent ignores half its steps — that is a trigger/shape defect, fix it here.
- Not for: adding an API-key-managed integration, binary/streaming handling, or logic that must execute byte-identically every run — that is a **tool**, say so in one line and offer the skill-shaped workaround if one exists.
- Bukan untuk: tool/integrasi ber-API key, streaming biner, atau eksekusi byte-identik; untuk skill pihak ketiga yang belum diaudit, jalankan dulu `references/audit-rubric.md`.

## Quick Reference

| Need | Call |
|---|---|
| List installed skills | `skills_list()` |
| Read a skill / its reference file | `skill_view(name)` / `skill_view(name, path)` |
| Create, patch, write_file, remove_file, delete a skill | `skill_manage` |
| Verify a doc claim before writing it | `web_extract` on the docs URL |
| Run validator / scaffolder | `terminal` |

| Task | Command |
|---|---|
| Scaffold | `sh ${HERMES_SKILL_DIR}/scripts/new_skill.sh <category> <slug>` |
| Lint | `python3 ${HERMES_SKILL_DIR}/scripts/validate_skill.py <skill-dir>` |
| Smoke test | `hermes chat --toolsets skills -q "Use the <slug> skill to do X"` |
| Publish to hub | `hermes skills publish skills/<slug> --to github --repo owner/repo` |
| Share a repo as tap | `hermes skills tap add owner/repo` |
| Enable repo-local skills | `hermes skills trust` |

The token above is `HERMES_SKILL_DIR` (written bare, without the dollar-brace) whenever it sits inside prose instead of a command.

Ground truth, re-read when a field or flag matters:
`https://hermes-agent.nousresearch.com/docs/developer-guide/creating-skills` ·
`https://hermes-agent.nousresearch.com/docs/user-guide/features/skills` ·
`https://agentskills.io/specification`

## Uji tembak router (wajib sebelum menyebut skill "lulus")

Skill yang selesai ditulis belum terbukti terpilih. Uji dengan 5 prompt pemicu + 3 prompt mirip lewat
`hermes -z "Sebutkan HANYA nama skill: <prompt>"`, lalu syarat lulus: ≥4/5 pemicu memilih skill itu DAN
0/3 prompt mirip memilihnya.

- **Cocokkan NAMA PENUH**, bukan potongan: `hx-web-audit-aksesibilitas` vs `web-performance-optimization` sama-sama
  mengandung "web", `hx-ci-gitlab-diagnosa` vs `ci-cd-and-automation` sama-sama mengandung "ci" — pencocokan potongan
  melaporkan lulus palsu pada prompt mirip.
- Prompt mirip harus dari kelas **tetangga** (XSS vs CRLF, subdomain takeover vs enumerasi subdomain, backup VPS vs
  bersihkan state), bukan parafrase dari pemicu sendiri.
- Bila gagal: perbaiki deskripsi + bagian `## When to use` (tambah baris "Bukan untuk: …"), ulangi sekali. Masih gagal
  → cabut dan tandai gagal, jangan menaikkan ambang.
- Deskripsi: satu baris berkutip tunggal, ≤60 karakter, diawali `Use when`, diakhiri titik — yang lebih panjang
  menggugurkan gate dan memotong index.

## Mengubah PoC / dork / temuan jadi skill

PoC mentah dan dork bukan skill. Sebelum menulis, wajib ada: (1) generalisasi kelas bug — mengapa terjadi, kondisi yang
harus ada; (2) prasyarat versi dan cara menyiapkan target; (3) prosedur bernomor dengan perintah ber-flag; (4) kriteria
bukti yang bisa dicek mesin (baris log, field JSON, selisih saldo); (5) jebakan; (6) satu contoh kerja di `references/`.

- Tanpa langkah (1) dan (4) hasilnya tempelan PoC — gugur walau aslinya jalan.
- Jalankan PoC/dork **minimal sekali** dan tempel keluaran asli ke `verification.md`; laporan `[PASS]`/status kode tanpa
  keluaran tidak dihitung.
- Dork yang tidak punya prosedur + target uji + kriteria bukti tetap jadi referensi dork (`references/` di skill target, ≤25 baris), bukan skill.
- Simpan `provenance.md`: URL, sha isi, lisensi kode, dan satu baris “apa yang diubah”. Lisensi non-MIT boleh bila
  skill ditulis ulang — tandai `GPL-SHAREALIKE` untuk sumber GPL dan cantumkan, jangan diamkan.

## Verifikasi
```sh
python3 /root/.hermes/skills/development/hermes-skill-creator/scripts/validate_skill.py ~/.hermes/skills/<category>/<slug>
```

Exit code `0` and no `[ERROR]` lines means: frontmatter parses, name matches the directory, description ≤60 chars, sections in order, every skill-dir path resolves to an existing file, no scanner-hostile patterns.

Then confirm it is actually live and triggerable. Resolve the name through the runtime list tool (`skills_list()`, filtering the result in code) rather than by grepping the CLI table — the table truncates long names with an ellipsis, so a full-slug lookup reports "not found" for an installed, enabled skill:

```sh
hermes chat --toolsets skills -q "Use the <slug> skill to <representative task>"
```

Done means: the skill appears in the list, `/<slug>` loads it, and the agent executes the Procedure without inventing steps.

- Jalankan `scripts/new_skill.sh` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Jebakan

- Deskripsi >60 karakter atau multi-baris menggugurkan gate dan memotong index; satu baris berkutip tunggal, diawali `Use when`, diakhiri titik.
- `name` wajib sama dengan nama direktori; path `${HERMES_SKILL_DIR}` di prosa ditulis tanpa `${}`.
- Jangan verifikasi lewat tabel CLI `hermes skills` — nama panjang terpotong elipsis; resolusi lewat `skills_list()` lalu filter di kode.
- Skill tanpa `## When to Use` atau tanpa `metadata.hermes` gagal `validate_skill.py`.
- PoC/dork mentah bukan skill: wajib prosedur bernomor, kriteria bukti yang bisa dicek mesin, dan contoh di `references/`.
- Uji router: 5 pemicu + 3 prompt tetangga, cocokkan nama skill penuh (bukan potongan kata).
- Bagian `## Verifikasi` ganda tidak menambah nilai; satu blok cukup.

## Sumber

- https://hermes-agent.nousresearch.com/docs/developer-guide/creating-skills
- https://hermes-agent.nousresearch.com/docs/user-guide/features/skills
- https://agentskills.io/specification

## Reference Files

| File | Contents |
|---|---|
| `references/frontmatter.md` | Every supported field, conditional-activation table, env vs config vs credential files |
| `references/audit-rubric.md` | Severity-ranked review checklist for auditing a pasted skill |
| `references/patterns.md` | Body shape, progressive disclosure, media directives, knowledge-base skills, anti-patterns |
| `references/publishing.md` | Placement, precedence, trust levels, taps, bundles, blueprints |
| `references/library-audit.md` | Auditing and consolidating a whole skills tree: inventory, SERAP/GABUNG/PERTAHANKAN/ARSIP, batch-repair invariants, report shape |

## Verifikasi

- Jalankan `scripts/new_skill.sh` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/pitfalls.md` — Pitfalls
- `references/procedure.md` — Procedure
