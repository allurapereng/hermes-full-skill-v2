# Agent preflight protocol

## Agent preflight protocol

For AI hosts such as Claude Code, Codex, Gemini CLI, Cursor, OpenClaw, Hermes, or generic API clients, use this sequence unless the user gives a narrower command:

1. Inventory the actual host-native search, deep-research (if present), reading, citation and relevant skill capabilities using the Stage 1 procedure in `references/research-protocol.md`. Record used versus untested/unavailable paths. Do not infer availability from the host name. For native-only research, skip Hub-specific preflight and Hub-only steps 3–7 unless a Hub operation is selected. For a selected Hub operation, check the available installed interface separately:

   ```bash
   research-hub describe --json
   ```

   Inspect `research-hub project record --help` for a Hub-only metadata save; reserve doctor/setup and credential checks for selected integration workflows.

2. If the host has native research tools and the user wants multi-round discovery, use those tools for search, browsing, citation chaining, and evidence reasoning. Follow the shared needs-to-query map and record visible tool outcomes; planned queries and unavailable payloads do not count as executed searches or zero results. For native-only research, default to readable inline bibliographic records with title, authors and year when known, source identity and locator, publication version or unknown, actual reading level and access limits. Honor the user's explicitly requested output format over this default; distinguish assessed claims from leads and unverified claims. Preserve the source and claim audit boundaries in `references/research-protocol.md` and `references/source-claim-audit.md`; do not invent missing evidence or receipts. Native-only research does not inherently require JSON or the Hub CLI.

   Prepare `papers` JSON only for a selected Hub ingest or an explicit request for that structured handoff, using the shape in `docs/papers_input_schema.md` with optional `provenance` and `source_records`. The separate `research-discovery-observations/1.0` export remains optional. Do not pass a `ResearchEvidencePacket` directly as papers input; it is a separate evidence-validation contract. This path needs neither a second agent nor a dedicated deep-search API. The agent prepares structured handoffs; the researcher should not have to author JSON to use either route.

3. Before any real ingest or metadata save, choose the requested destination:

   **Obsidian Vault Markdown** and **Hub SQLite Workspace (`research-hub open`)** are both first-class peers that work separately or together.

   **Native-only research**: deliver the requested readable research result; this needs no Hub installation, JSON, integration account or destination write. Do not turn search or summarization into a Hub setup prerequisite.

   **Hub-only metadata save**: use the existing, explicitly selected root and project. The agent prepares and safely quotes SOURCE_BATCH_JSON; never ask the researcher to handwrite JSON. It is an array of source data objects, not a `papers` wrapper or ResearchEvidencePacket. Each needs a stable batch_id, upstream id, title and locator; Hub owns the separate outer record ID. Do not run doctor or setup for a Hub-only metadata save. Inspect the installed batch flags before using these examples; placeholders are filled by the agent.

   ```bash
   research-hub project record --root SELECTED_ROOT --project selected-project --kind source --batch --dry-run --data SOURCE_BATCH_JSON
   research-hub project record --root SELECTED_ROOT --project selected-project --kind source --batch --apply --data SOURCE_BATCH_JSON
   ```

   First preview, inspect the plan, and retain the same batch/source IDs and data. A dry-run does not open the root or check live storage; an optional explicitly project-bound `--existing-records` snapshot is still not live storage evidence. Only run --apply after the user has authorized this selected local metadata write. Apply reads current storage and requires an already existing project. An exact replay can reuse existing Hub IDs; a conflict rolls the entire batch back. For an uncertain Hub result, use only the identical authorized batch, not per-row legacy writes or newly invented IDs. This is not cross-batch bibliographic deduplication or a transaction across providers.

   Preserve reading_level/reading_scope, unknown versions, missing receipts and prior-batch matches. Do not promote abstract-snippet to abstract or full text. Keep identity_status=unverified and human_acceptance=pending; role candidates are not confirmed classifications. Do not turn relevance into a summary or generated prose into an original abstract. A metadata save does not verify the paper, summary, source version or actual reading; report registration and source-bound summary display remain separate existing operations. Report created/reused/conflict results honestly; Zotero, Obsidian and NotebookLM remain `not-performed`. See `docs/contracts/source-batch-handoff-preview.md`.

   **Optional external destinations**: use separate authorization and receipts for each selected destination. A Hub receipt is not a Zotero, Obsidian or NotebookLM receipt. Unattempted external writes stay `not-performed`; uncertain outcomes stay unknown and require reconciliation before retry. For a selected bibliographic ingest, inspect the configured vault and Zotero destination/collection with `research-hub doctor` only when relevant and uncertain. Its separate preview is:

   ```bash
   research-hub ingest --input ./handoff.json --cluster project-topic --dry-run
   ```

   `research-hub run --input PATH --dry-run` is also supported and leaves canonical notes, manifest, dedup index, labels, and pipeline output unchanged. Run real `ingest` or `run` only when the user has authorized those writes; host research alone does not authorize Zotero/library or vault changes.

4. Use CLI-managed literature discovery only as a headless CLI fallback when host-native search is absent or the researcher explicitly requests batch automation (see `research-hub auto` and `discover` in [cli-workflows.md](references/cli-workflows.md)):

   ```bash
   research-hub auto "TOPIC" --max-papers 3 --no-nlm
   ```

5. If a CLI-managed run stops before search because no relevance judge is on PATH, pass `--no-fit-check` or configure a supported `--llm-cli` adapter (`codex`, `gemini`, etc.; see [cli-workflows.md](references/cli-workflows.md)).

6. If NotebookLM is selected after your cluster input is ready, run its staged commands (login, bundle, upload, generate, download — each requires its own authorization and observed receipt):

   ```bash
   research-hub notebooklm bundle --cluster project-topic
   research-hub notebooklm upload --cluster project-topic
   research-hub notebooklm generate --cluster project-topic --type brief
   research-hub notebooklm download --cluster project-topic
   ```

7. For machine-readable automation, prefer `--json` flags when available, or use the MCP/REST surfaces exposed by `research-hub serve` / `research-hub-mcp --root <path>` (or in-browser W3C WebMCP `document.modelContext` when the workstation UI is open). For pure reads, prefer the read-only `workspace_inspect` MCP tool (`show`, `gates`, `blind-spots`, `flow-summary`, `citations-export`). For batch workspace operations, use CLI fast-path subcommands (`research-hub project bootstrap`, `research-hub source curate-batch`, `research-hub source screen-batch`) or `workspace_project` MCP calls (supply `expected_revision` on `curate-batch` / `screen-batch`).

