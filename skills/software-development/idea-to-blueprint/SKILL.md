---
name: idea-to-blueprint
description: "Use when a raw idea must become one markdown blueprint."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Idea to blueprint

Turn a raw product idea into one research-backed markdown blueprint (`<product>-blueprint.md`) with
decisions, PRD, architecture, epics, stories, acceptance criteria, and tests — ready for a coding
agent to execute one epic at a time.

## When to use

- Use when someone shares a product, app, bot or feature idea (even 2–3 lines) and wants a PRD, spec, backlog, epics, user stories, roadmap or MVP plan, even without saying "PRD".
- Use when the user wants deep web research, market research or competitor benchmarking before anything is built.
- Use when the user wants an architecture or tech-stack recommendation with justification and pinned versions, or code-quality and review standards for a new product.
- Use when the user asks for "a plan for Claude Code/Codex" that a coding agent can execute one epic at a time.
- Bukan untuk: me-review PRD yang sudah ada; membandingkan dua framework secara terisolasi; menulis
  satu potong copy UX; mengubah kode produk (pakai skill implementasi); memilih stack tanpa repo
  yang sudah ada.

## Alur

- **Decide, don't hedge.** "Use X or Y" pushes the decision onto an agent with less context than you have now. Make the call, record the alternatives and why they lost.
- Why this document has to be different
- Workflow
- Phase 0 — Intake
- Phase 1 — Deep research and benchmarking
- Phase 2 — Decision brief (checkpoint)
- Decision brief — <product name>
- Phase 3 — Write the blueprint
- Phase 4 — Lint and deliver
- Language convention
- Detecting the market from the message
- Guardrails that override everything else

### Alur kerja per fase

1. **Phase 0 — Intake.** Warm up first: run 2–5 quick searches on the idea so the questions are
   concrete ("I see three products in this space — A, B, C — which is closest to what you mean?").
   Ask only what changes the architecture, the personas, or the scope: a big product needs about
   10–15 questions, a single feature 3–6. Where an elicitation UI tool exists (tappable options),
   use it for closed questions; put open questions in prose right after.
2. **Phase 1 — Deep research and benchmarking.** Market, competitors, UX benchmarks (onboarding,
   empty states, error handling, accessibility norms), stack versions. Every external claim gets a
   `[VERIFIED …]`, `[ASSUMED …]`, `[STATED …]`, or `[UNKNOWN → OQ-nn]` tag.
3. **Phase 2 — Decision brief (checkpoint).** Present the brief; do not write a long document
   before the user confirms.
4. **Phase 3 — Write the blueprint.** Fill the template: personas, flows, screens, architecture
   drivers/style/boundaries, epics `## Epic nn — Title` (00 included), stories `### Enn-Snn — Title`
   with Acceptance Criteria, Edge cases, Tests, `AC-n`, persona `P<n>`, and Definition of Done.
5. **Phase 4 — Lint and deliver.** Run `lint_blueprint.py` until exit 0; save as
   `<product>-blueprint.md` under the outputs directory and present it with the file-presenting tool.

Referensi isi (wajib dibaca untuk bagian terkait):

- Personas, flows, screens, design direction → `references/design-minimal.md`
- UX writing and copy tables → `references/ux-writing-guide.md` (its Persian pack when users are Iranian)
- Architecture drivers, style decision, module boundaries, fitness functions, decision records → `references/architecture-decisions.md`
- Quality gate, review checklist, test-quality rules, metrics and anti-metrics → `references/code-quality-and-review.md`
- Edge-case register and per-story edge cases → `references/edge-case-catalog.md`
- Stories, acceptance criteria, tests, DoD → `references/stories-ac-tests.md`
- Session protocol and Epic 0 → `references/session-protocol.md` and the files in `assets/`

## Aturan kerja

