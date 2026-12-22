---
name: agent-sort
description: 'Use when sorting repo skills into DAILY and LIBRARY.'
vendor: impor-ecc
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# agent-sort

> Ditulis ulang dari `affaan-m/ECC` :: `.agents/skills/agent-sort/SKILL.md` (sumber asli).

# Agent Sort

Use this skill when a repo needs a project-specific ECC surface instead of the default full install.

The goal is not to guess what "feels useful." The goal is to classify ECC components with evidence from the actual codebase.

## When to Use — kapan dipakai

- Repo hanya butuh subset ECC; instal penuh terlalu berisik.
- Butuh klasifikasi DAILY vs LIBRARY yang bisa diaudit dengan bukti grep, bukan selera.
- Repo sudah drift ke bahasa/aturan/hook yang salah dan perlu install plan bersih.
- Bukan untuk: menginstal skill (`skill-installer`), menulis skill baru (`skill-creator`), atau memilih model/agen.

## Non-Negotiable Rules

- Use the current repository as the source of truth, not generic preferences
- Every DAILY decision must cite concrete repo evidence
- LIBRARY does not mean "delete"; it means "keep accessible without loading by default"
- Do not install hooks, rules, or scripts that the current repo cannot use
- Prefer ECC-native surfaces; do not introduce a second install system

## Outputs

Produce these artifacts in order:

1. DAILY inventory
2. LIBRARY inventory
3. install plan
4. verification report
5. optional `skill-library` router if the project wants one

## Classification Model

Use two buckets only:

- `DAILY`
  - should load every session for this repo
  - strongly matched to the repo's language, framework, workflow, or operator surface
- `LIBRARY`
  - useful to retain, but not worth loading by default
  - should remain reachable through search, router skill, or selective manual use

## Evidence Sources

Use repo-local evidence before making any classification:

- file extensions
- package managers and lockfiles
- framework configs
- CI and hook configs
- build/test scripts
- imports and dependency manifests
- repo docs that explicitly describe the stack

Useful commands include:

```bash
rg --files
rg -n "typescript|react|next|supabase|django|spring|flutter|swift"
cat package.json
cat pyproject.toml
cat Cargo.toml
cat pubspec.yaml
cat go.mod
```

## Parallel Review Passes

If parallel subagents are available, split the review into these passes:

1. Agents
   - classify `agents/*`
2. Skills
   - classify `skills/*`
3. Commands
   - classify `commands/*`
4. Rules
   - classify `rules/*`
5. Hooks and scripts
   - classify hook surfaces, MCP health checks, helper scripts, and OS compatibility
6. Extras
   - classify contexts, examples, MCP configs, templates, and guidance docs

If subagents are not available, run the same passes sequentially.

## Core Workflow

### 1. Read the repo

Establish the real stack before classifying anything:

- languages in use
- frameworks in use
- primary package manager
- test stack
- lint/format stack
- deployment/runtime surface
- operator integrations already present

### 2. Build the evidence table

For every candidate surface, record:

- component path
- component type
- proposed bucket
- repo evidence
- short justification

Use this format:

```text
skills/frontend-patterns | skill | DAILY | 84 .tsx files, next.config.ts present | core frontend stack
skills/django-patterns   | skill | LIBRARY | no .py files, no pyproject.toml       | not active in this repo
rules/typescript/*       | rules | DAILY | package.json + tsconfig.json            | active TS repo
rules/python/*           | rules | LIBRARY | zero Python source files             | keep accessible only
```

### 3. Decide DAILY vs LIBRARY

Promote to `DAILY` when:

- the repo clearly uses the matching stack
- the component is general enough to help every session
- the repo already depends on the corresponding runtime or workflow

Demote to `LIBRARY` when:

- the component is off-stack
- the repo might need it later, but not every day
- it adds context overhead without immediate relevance

### 4. Build the install plan

Translate the classification into action:

- DAILY skills -> install or keep in `.claude/skills/`
- DAILY commands -> keep as explicit shims only if still useful
- DAILY rules -> install only matching language sets
- DAILY hooks/scripts -> keep only compatible ones
- LIBRARY surfaces -> keep accessible through search or `skill-library`

If the repo already uses selective installs, update that plan instead of creating another system.

## Alur kerja

1. Kumpulkan bukti stack: ekstensi file, lockfile, config framework, CI/hook, script build/test, dependency.
2. Bangun tabel evidence per komponen: path, tipe, bucket usulan, bukti repo, justifikasi singkat.
3. Putuskan DAILY hanya bila repo jelas memakai stack itu dan komponen membantu tiap sesi; sisanya LIBRARY.
4. Terjemahkan ke install plan: skill DAILY → `.claude/skills/`, rules sesuai bahasa, hook hanya yang kompatibel OS.
5. Verifikasi plan terhadap bukti (hitung file/stack) lalu tulis laporan verifikasi; opsional router `skill-library`.

## Perintah

```bash
rg --files | sed 's/.*\.//' | sort | uniq -c | sort -rn | head -20
ls package.json pyproject.toml Cargo.toml go.mod pubspec.yaml 2>/dev/null
rg -l "from ['\"]react" -g '*.ts' | wc -l
rg -n "typescript|react|next|supabase|django|spring|flutter|swift" --glob '!node_modules'
ls .claude/skills 2>/dev/null | wc -l
```

## Jebakan

- Klasifikasi tanpa bukti repo; hasilnya selera, bukan sort.
- LIBRARY bukan delete — tetap harus bisa dicari/dipakai selektif.
- Menginstal hook/script yang tidak kompatibel OS atau runtime repo.
- Memperkenalkan sistem install kedua; utamakan surface ECC-native.
- Promosi DAILY karena 'mungkin berguna nanti' — itu definisi LIBRARY.
- Lupa menghitung overhead context; terlalu banyak DAILY mengalahkan tujuan sort.
- Tidak mengulang sort setelah stack repo berubah.

## Verifikasi

- Setiap baris DAILY menyebut bukti konkret (file/statistik), bukan opini.
- Jumlah komponen di DAILY + LIBRARY sama dengan total kandidat; tidak ada yang hilang.
- Cek plan tidak memasang hook/rules untuk bahasa yang tidak ada di repo.

## Sumber

- https://github.com/affaan-m/ECC
- https://code.claude.com/docs/en/skills
