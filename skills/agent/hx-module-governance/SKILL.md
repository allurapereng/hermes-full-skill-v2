---
name: module-governance
description: "Use when a module needs local rules and contracts."
version: 2.0.0
author: hermes
license: MIT
vendor: impor-ecc
tags: [agent, architecture, modules, ddd, governance, documentation]
triggers: ["new business module", "module boundaries", "local AGENTS.md", "CONTEXT.md module", "bounded context rules", "module responsibility change"]
dependencies: ["repo dengan AGENTS.md/CLAUDE.md", "skill docs-governance (audit script)", "git"]
metadata:
  hermes:
    category: agent
    related_skills: ["hx-docs-governance", "hx-context-and-decisions", "hx-change-impact"]
---

# module-governance

> Badan ECC dipulihkan (salinan lama terpotong di perintah audit). `scripts/audit-docs.py` berasal dari skill docs-governance.

## When to use

- Mengimplementasikan modul bisnis baru, walau pengguna tidak menyebut nama skill ini.
- Mendokumentasikan modul yang sudah ada atau mempertahankan perubahan tanggung jawab yang sudah dikonfirmasi.
- Perubahan modul butuh instruksi lokal dan pointer pengetahuan kanonik.
- **Bukan untuk:** bug biasa, perubahan styling, refactor internal tanpa perubahan batas, atau komponen/direktori baru yang mewarisi konvensi induk; audit/diskusi desain saja (laporkan tanpa membuat berkas).

## Langkah kerja

1. Temukan batas dulu: baca instruksi proyek/induk, peta dokumen, requirement, kode, kontrak. Direktori saja bukan bukti bounded context.
2. Untuk perubahan batas yang sudah ada, jalankan `hx-change-impact` dulu (tetap read-only sampai diizinkan).
3. Pisahkan aturan global (proyek) dari lokal: `AGENTS.md` lokal hanya tanggung jawab, kepemilikan state, pointer antarmuka publik, titik verifikasi.
4. Pakai ulang pemilik pengetahuan yang ada: glossary/context, ADR, kontrak antarbatas, navigasi docs — jangan salin isinya.
5. Tulis hanya catatan yang diizinkan; jangan buat berkas kosong demi kuota dua-berkas.
6. Verifikasi makna + link: bandingkan klaim dengan kode/kontrak/test; resolve link dari direktori dokumen; jalankan audit `--scope modules --module <dir>`.

## Module Governance

Connect module-level working rules to existing domain language, contracts, and
decisions. This is an orchestration skill, not a second DDD methodology or an
automatic documentation generator.

### When to Activate

- The user asks to implement a new business module, without needing to name this skill.
- The user asks to document an existing module or maintain a confirmed responsibility change.
- An authorized module change needs local instructions and canonical knowledge pointers.

Do not start setup for an ordinary bug, styling change, internal refactor with
unchanged boundaries, or a new directory/UI component that simply inherits
parent conventions. For design discussion or an audit alone, inspect and report
without creating files. Intent-based selection is not a background hook and
does not grant permission for unrelated code, commits, pushes, or business choices.

### How It Works

#### 1. Discover the boundary before creating documents

Read applicable project and ancestor harness instructions, the existing map,
requirements, relevant code, and contracts. Identify the module's responsibilities,
non-responsibilities, state ownership, and actual consumers. Directory names alone
do not establish a bounded context. Surface material ambiguities instead of
inventing business rules.

For an existing boundary change, use `change-impact` first. Its read-only and
authorization constraints still apply; do not run an unrelated development workflow.

#### 2. Separate project-wide rules from local rules

The project-level instruction source owns global constraints, module navigation,
and cross-module collaboration. A local `AGENTS.md` owns only additional module
constraints: responsibilities, state ownership, public-interface pointers, and
verification entry points. Local rules cannot waive project-wide constraints.

Reuse an established `CLAUDE.md` or other active harness surface instead of
forcing a rename or maintaining two copies. If parent instructions already
cover the module and no local rule is missing, link that source and do not create
a redundant local file. Follow an existing explicit local-entrypoint requirement.
Do not claim that a harness automatically loads every nested instruction file.

#### 3. Reuse the existing knowledge owners

| Information | Existing ECC owner |
|---|---|
| Stable terminology and concept relationships | `context-and-decisions`, using the existing glossary or context role |
| Hard-to-reverse decisions and rationale | `architecture-decision-records`, through the existing context handoff |
| Cross-boundary machine-checkable interfaces | `contract-first` |
| Documentation navigation and lifecycle | `living-docs-governance` |
| Affected consumers and boundary-change evidence | `change-impact` |

Load the applicable skill when its work is needed; do not duplicate its method
here. Keep terminology in the relevant existing `CONTEXT.md` or equivalent,
not in AGENTS. Frontend and backend in the same business context can share that
glossary; UI-specific working rules may be local without creating a glossary per
page. Reuse existing contracts and ADRs by reference, not by copying their bodies.

