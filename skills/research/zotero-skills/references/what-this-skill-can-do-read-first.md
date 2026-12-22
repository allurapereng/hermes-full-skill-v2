# What this skill can do (read first)

## What this skill can do (read first)

| Task | Possible? | How (function) | Caveat |
|---|---|---|---|
| Read / search items | Yes | Local API via MCP tools, or `dual.search()` / `dual.get_item()` | Needs Zotero desktop running; falls back to Web API automatically |
| Write fields, tags, collection membership | Yes | `dual.update_item()`, `dual.add_tags()`, `dual.add_to_collection()`, `dual.remove_from_collection()`, `dual.move_to_collection()` (Web API via pyzotero) | A two-argument `move_to_collection(item, target)` preserves legacy add-only behavior; use `from_collection_key=` to remove one named source membership |
| Rename/update a collection | Yes | `dual.rename_collection()` / `dual.update_collection()` (Web API via pyzotero) | `update_collection()` accepts `name` and `parentCollection` only; it reads the current version before writing |
| Trash (recoverable) vs delete (permanent) | Yes, both | `dual.trash_item()` sets `deleted=1`; `dual.restore_item()` sets `deleted=0`; `dual.delete_item()` is permanent | Default to trash; delete only after explicit confirmation since it does not go to trash |
| Merge duplicates | Yes | `dual.merge_duplicates(keep_key, dup_key)` | No native merge endpoint; covers the core of a desktop merge (move children, union collections/tags/relations, add a `dc:replaces` relation, trash the duplicate). Does not repoint other items' relations to the duplicate, reconcile `dateAdded`, or dedupe identical PDFs. Confirm with the user first, it trashes an item |
| Attach a PDF | Yes | `dual.attach_pdf(parent_key, path)` | Long Windows paths with spaces can make pyzotero's `attachment_simple` fail silently; this copies to a short, `zot_`-prefixed safe filename first and raises the failed-upload detail pyzotero returns (not a deeper server reason, pyzotero does not expose one) |
| Find a missing PDF | Guidance only, no helper | Check `~/Downloads`, Zotero's storage folder, then, with the user's explicit OK, a browser MCP in their logged-in session | Stop at any CAPTCHA or login wall and ask the user; never guess a password or bypass a paywall |
| Where the API key lives | n/a | `credentials_status()` reports booleans + source (env / `~/.claude/.env` / `config.json`), never the value | Never open `~/.claude/.env` or `config.json` yourself to check; an empty shell env var is not proof no key exists |

### Common false negatives

Do not conclude a task is impossible without checking these first:

1. **"No `ZOTERO_API_KEY` in the shell environment" does not mean writes are impossible.** Call `credentials_status()` instead of opening a file: it resolves env var > `~/.claude/.env` > `config.json` internally and reports booleans + source, never the value. The separately configured `mcp__zotero__*` MCP tools being read only is not evidence either, that server's own tools simply do not cover writes.
2. **"The Web API has no merge endpoint" does not mean duplicates cannot be merged.** Use `dual.merge_duplicates()` (or follow `references/merge-duplicates.md` by hand): move children, union collections/tags/relations, add a `dc:replaces` relation, then trash the duplicate. This reproduces the core of what Zotero desktop's own merge button does, though not everything it does (see the Merge duplicates row above for what is skipped).
3. **"No PDF found" does not mean one must be downloaded by hand.** Check `~/Downloads` and Zotero's storage folder first, then, with the user's explicit OK, try a browser MCP in their logged-in session before asking them to fetch it. Stop and ask at any CAPTCHA or login wall.

Dual-API CRUD for a Zotero library: search / read via the local desktop API, write via the Web API. Claude routes the request, picks local-API for reads and Web-API for writes, and verifies the result.

