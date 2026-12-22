# Procedure

## Procedure

1. **Decide skill vs tool.** One line verdict, then move. Skill = instructions + shell + existing tools, no baked-in auth. Tool = API-key plumbing, deterministic execution, binary/streaming data.
2. **Ask at most two questions**, and only if the answer changes the artifact: trigger conditions, target platform, whether a secret is involved. Otherwise state the assumption in one line and build.
3. **Verify every command you plan to write.** Any `hermes` subcommand, CLI flag, frontmatter key, or tool name you are not certain of gets checked with `web_extract` against the docs above. Invented commands are the single most common defect.
4. **Pick placement and slug.** `<category>/<skill-slug>/`, category lowercase single word (`research`, `devops`, `productivity`, `mlops`, `development`). Slug matches `^[a-z][a-z0-9_-]*$` and equals the `name` field and the directory name.
5. **Scaffold:** `sh ${HERMES_SKILL_DIR}/scripts/new_skill.sh <category> <slug>` — creates the dir and a filled template. Pass a third argument to target a skills root other than `~/.hermes/skills`.
6. **Write frontmatter minimal and valid.** `name`, `description` (≤60 chars, states the trigger not the mechanism), `version`, `author`, `license`. Add `platforms` only when genuinely OS-bound. Secrets go in `required_environment_variables`, non-secret paths/preferences in `metadata.hermes.config`, OAuth/service-account files in `required_credential_files`. Full field reference and the conditional-activation truth table: `skill_view("hermes-skill-creator", "references/frontmatter.md")`.
7. **Write the body in fixed order:** `# Title` then intro sentence, then `## When to Use`, `## Quick Reference`, `## Procedure`, `## Pitfalls`, `## Verification`. Common path first, edge cases last.
8. **Push depth into `references/<topic>.md`** once the body nears ~24k chars. Name reference files by topic and extend them in place; keep the count under ~60.
9. **Ship parsers as files.** XML/JSON parsing, scoring, retry logic goes to `scripts/`, invoked by absolute path through the skill-dir token. Never let the agent write the parser inline each run.
10. **Create the files with `skill_manage`** (`create`, then `write_file` for each script/reference). New skills land in `~/.hermes/skills/` or `skills.create_dir`; existing skills are patched where they already live.
11. **Lint, then smoke test:** run the validator, then load the skill with its slash command `/<slug>` and watch whether the agent follows the steps without improvising.
11b. **Auditing or consolidating an existing library** (not a single skill): detect what changed, classify by function, then decide per skill SERAP / GABUNG / PERTAHANKAN / ARSIP before touching anything. Procedure, decision table, and the repair invariants: `skill_view("hermes-skill-creator", "references/library-audit.md")`.
12. **Publish only after the lint is clean.** Placement rules, trust levels, taps, bundles, and blueprints: `skill_view("hermes-skill-creator", "references/publishing.md")`.

