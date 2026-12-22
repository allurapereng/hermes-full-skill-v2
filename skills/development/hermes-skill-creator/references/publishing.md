# Placement, Trust, and Publishing

## Where it lives

| Tier | Path | For |
|---|---|---|
| Bundled | `skills/<category>/<slug>/` in the repo | broadly useful to nearly everyone |
| Official optional | `optional-skills/<category>/<slug>/` | official but niche or heavyweight; installs as `official/<category>/<name>` with built-in trust |
| Agent-local | `~/.hermes/skills/<category>/<slug>/` | your own and hub-installed skills |
| Redirected creation | `skills.create_dir` in `config.yaml` | shared brain dir, git-tracked skills repo |
| External | `skills.external_dirs` (e.g. `~/.agents/skills`) | skills shared with other agent CLIs |
| Project-local | `<repo>/.hermes/skills/` or `<repo>/.agents/skills/` | repo-owned procedures, vendored with the code |

Precedence: `project -> local (~/.hermes/skills) -> skills.create_dir -> external_dirs`.
The higher tier wins on every surface and the shadowed copy is logged. Two
*different* skills sharing a name inside one directory are never guessed between —
loading the bare name fails with `Ambiguous skill name ...: use one of a/one, b/two`.

Project skills need one-time consent: `hermes skills trust` (or `hermes skills trust ~/repo`),
revoked with `hermes skills untrust`, stored in `skills.trusted_project_dirs`.
They are scanned with the hub scanner on every content change; a `dangerous`
verdict quarantines the skill out of the index entirely. The curator and
agent-created skills never write into project or external directories.

## Publishing

```sh
hermes skills publish skills/<slug> --to github --repo owner/repo   # to the hub
hermes skills tap add owner/repo                                     # share a repo as a tap
```

Tap layout: `skills/<slug>/SKILL.md`. Installs copy `SKILL.md` plus exactly the
files it references under `references/`, `templates/`, `scripts/`, `assets/`,
`examples/` — unreferenced repo files are not copied. Hermes records source URL,
content hash, scanner version, findings, and timestamp in `skills/.hub/lock.json`.

Hermes also consumes direct GitHub identifiers (`openai/skills/k8s`), `skills.sh`
identifiers, and `/.well-known/skills/index.json` endpoints.

## Trust and scanning

Every hub install is scanned for data exfiltration, prompt injection, destructive
commands, and shell injection. Trust levels: `builtin` (ships with Hermes),
`official` (`optional-skills/`), `trusted` (openai/anthropics/huggingface skills
repos), `community`. Non-dangerous community findings can be overridden with
`--force`; `dangerous` verdicts stay blocked. An optional advisory NVIDIA
SkillEvaluator Tier 1 pass (PII, unicode smuggling, script lint, license, static
security) prints findings before the confirmation and never blocks; disable with
`skills.tier1_advisory: false`.

## Blueprints

A blueprint is an ordinary skill carrying `metadata.hermes.blueprint`. Installing
it registers a **suggested** cron job — scheduling is always opt-in:

```
/suggestions             # list pending
/suggestions accept 1    # create the cron job
/suggestions dismiss 1   # latched, never re-offered
/suggestions catalog     # add curated starter automations
```

Because it is a skill, it flows through search, scan, provenance, taps, and
publish unchanged. No new object type.

## Bundles

`~/.hermes/skill-bundles/<slug>.yaml` groups skills under one slash command:

```yaml
name: backend-dev
description: Backend feature work — review, test, PR.
skills:
  - github-code-review
  - test-driven-development
  - github-pr-workflow
instruction: |
  Always start with failing tests, then implement.
```

```sh
hermes bundles create backend-dev --skill github-code-review \
  --skill test-driven-development --skill github-pr-workflow -d "Backend feature work"
```

`skills` is the only required field. Ad-hoc stacking also works — up to five
leading `/skill` tokens in one message; parsing stops at the first token that is
not an installed skill, so `/ocr-and-documents ~/scan.pdf extract tables` is safe.

## Fleet hygiene

`hermes skills opt-out` stops future bundled seeding (nothing on disk is touched),
`--remove` additionally deletes only byte-identical unmodified bundled skills,
`hermes skills opt-in --sync` reverses it. `hermes profile create <name> --no-skills`
creates an agent that stays empty across updates.
