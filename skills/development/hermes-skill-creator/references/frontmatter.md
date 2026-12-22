# Frontmatter Reference

Only these fields exist. Anything else is invented — verify against
`https://hermes-agent.nousresearch.com/docs/developer-guide/creating-skills` before writing it.

## Full shape

```yaml
---
name: kebab-case-slug            # ^[a-z][a-z0-9_-]*$, equals the directory name
description: Trigger in <=60 chars
version: 1.0.0
author: Name
license: MIT
platforms: [macos, linux]        # optional: macos | linux | windows; omit = all platforms
metadata:
  hermes:
    tags: [Category, Subcategory, keyword]
    category: devops
    related_skills: [other-skill]
    requires_toolsets: [web]
    requires_tools: [web_search]
    fallback_for_toolsets: [browser]
    fallback_for_tools: [browser_exec]
    config:
      - key: plugin.path         # required, dotpath under skills.config
        description: What this setting controls   # required
        default: "~/plugin-data"  # optional
        prompt: Display prompt    # optional, used by `hermes config migrate`
    blueprint:
      schedule: "0 9 * * *"      # cron expr / "every 2h" / ISO timestamp — presence marks it runnable
      deliver: origin            # optional, default origin
      prompt: "Per-run instruction"   # optional
      no_agent: false            # optional
required_environment_variables:
  - name: SERVICE_API_KEY        # required
    prompt: "Service API key"    # optional
    help: "Get one at https://example.com"  # optional
    required_for: "API access"   # optional
required_credential_files:
  - path: google_token.json      # required, relative to ~/.hermes/
    description: "OAuth token written by the setup script"
---
```

`prerequisites.env_vars` is a legacy alias for `required_environment_variables` — accepted, never write it in new skills.

## YAML reality check (the failure mode that bites most)

A colon inside an unquoted scalar is a parse error: `description: Bot Telegram: bangun, deploy.` fails with
`mapping values are not allowed here`. Either drop the colon or quote the whole value. The create call
aborts the entire batch when this happens, so fix it before resending.

## Conditional activation

| Field | Skill is hidden when |
|---|---|
| `requires_toolsets` | ANY listed toolset is absent |
| `requires_tools` | ANY listed tool is absent |
| `fallback_for_toolsets` | ANY listed toolset IS present |
| `fallback_for_tools` | ANY listed tool IS present |

Use `requires_*` so a skill does not clutter sessions where its tools are off.
Use `fallback_for_*` for a workaround that should surface only when the premium
path is missing (a curl-based search skill with `fallback_for_tools: [web_search]`).
Listing the same tool in both guarantees the skill never appears.

Missing env vars do **not** hide a skill. Hermes prompts for them on load in the
local CLI; messaging surfaces point the user at `hermes setup` or `~/.hermes/.env`
instead of collecting secrets in chat. Setup can be skipped.

## Secrets vs settings vs credential files

| Use | For | Stored in | Model sees value |
|---|---|---|---|
| `required_environment_variables` | API keys, tokens | `~/.hermes/.env` | never |
| `metadata.hermes.config` | paths, preferences, non-secret toggles | `config.yaml` under `skills.config.<key>` | yes, injected on load |
| `required_credential_files` | OAuth token files, client secrets, service-account JSON, certs | files under `~/.hermes/` | no |

Declared env vars are auto-passed into `terminal` and `execute_code` sandboxes,
including Docker and Modal backends — scripts read `$SERVICE_API_KEY` directly.
Declared credential files are bind-mounted read-only into Docker and synced into
Modal at creation and before each command, so mid-session OAuth works. Missing
credential files trigger `setup_needed` rather than hiding the skill.

Users set config manually with `hermes config set skills.config.<key> <value>`;
`hermes config migrate` prompts for unconfigured settings; `hermes config show`
lists them under "Skill Settings".

## Platforms

`macos` -> Darwin, `linux` -> Linux, `windows` -> Windows. When set, the skill is
hidden from the system prompt, `skills_list()`, and slash commands on every other
platform. Omit the field unless the skill genuinely cannot run elsewhere.

## Local house rules (this machine)

The stricter local gate is `skill_lint.py` plus `yaml_check.py`; both run before and
after any mass write to the skills tree. `description` must be <=60 chars and end
with a period here.

### Two different description limits — know which one you are hitting

| Limit | Value | Enforced by |
|---|---|---|
| Write-time budget | `skills.index_desc_limit`, default **60**, clamped 60..1024 | create/patch refuse a longer value outright |
| Hard validator cap | **1024** | frontmatter validation |

The index shows only the write-time budget, so a 300-character description is not a
style issue — it is routing signal that never renders. Raise the budget only with
`hermes config set skills.index_desc_limit <n>` for a deliberate reason.

### Where each key is actually read

| Read at top level | Read under `metadata.hermes` |
|---|---|
| `name`, `description`, `version`, `author`, `license`, `platforms` | `tags`, `related_skills`, `config`, `blueprint`, `requires_toolsets`, `fallback_for_toolsets`, `requires_tools`, `fallback_for_tools`, `session_platforms` |

Nesting `version`/`author`/`license`/`platforms` under `metadata.hermes` leaves them
unread — the metadata lint then reports them missing and the platform gate silently
never applies. Unknown keys are not rejected (they are inert), so a typo in a key
name fails quietly: verify the key was actually read, not merely accepted.

### Delimiter and heading realities

- The closing frontmatter delimiter must sit alone on its line. `related_skills: []---`
or `---## When to Use` leaves the frontmatter unparseable: the router cannot resolve
the skill while a shape-only gate still reports valid.
- Detection: scan the first ~40 lines for a line that CONTAINS `---` without being
exactly `---`, and ignore lines inside fenced code blocks (a shell snippet like
`echo "--- $n ---"` is a false positive; repairing it corrupts the sample).
- Repair: split the line so the delimiter stands alone, then re-parse the file with a
real YAML loader and confirm the skill appears in the runtime list tool.
- The runtime linter requires exactly one heading, `## When to Use` (its lowercase
variant is accepted). `## Quick Reference`, `## Procedure`, `## Pitfalls`,
`## Verification` are house convention for legibility, not runtime requirements —
label a finding with the validator that produced it.
