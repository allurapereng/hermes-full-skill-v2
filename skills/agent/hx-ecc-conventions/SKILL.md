---
name: ecc-conventions
description: 'Use when matching ECC repo commits, style and tests.'
vendor: impor-ecc
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# ecc-conventions

> Ditulis ulang dari `affaan-m/ECC` :: `.agents/skills/ecc-conventions/SKILL.md` (sumber asli).

# ECC Conventions

> Generated from [affaan-m/ECC](https://github.com/affaan-m/ECC) on 2026-03-20

## Overview

This skill teaches Claude the development patterns and conventions used in ECC.

## Tech Stack

- **Primary Language**: JavaScript
- **Architecture**: hybrid module organization
- **Test Location**: separate

## When to Use This Skill

Activate this skill when:
- Making changes to this repository
- Adding new features following established patterns
- Writing tests that match project conventions
- Creating commits with proper message format

## Commit Conventions

Follow these commit message conventions based on 500 analyzed commits.

### Commit Style: Conventional Commits

### Prefixes Used

- `fix`
- `test`
- `feat`
- `docs`

### Message Guidelines

- Average message length: ~65 characters
- Keep first line concise and descriptive
- Use imperative mood ("Add feature" not "Added feature")

*Commit message example*

```text
feat(rules): add C# language support
```

*Commit message example*

```text
chore(deps-dev): bump flatted (#675)
```

*Commit message example*

```text
fix: auto-detect ECC root from plugin cache when CLAUDE_PLUGIN_ROOT is unset (#547) (#691)
```

*Commit message example*

```text
docs: add Antigravity setup and usage guide (#552)
```

*Commit message example*

```text
merge: PR #529 — feat(skills): add documentation-lookup, bun-runtime, nextjs-turbopack; feat(agents): add rust-reviewer
```

*Commit message example*

```text
Revert "Add Kiro IDE support (.kiro/) (#548)"
```

*Commit message example*

```text
Add Kiro IDE support (.kiro/) (#548)
```

*Commit message example*

```text
feat: add block-no-verify hook for Claude Code and Cursor (#649)
```

## Architecture

### Project Structure: Single Package

This project uses **hybrid** module organization.

### Configuration Files

- `.github/workflows/ci.yml`
- `.github/workflows/maintenance.yml`
- `.github/workflows/monthly-metrics.yml`
- `.github/workflows/release.yml`
- `.github/workflows/reusable-release.yml`
- `.github/workflows/reusable-test.yml`
- `.github/workflows/reusable-validate.yml`
- `.opencode/package.json`
- `.opencode/tsconfig.json`
- `.prettierrc`
- `eslint.config.js`
- `package.json`

### Guidelines

- This project uses a hybrid organization
- Follow existing patterns when adding new code

## Code Style

### Language: JavaScript

### Naming Conventions

| Element | Convention |
|---------|------------|
| Files | camelCase |
| Functions | camelCase |
| Classes | PascalCase |
| Constants | SCREAMING_SNAKE_CASE |

### Import Style: Relative Imports

### Export Style: Mixed Style

*Preferred import style*

```typescript
// Use relative imports
import { Button } from '../components/Button'
import { useAuth } from './hooks/useAuth'
```

## Testing

### Test Framework

No specific test framework detected — use the repository's existing test patterns.

### File Pattern: `*.test.js`

### Test Types

- **Unit tests**: Test individual functions and components in isolation
- **Integration tests**: Test interactions between multiple components/services

### Coverage

This project has coverage reporting configured. Aim for 80%+ coverage.

## Error Handling

### Error Handling Style: Try-Catch Blocks

*Standard error handling pattern*

```typescript
try {
  const result = await riskyOperation()
  return result
} catch (error) {
  console.error('Operation failed:', error)
  throw new Error('User-friendly message')
}
```

## Common Workflows

These workflows were detected from analyzing commit patterns.

### Database Migration

Database schema changes with migration files

**Frequency**: ~2 times per month

**Steps**:
1. Create migration file
2. Update schema definitions
3. Generate/update types

**Files typically involved**:
- `**/schema.*`
- `migrations/*`

**Example commit sequence**:
```
feat: implement --with/--without selective install flags (#679)
fix: sync catalog counts with filesystem (27 agents, 113 skills, 58 commands) (#693)
feat(rules): add Rust language rules (rebased #660) (#686)
```

### Feature Development

Standard feature implementation workflow

**Frequency**: ~22 times per month

**Steps**:
1. Add feature implementation
2. Add tests for feature
3. Update documentation

**Files typically involved**:
- `manifests/*`
- `s

## When to Use

- Menulis commit/PR di repo bergaya ECC: Conventional Commits + prefix yang dipakai repo.
- Menambah fitur/test agar cocok dengan struktur single-package, import relatif, export campuran.
- Menjalankan workflow repo: migrasi database atau feature development end-to-end.

- Bukan untuk: proyek non-ECC atau stack TypeScript/React lain; pakai coding-standards / frontend-patterns.

## Alur kerja

1. Baca `package.json` dan struktur repo (single package, test terpisah di folder test).
2. Commit: `tipe(scope): pesan`; prefix yang berlaku di body (feat, fix, docs, refactor, test, chore, dll.).
3. Kode: JavaScript, import relatif (`./x`), export campuran (named/default), error handling try-catch.
4. Test: file `*.test.js`, tambah test untuk fitur yang diubah, jalankan suite sampai hijau.
5. Workflow DB migration / feature development: ikuti langkah di `## Common Workflows` body; commit terpisah untuk migrasi vs fitur.

## Perintah nyata

```bash
git log --oneline -20
node -e "const p=require('./package.json'); console.log(p.scripts)"
npm test
git commit -m "feat(api): add orders cursor pagination"
```

## Jebakan

- Prefix commit salah kapitalisasi atau pakai tipe yang tidak dipakai repo; cek `git log` dulu.
- Import alias/non-relatif melanggar konvensi; test harus di folder terpisah, bukan colocated.
- Jangan menyisipkan TypeScript ke repo JavaScript hanya karena kebiasaan proyek lain.
- Migrasi DB tanpa urutan rollback/backfill dapat merusak data lama; ikuti workflow body.

## Verifikasi

- `git log -1 --format='%s'` cocok pola `tipe(scope): ...` yang dipakai commit sebelumnya.
- `npm test` lulus; test baru gagal bila logika yang diuji dihapus (uji mutasi singkat).
- `git status` bersih dari file migrasi/test yang tidak dimaksud.

## Sumber

Sumber asli: `affaan-m/ECC` — `.agents/skills/ecc-conventions/SKILL.md`

- https://www.conventionalcommits.org/en/v1.0.0/
- https://github.com/affaan-m/ECC
- https://git-scm.com/docs/git-commit
- https://nodejs.org/api/test.html