#### 4. Maintain only the authorized records

Within the user's requested module work, update the smallest missing local rules
and confirmed context entries. Use `living-docs-governance` for affected navigation
and lifecycle updates, retaining its approval requirement for new top-level
artifacts. Do not create empty files to meet a two-file quota. When implementation
does not yet exist, label the boundary as confirmed design with code unverified;
do not declare documentation/code consistency from prose alone.

#### 5. Verify both meaning and links

Compare each claimed owner, interface, and constraint with code, canonical
contracts, and executable evidence. Report contradictions for owner resolution;
do not rewrite the rules merely to match an accidental implementation.

Resolve relative links from **each referencing document's directory**, not the
terminal working directory. Resolve the installed `docs-governance` skill path
and run its existing read-only link check as an agreed verification step:

```bash
python3 <docs-governance-skill>/scripts/audit-docs.py --root <repository> --scope modules --module <module-directory>
```

Confirm that the audit scanned the changed local instructions, context, and
navigation; check its link results and exit code. Fix broken references and rerun,
without creating empty targets. If the script is unavailable or excludes a target,
report that target as unverified. A passing business test does not prove links are
correct, and an existing same-named file may still be the wrong knowledge owner.

### Examples

- **“Implement an inventory module.”** Inspect existing boundaries; add local
  rules only for genuinely new constraints; reuse the domain glossary and API
  contract; link them from existing navigation; verify code and source-relative links.
- **“Should payments become a separate module?”** Explain boundary options and
  evidence without writing files or treating the discussion as implementation approval.
- **“Fix the inventory badge color.”** Read applicable instructions and fix the
  requested UI behavior; do not generate AGENTS, CONTEXT, or ADR documents.
- **“Audit module documentation.”** Use the existing read-only audit and semantic
  review; a missing local file is not by itself permission to create one.

### Anti-Patterns

- A mandatory AGENTS/CONTEXT pair for every directory or frontend page.
- Duplicating global constraints, glossary definitions, contracts, or ADR rationale.
- Treating documentation checks as proof of completed business implementation.
- Installing hooks or asserting automatic nested-file loading without real harness wiring.

### Delivery

Report canonical record paths, their project/module scope, actual changes,
verification evidence, and unresolved ownership questions. Module governance
delivers working rules and knowledge entry points, not a complete DDD conversion.

### Related Skills

- `context-and-decisions`
- `architecture-decision-records`
- `contract-first`
- `change-impact`
- `living-docs-governance`
- `docs-governance`

## Contoh

```bash
python3 <docs-governance-skill>/scripts/audit-docs.py --root . --scope modules --module src/inventory
```

Struktur minimal lokal: `src/inventory/AGENTS.md` (aturan tambahan + pointer) dan glossary di `CONTEXT.md` yang sudah ada di level proyek/bounded context.

## Edge case

| Gejala | Penanganan |
|---|---|
| `CLAUDE.md` sudah ada | Pakai itu sebagai permukaan instruksi aktif; jangan rename atau buat dua salinan. |
| Instruksi induk sudah mencakup modul | Tautkan sumber itu; jangan buat AGENTS.md lokal baru. |
| Belum ada kode implementasi | Tandai sebagai desain terkonfirmasi dengan kode belum terverifikasi. |
| Instruksi lokal bertentangan dengan proyek | Aturan lokal tidak boleh mengalahkan aturan proyek; naikkan ke pemilik. |
| Klaim harness auto-load | Jangan mengklaim semua berkas instruksi bersarang otomatis dimuat tanpa wiring nyata. |
| Dokumentasi ≠ implementasi | Cek kontrak dan test yang dapat dieksekusi; prose bukan bukti. |

## Guardrail

- Jangan mengklaim izin untuk perubahan kode, commit, push, atau keputusan bisnis di luar permintaan.
- Jangan duplikat glossary/ADR/kontrak — referensikan.
- Jangan pasang hook atau mengklaim pemuatan otomatis tanpa wiring nyata.
- Jangan tulis ulang aturan agar cocok dengan implementasi yang kebetulan salah; laporkan kontradiksi.

## Kriteria selesai

- [ ] Batas modul, pemilik aturan, dan pointer pengetahuan tercatat di berkas yang tepat.
- [ ] Audit link `--scope modules` dijalankan (atau alasan tidak bisa dijalankan dilaporkan).
- [ ] Kontradiksi klaim vs kode/kontrak dilaporkan dengan path; pertanyaan kepemilikan tersisa disebut.

## Sumber

- https://raw.githubusercontent.com/affaan-m/ECC/main/.agents/skills/module-governance/SKILL.md — SKILL.md ECC asal
- https://github.com/kamilbaczek/Modular-monolith-by-example — Contoh modular monolith & batas modul
- https://github.com/mcollina/modular_monolith — Pola modular monolith (Node)
