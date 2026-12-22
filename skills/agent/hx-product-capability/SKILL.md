---
name: product-capability
description: 'Use when product intent needs a capability contract.'
vendor: impor-ecc
version: 1.1.0
author: hermes
license: MIT
tags: [product, capability, constraints, handoff, ecc, planning]
triggers: [capability contract, product capability, PRD jadi constraint, handoff implementasi]
dependencies: [plan]
metadata:
  hermes:
    category: agent
    tags: [product, capability, constraints, handoff, ecc, planning]
    related_skills: [change-impact, plan-canvas, api-design]
---

# product-capability

> Ditulis ulang dari `affaan-m/ECC` :: `.agents/skills/product-capability/SKILL.md` (sumber asli).

# Product Capability

This skill turns product intent into explicit engineering constraints.

Use it when the gap is not "what should we build?" but "what exactly must be true before implementation starts?"

## When to Use

- A PRD, roadmap item, discussion, or founder note exists, but the implementation constraints are still implicit
- A feature crosses multiple services, repos, or teams and needs a capability contract before coding
- Product intent is clear, but architecture, data, lifecycle, or policy implications are still fuzzy
- Senior engineers keep restating the same hidden assumptions during review
- You need a reusable artifact that can survive across harnesses and sessions

Bukan untuk: menulis PRD dari nol, merancang arsitektur mendetail, atau menggantikan ADR/API spec — skill ini memaku constraint, bukan merancang solusi.

## Canonical Artifact

If the repo has a durable product-context file such as `PRODUCT.md`, `docs/product/`, or a program-spec directory, update it there.

If no capability manifest exists yet, create one using the template at:

- `docs/examples/product-capability-template.md`

The goal is not to create another planning stack. The goal is to make hidden capability constraints durable and reusable.

## Non-Negotiable Rules

- Do not invent product truth. Mark unresolved questions explicitly.
- Separate user-visible promises from implementation details.
- Call out what is fixed policy, what is architecture preference, and what is still open.
- If the request conflicts with existing repo constraints, say so clearly instead of smoothing it over.
- Prefer one reusable capability artifact over scattered ad hoc notes.

## Inputs

Read only what is needed:

1. Product intent
   - issue, discussion, PRD, roadmap note, founder message
2. Current architecture
   - relevant repo docs, contracts, schemas, routes, existing workflows
3. Existing capability context
   - `PRODUCT.md`, design docs, RFCs, migration notes, operating-model docs
4. Delivery constraints
   - auth, billing, compliance, rollout, backwards compatibility, performance, review policy

## Core Workflow

### 1. Restate the capability

Compress the ask into one precise statement:

- who the user or operator is
- what new capability exists after this ships
- what outcome changes because of it

If this statement is weak, the implementation will drift.

### 2. Resolve capability constraints

Extract the constraints that must hold before implementation:

- business rules
- scope boundaries
- invariants
- trust boundaries
- data ownership
- lifecycle transitions
- rollout / migration requirements
- failure and recovery expectations

These are the things that often live only in senior-engineer memory.

### 3. Define the implementation-facing contract

Produce an SRS-style capability plan with:

- capability summary
- explicit non-goals
- actors and surfaces
- required states and transitions
- interfaces / inputs / outputs
- data model implications
- security / billing / policy constraints
- observability and operator requirements
- open questions blocking implementation

### 4. Translate into execution

End with the exact handoff:

- ready for direct implementation
- needs architecture review first
- needs product clarification first

If useful, point to the next ECC-native lane:

- `project-flow-ops`
- `workspace-surface-audit`
- `api-connector-builder`
- `dashboard-builder`
- `tdd-workflow`
- `verification-loop`

## Output Format

Return the result in this order:

```text
CAPABILITY
- one-paragraph restatement

CONSTRAINTS
- fixed rules, invariants, and boundaries

IMPLEMENTATION CONTRACT
- actors
- surfaces
- states and transitions
- interface/data implications

NON-GOALS
- what this lane explicitly does not own

OPEN QUESTIONS
- blockers or product decisions still required

HANDOFF
- what should happen next and which ECC lane should take it
```

## Good Outcomes

- Product intent is now concrete enough to implement without rediscovering hidden constraints mid-PR.
- Engineering review has a durable artifact instead of relying on memory or Slack context.
- The resulting plan is reusable across Claude Code, Codex, Cursor, OpenCode, and ECC 2.0 planning surfaces.

## Alur kerja
1. Restate capability: siapa aktor, kapabilitas baru apa, outcome apa yang berubah.
2. Kumpulkan constraint: business rules, scope, invariant, trust boundary, data ownership, lifecycle, rollout/migrasi, failure/recovery.
3. Tulis kontrak: actors, surfaces, states & transitions, interface/data, security/billing/policy, observability, open questions.
4. Tandai yang belum pasti sebagai OPEN; jangan dikarang.
5. Tentukan handoff: siap implementasi / butuh architecture review / butuh klarifikasi produk.

## Perintah nyata
```bash
git grep -n -i "capability\|non-goal\|invariant" -- docs PRODUCT.md || true
ls docs/product 2>/dev/null || mkdir -p docs/product
test -f docs/product/capability-<slug>.md || printf '# Capability: <slug>\n' > docs/product/capability-<slug>.md
git status --short
```
Template asli: `docs/examples/product-capability-template.md` (buat manifest baru bila repo belum punya `PRODUCT.md` / `docs/product/`).

## Jebakan
- Mengarang product truth; lebih baik OPEN QUESTIONS daripada asumsi.
- Mencampur janji user-visible dengan detail implementasi.
- Tidak memisahkan policy tetap, preferensi arsitektur, dan yang masih terbuka.
- Menghaluskan konflik dengan constraint repo yang sudah ada.
- Menyalin banyak catatan ad hoc alih-alih satu artefak kapabilitas.

## Verifikasi
- Setiap constraint punya bukti (file/issue/keputusan) atau ditandai OPEN.
- Output memuat keenam blok: CAPABILITY, CONSTRAINTS, IMPLEMENTATION CONTRACT, NON-GOALS, OPEN QUESTIONS, HANDOFF.
- Review ulang 2×; tidak ada constraint baru tanpa status.

## Sumber
- https://github.com/affaan-m/ECC
- https://adr.github.io/
- https://en.wikipedia.org/wiki/Software_requirements_specification