- Prefer it over lighter PRD skills when research depth, rigor or zero hallucination matters.
- Do not use it to review an existing PRD, to compare two frameworks in isolation, or to write a single piece of UX copy.
- **Warm up first.** Run 2–5 quick searches on the idea so the questions are concrete instead of generic.
- **Ask only what changes the architecture, the personas, or the scope.**
- **G. UX benchmarks** — onboarding, empty states, error handling and accessibility norms from the best products in the space.
- **Decide the shape before the tools.** Architecture drivers → architecture style → technology. If a driver could not have changed the technology choice, the drivers are decoration.
- In a chat surface with file tools: save under the outputs directory as `<product>-blueprint.md`, present it with the file-presenting tool.
- **Chat and human-facing prose** (executive summary, research narrative, persona descriptions, rationale columns, risks): the user's language.
- Legal, tax and regulatory matters are flagged as Open Questions for a professional, never answered.
- Keep moderation and abuse-prevention specs at the level of *what the system does*; never write bypass logic or filter word-lists.
- Never fabricate a source, a version number, a competitor feature or a metric. `[UNKNOWN]` is always an acceptable answer; a confident wrong answer never is.

## Perintah kunci

```bash
# lint struktural blueprint (exit 0 = tanpa error)
python3 <this skill's folder>/scripts/lint_blueprint.py <path/to/blueprint.md>
python3 <this skill's folder>/scripts/lint_blueprint.py <path/to/blueprint.md> --strict

# cek cepat kontrak yang diwajibkan linter
grep -nE '^## Epic [0-9]{2} — ' <blueprint.md>
grep -nE '^### E[0-9]{2}-S[0-9]{2} — ' <blueprint.md>
grep -c '\[UNKNOWN → OQ-' <blueprint.md>
grep -nE 'TODO|TBD|FIXME|lorem' <blueprint.md>   # harus kosong
wc -l <blueprint.md>
```

```text
I want a Telegram bot that helps freelancers track invoices and nudges late clients.
Do the research, pick the stack, write me the PRD and epics so Codex can build it one epic at a time.
```

```text
An internal tool for our 12-person support team to tag and search customer emails from Gmail,
nothing fancy. Give me the full spec with acceptance criteria and tests.
```

## Jebakan

- **A. Understand the idea** — domain concepts, vocabulary (this becomes the Glossary), how the problem is solved today, adjacent regulation to flag (never legal advice).
- Legal, tax and regulatory matters are flagged as Open Questions for a professional, never answered.
- Keep moderation and abuse-prevention specs at the level of *what the system does*; never write bypass logic or filter word-lists.
- Never fabricate a source, a version number, a competitor feature or a metric. `[UNKNOWN]` is always an acceptable answer; a confident wrong answer never is.
- ❌ Don't skip the decision brief checkpoint before writing a long document.
- ❌ Don't fill a research gap with a plausible guess; route it to Open Questions.
- Needs web search to meet its no-hallucination bar. Without web access the blueprint is delivered with every external fact marked `[UNVERIFIED]` and a warning on the cover.
- Legal, tax and regulatory questions are flagged as Open Questions for a professional, never answered.
- **`[UNKNOWN]` tanpa `OQ-nn` adalah error lint.** Setiap ketidakpastian harus punya baris di Open
  Questions dan dirujuk balik `[UNKNOWN → OQ-01]`.
- **Tech Stack tanpa tag verifikasi gagal.** Baris tabel harus membawa `[VERIFIED]`, `[ASSUMED]`,
  `[STATED]`, atau `[UNVERIFIED]`; `[VERIFIED …]` harus merujuk ID sumber `S-nn` yang ada.
- **Epic 00 wajib ada**, begitu juga **Definition of Done** per epic; story tanpa AC/EDGE/TESTS dan
  `P<n>` akan ditolak linter.
- **Jangan menilai ulang PRD lama dengan skill ini**; alur masuknya adalah ide mentah.

## Rujukan

- references/architecture-decisions.md
- references/asli.md
- references/blueprint-template.md
- references/code-quality-and-review.md
- references/design-minimal.md
- references/edge-case-catalog.md
- references/intake-questions.md
- references/research-protocol.md
- scripts/lint_blueprint.py

## Sumber

- https://github.com/iniesohidham/idea-to-blueprint
- https://www.atlassian.com/agile/product-management/requirements
- https://adr.github.io/
- https://c4model.com

## Verifikasi

- Jalankan `scripts/lint_blueprint.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Uji kasus gagal: hapus sementara satu `**Definition of Done**` → linter harus exit 1 dengan pesan
  yang menyebut epic tersebut.
- `grep -nE 'TODO|TBD|FIXME' blueprint.md` harus kosong sebelum diserahkan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
