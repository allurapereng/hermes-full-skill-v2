---
name: skill-host-compat
description: 'Use when porting skills to Codex or Cursor hosts.'
vendor: impor-ecc
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# skill-host-compat

> Ditulis ulang dari `affaan-m/ECC` :: `.agents/skills/skill-host-compat/SKILL.md` (sumber asli).

# Skill Host Compatibility

Run the same host-compat gate CI uses on `skills/` before opening a skill PR.
The check is for Codex and Cursor copies, not Claude-only runtime quality.

## When to Use

- Adding or editing a skill under `skills/`.
- Copying a skill into `.agents/skills/` or `.cursor/skills/`.
- A review asks whether a skill is safe to install into Codex or Cursor.
- CI reports `validate-skill-host-compat.js` findings.
- Bukan untuk: menilai kualitas runtime skill di Claude (itu `skill-comply`),
  audit semua skill terpasang di `~/.claude/skills` (`skill-stocktake`), atau
  mencari skill yang sudah ada sebelum menulis baru (`skill-scout`).

## Core Concepts

Canonical skills live in `skills/`. Codex loads `.agents/skills/`. Cursor loads a
smaller `.cursor/skills/` subset. CONTRIBUTING documents that sync as manual.

`validate-skills.js` only checks that `SKILL.md` exists and that `name` /
`description` are usable YAML. `tests/ci/codex-skill-surface.test.js` only
sees `.agents/skills/`. This script is the cross-tree gate:

1. Claude-only substitutions in executable `bash` / `sh` / `zsh` fences
   (`$CLAUDE_SESSION_ID`, `$CLAUDE_SKILL_DIR`, `$CLAUDE_PLUGIN_ROOT`,
   `$CLAUDE_PROJECT_DIR`, `$ARGUMENTS`) fail. Codex leaves those tokens
   as literal text. In a Codex copy, rewrite `$CLAUDE_PROJECT_DIR` to
   `$(pwd)` or an explicit path.
2. A Codex copy may only use `name`, `description`, `metadata`, `license`, and
   `allowed-tools`. `origin: ECC` may stay on the canonical `skills/` copy
   and must be stripped on the Codex copy.
3. A skill listed in `agents/openai.yaml` that has a `skills/` directory must
   have `.agents/skills/<name>/`. Cursor copies are optional; when present,
   `name:` must match the directory.
4. CONTRIBUTING checklist items (When to Activate, Anti-Patterns, name
   matches directory, 500/800 line caps) warn. They fail only with
   `--strict-checklist`.

`validate-skills.js` frontmatter WARN default is unchanged (#1663).

## Alur kerja

1. Edit canonical `skills/<name>/SKILL.md` dulu; jangan sunting salinan host.
2. Jalankan gate: `node scripts/ci/validate-skill-host-compat.js` dari root repo.
3. Salin ke `.agents/skills/<name>/`; buang `origin`, `version`, `argument-hint`;
   izinkan hanya `name`, `description`, `metadata`, `license`, `allowed-tools`.
4. Ganti semua `$CLAUDE_*`/`$ARGUMENTS` di blok eksekusi dengan nilai yang
   di-resolve (`$(pwd)`, path eksplisit, atau parameter POSIX).
5. Jika ada salinan Cursor, pastikan `name:` sama dengan nama direktori.
6. Jalankan `--inventory` untuk melihat volume warning, lalu `--strict-checklist`
   bila CONTRIBUTING mewajibkan checklist bersih.
7. Baru buka PR; sebutkan keluaran gate di deskripsi.

## Perintah

```bash
# dari root repo upstream
node scripts/ci/validate-skill-host-compat.js
node scripts/ci/validate-skill-host-compat.js --inventory
node scripts/ci/validate-skill-host-compat.js --strict-checklist
```

Slash command:

```
$skill-host-compat
$skill-host-compat --inventory
```

Grep cepat sebelum gate (di salinan proyek ini):

```bash
rg -n '\$CLAUDE_|\$ARGUMENTS' skills/ -g 'SKILL.md'
rg -n '^((version|origin|argument-hint):)' .agents/skills/
```

## Anti-Patterns

Codex and Cursor projections must resolve Claude-only substitutions in executable blocks. Canonical Claude-scoped examples remain valid. POSIX `$1` and `${1}` parameters are ambiguous and require review rather than failing this gate. This fence is the
forbidden pattern; do not use these unresolved projection examples:

```bash
echo "$CLAUDE_SESSION_ID"
ls "$CLAUDE_SKILL_DIR"
node "$CLAUDE_PLUGIN_ROOT/scripts/setup.js" $ARGUMENTS
cd "$CLAUDE_PROJECT_DIR"
```

Do not add `version:` or `origin:` to a Codex copy under `.agents/skills/`.
Do not treat a passing `validate-skills.js` run as Codex-safe. Do not require
every `skills/` entry to have a Cursor copy.

## Best Practices

- Keep canonical `origin: ECC` if the CONTRIBUTING template calls for it.
- Drop `origin`, `version`, and `argument-hint` on the Codex copy.
- Show host-portable commands in bash fences (`npx`, `ecc`, or a resolved
  root). Rewrite `$CLAUDE_PROJECT_DIR` in Codex copies to `$(pwd)` or an
  explicit path. Keep valid Claude-scoped forms in canonical instructions; resolve host variables in the target projection.
- Run this script before `npm test` when the change is a new skill.
- Use `--inventory` to see checklist warning volume without failing the tree.

## Jebakan

- `validate-skills.js` lulus ≠ Codex-safe; ia hanya cek YAML `name`/`description`.
- `$CLAUDE_*` di blok eksekusi Codex jadi teks literal; tidak error di gate lokal,
  hanya gagal di gate host-compat.
- POSIX `$1`/`${1}` bukan pelanggaran otomatis; minta review, jangan hapus buta.
- Cursor copy opsional; jangan mewajibkan semua entri punya salinan Cursor.
- Jangan menambahkan `version:`/`origin:` ke salinan `.agents/skills/`.

## Related Skills

- `skill-comply` — runtime behavioral traces, not host-portability
- `skill-stocktake` — holistic audit of installed `~/.claude/skills`
- `skill-scout` — search existing skills before creating a new one

## Verifikasi

- Jalankan gate 2×; hasil harus stabil.
- Uji negatif: sisipkan `echo "$CLAUDE_SESSION_ID"` di salinan Codex; gate harus
  gagal (bukan lulus). Hapus setelah uji.
- Klaim selesai hanya setelah keluaran alat nyata diperiksa.
- Di VPS ini repo upstream belum tentu ada (`ls scripts/ci/validate-skill-host-compat.js`
  dulu); jika tidak ada, jangan mengklaim gate dijalankan — laporkan apa adanya.

## Sumber

- https://github.com/affaan-m/ECC
- https://developers.openai.com/codex/skills
- https://cursor.com/docs/context/rules

## Rujukan

- Sumber: `affaan-m/ECC` — `.agents/skills/skill-host-compat/SKILL.md`
