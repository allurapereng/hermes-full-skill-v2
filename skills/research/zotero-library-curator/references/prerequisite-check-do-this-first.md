# Prerequisite check (do this first)

## Prerequisite check (do this first)

Reading the Zotero library requires a connection. The skill works in
two modes:

1. **Read-only audit / preview** — needs **either** `zotero-skills`
   (Zotero local API) **or** the `research-hub zotero` CLI to
   inspect items.
2. **Apply cleanup** — must defer to `zotero-skills` or
   `research-hub zotero ... --apply`.

Before running, verify at least one runtime is present. Loading a skill's
instructions alone does not establish Zotero connectivity.

```bash
research-hub doctor 2>/dev/null  # if research-hub CLI installed
```

For `zotero-skills`, use the host's plugin/skill discovery to resolve the
installed plugin root or upstream checkout. The canonical entry point is
`skills/zotero-skills/SKILL.md` relative to that root, **not** root-level
`SKILL.md`. Keep root-level `scripts/` and the skill's `references/`
available; a raw SKILL.md-only install is not a complete runtime.

If **neither** is available, stop and explain the available setup paths;
do not install anything merely because an audit was requested:

- **Claude Code:** use the canonical marketplace installation:

  ```bash
  claude plugin marketplace add WenyuChiou/ai-research-skills
  claude plugin install zotero-skills@ai-research-skills --scope user
  ```

- **Other hosts (including Hermes):** follow the host's supported loader
  against [the canonical upstream repository](https://github.com/WenyuChiou/zotero-skills).
  Load `skills/zotero-skills/SKILL.md` from the resolved checkout, retaining
  `scripts/` at the repository root and `references/` beside the skill.
  Do not clone the whole repository into a host's one-level skill directory
  and assume discovery, or use an obsolete root-level raw SKILL.md URL.
- **Or** use the `research-hub` CLI (`pip install research-hub-pipeline`).

After authorized setup, verify read-only connectivity: Zotero desktop's
local API on port 23119, or configured Zotero Web API read access. An audit
does not authorize writes, installing dependencies, changing credentials,
or granting persistent access. Never print API keys or inspect credential
files; if credential diagnosis is necessary, use the upstream
`credentials_status()` helper's presence/source labels only. Ask the user
to handle credential or permission changes. Re-run the audit only when a
read-capable runtime is available.

