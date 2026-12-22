# Runtime contract (do this first)

## Runtime contract (do this first)

This skill pairs your active AI host's native capabilities with the `research-hub` runtime. Your host handles multi-round search, browsing, citation chaining, and evidence reasoning with its own native tools; `research-hub` handles deterministic ingest/storage, Zotero status tracking, Obsidian cluster organization, NotebookLM bundles, local dashboard/workspace views, and MCP/REST tools.

For native-only research, skip Hub-specific describe, doctor and setup checks; inventory host-native capabilities and follow the shared research contract below. Before running a selected Hub CLI workflow, check that interface:

```bash
research-hub describe --json
```

For Hub-only metadata, inspect `research-hub project record --help` for the installed batch interface. Use `research-hub doctor` only when setup is relevant and uncertain for a selected integration/vault workflow; missing integration credentials do not block the local metadata route in step 3.

If `research-hub` is **not found**, this executor cannot invoke that CLI route. This can happen after a skill-only install or with a different environment/PATH; it does not prove the product or another supported MCP/native interface is absent. Continue available host-native search, reading, citation chaining and evidence reasoning within the user's scope, and inventory any other supported interface before claiming overall unavailability (see [cli-workflows.md](references/cli-workflows.md) for optional setup commands).

Do **not** invent or simulate `research-hub` output if the CLI is missing. Missing CLI routes never block native-only research, comparison, topic vetting, or project/paper memory work. Default language policy: answer the user in their language, and write durable research notes, metadata, and citations in English unless asked otherwise.

