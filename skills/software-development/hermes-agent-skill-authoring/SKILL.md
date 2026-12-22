---
name: hermes-agent-skill-authoring
description: "Use when authoring SKILL.md files for Hermes repos."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Authoring Hermes-Agent Skills (in-repo)

## Overview

There are two places a SKILL.md can live:

1. **User-local:** `~/.hermes/skills/<maybe-category>/<name>/SKILL.md` — personal, not shared. Created via `skill_manage(action='create')`.
2. **In-repo (this skill is about this case):** `skills/<category>/<name>/SKILL.md` or `optional-skills/<category>/<name>/SKILL.md` inside the hermes-agent repo — committed, shipped with the package. Use `write_file` + `git add`. `skill_manage(action='create')` does NOT target this tree.

In-repo skills must meet the repo's **hardline authoring standards** (see AGENTS.md, "Skill authoring standards (HARDLINE)" — that section is the source of truth; this skill is the operational walkthrough). Reviewers reject PRs that violate them, so meeting them up front is cheaper than a salvage pass later.

## When to Use

- User asks you to add a skill "in this branch / repo / commit"
- You're committing a reusable workflow that should ship with hermes-agent
- You're editing an existing skill under `skills/` or `optional-skills/` (use `patch` for small edits, `write_file` for rewrites; `skill_manage` still works for patch on in-repo skills, but not for `create`)
- Don't use the in-repo rules below for personal skills in `~/.hermes/skills/` — those have their own (different) limits, see **Local (user-scoped) skills** at the end

- Bukan untuk: skill pribadi di `~/.hermes/skills/` (lihat `references/local-user-scoped-skills.md`), impor paket skill pihak ketiga (`references/mengimpor-paket-skill-pihak-ketiga.md`), atau memasang/men-debug Hermes sendiri (skill `hermes-agent`).

## Size Limits

- Full SKILL.md: ≤ 100,000 chars enforced (`MAX_SKILL_CONTENT_CHARS`), but target **~100 lines for a simple skill, ~200 for a complex one**. Peer skills sit at 8-14k chars.
- Bulky or branch-specific material goes in `references/*.md`, `templates/`, or `scripts/` — pointed to from SKILL.md, not inlined.
- Don't expect the model to inline-write parsers or non-trivial logic every call — ship a helper script in `scripts/` and reference it by path.

## Body Structure (modern section order)

```
# <Skill> Skill
2-3 sentence intro: what it does, what it doesn't do, dependency stance.

## When to Use          — bulleted triggers (+ "Don't use for:" counter-triggers)
## Prerequisites        — exact env vars, installs, API key sourcing
## How to Run           — canonical invocation through the `terminal` tool
## Quick Reference      — flat command list, no narration
## Procedure            — numbered steps, each with a checkable completion criterion
## Pitfalls             — known limits, things that look broken but aren't
## Editing Existing In-Repo Skills

- **Small fix:** `skill_manage(action='patch', ...)` works on in-repo skills, as does `patch`.
- **Major rewrite:** `write_file` the whole SKILL.md.
- **Supporting files:** `write_file` to `references/`, `templates/`, or `scripts/` under the skill dir.
- **Always commit** — in-repo skills are source, not runtime state. Re-run the docs generator when frontmatter changed.

## Perintah

Validasi frontmatter sebelum commit (hardline: description ≤60 char, diakhiri titik, `platforms` ada):

```python
python3 - <<'PY'
import re, pathlib, yaml
p = pathlib.Path("skills/<category>/<name>/SKILL.md")
t = p.read_text()
assert t.startswith("---"), "frontmatter harus mulai byte 0"
m = re.search(r"\n---\s*\n", t[3:])
fm = yaml.safe_load(t[3:m.start()+3])
assert fm.get("name") and fm.get("description") and fm.get("platforms")
assert len(fm["description"]) <= 60, len(fm["description"])
assert fm["description"].endswith(".")
assert len(t) <= 100_000, len(t)
print(fm["name"], len(fm["description"]), "chars ok")
PY
```

Jalankan tes skill dan regenerasi dokumentasi:

```bash
pytest tests/skills/test_<skill>_skill.py -q
scripts/run_tests.sh
python3 scripts/generate-skill-docs.py
git add skills/<category>/<name>/SKILL.md tests/skills/test_<skill>_skill.py
```

Setelah mengubah frontmatter, cek daftar skill memuat satu entri untuk slug itu (bukan dua):

```bash
grep -rn "<skill-name>" docs/ | wc -l
```

## Jebakan

- `description` 61 karakter → reviewer menolak; hitung dengan `len()`, jangan kira-kira.
- `description` dengan `: ` tanpa kutip → YAML rusak dan skill hilang dari daftar tanpa error.
- Material panjang (tabel besar, parser) ditulis inline; pindahkan ke `references/`, `templates/`, atau `scripts/` lalu tunjuk dari SKILL.md.
- `related_skills` menyebut skill yang tidak ada di repo → tautan mati saat docs dibangkitkan.
- Path lokal mesin (`/home/<user>/...`) masuk ke teks skill; pakai path relatif repo.
- Lupa regenerasi docs setelah frontmatter berubah → sidebar punya entri ganda atau slug basi.
- `skill_view`/`skills_list` tidak melihat skill baru di sesi yang sama (loader di-cache); itu normal, bukan bug.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references

- `references/required-frontmatter.md` — Required Frontmatter
- `references/local-user-scoped-skills.md` — Local (user-scoped) skills
- `references/mengimpor-paket-skill-pihak-ketiga.md` — Mengimpor paket skill pihak ketiga
- `references/decide-the-tier-first-bundled-vs-optional.md` — Decide the Tier First: Bundled vs Optional

## Rujukan lanjutan

- `references/workflow.md`
- `references/verification-checklist.md`
- `references/verification-how-to-prove-the-skill-worked.md`
- `references/common-pitfalls.md`
- `references/tests-and-docs-required-for-repo-skills.md`
- `references/platform-gating-audit-don-t-trust.md`
- `references/writing-quality-principles.md`

## Sumber

- https://hermes-agent.nousresearch.com/docs/developer-guide/creating-skills — panduan resmi menulis skill (frontmatter, struktur, tes).
- https://hermes-agent.nousresearch.com/docs/user-guide/features/skills — cara loader menemukan dan memuat skill.
- https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills — pola skill + progressive disclosure dari Anthropic.
- https://github.com/NousResearch/hermes-agent — pohon `skills/`, `optional-skills/`, `tests/skills/`.
