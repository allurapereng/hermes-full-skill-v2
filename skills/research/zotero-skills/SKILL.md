---
name: zotero-skills
description: "Use when reading or writing Zotero library items."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: zotero-skills
tags: [research, zotero, library, crud, pyzotero, citations]
triggers: ["add this paper to Zotero", "search my Zotero library", "update tags or collection in Zotero", "merge duplicate Zotero items", "attach a PDF in Zotero"]
dependencies: [pyzotero]
metadata:
  hermes:
    category: research
---

# Zotero Library Management Skill

Read and write a Zotero library: search, add, update, tag, attach, merge, and
delete. Plan library cleanup with `zotero-library-curator` first, then apply
the changes here.

## When to use

- "add paper to Zotero", "search Zotero", "update this collection", "tag these
  items", "find duplicates", "create a note on item X", "merge these
  duplicates", "attach the PDF", "find/download the PDF", "move to trash".
- Chinese triggers: "Zotero / 文獻 / 引用 / 參考文獻管理 / 合併重複 / 重複條目 /
  附加 PDF / 下載論文 / 刪除條目 / 移到垃圾桶 / 改作者 / 修正書目".

**Bukan untuk:** auditing/planning a cleanup pass (`zotero-library-curator`
first, then apply here); academic discovery search (`research-hub`, `arxiv`);
literature comparison (`literature-triage-matrix`); storing credentials or
secrets in notes; editing a manuscript's citations directly (use the writing
skill after fixing the library).

## Hard rules

- **Reads → Local API** (`http://localhost:23119/api`, while Zotero desktop
  is running). It is unauthenticated and has no rate limit; it returns `403`
  if "Allow other applications on this computer to communicate with Zotero"
  is off. Current docs do not require an auth header for `/api/` reads; the
  `Zotero-Allowed-Request: true` header belongs to the connector server
  endpoints (`/connector/*`), not the Web-API-shaped local `/api/` routes.
- **Writes → Web API** (`https://api.zotero.org`, header
  `Zotero-API-Key: <key>`) via `pyzotero`. Zotero **10+** also supports local
  writes through the local API after the user grants a local API key in a
  confirmation dialog; use that only when the user has enabled it and wants
  local-only writes. Default policy stays: Web API for writes.
- **The separately configured `zotero` MCP server's tools (`mcp__zotero__*`)
  are read only; that is not evidence writes are impossible.** This plugin does
  not bundle that MCP server. `zotero_create_note` /
  `zotero_batch_update_tags` hit the local API and historically fail with
  400/501 on older versions. Use `pyzotero` for writes; if the shared client
  script is unavailable (see Compatibility), call `pyzotero.Zotero(...)`
  directly with the same env credentials.
- **Never open or print `~/.claude/.env` or `config.json` to check credentials,
  and the API key never appears in commits, notes, or vault files.** Call
  `credentials_status()` (returns booleans + source, never the value) only if
  the shared client is installed. See `references/api-setup.md`.
- **Prefer the shared client** (`from zotero_client import get_client,
  ZoteroDualClient`) when it is installed: it handles dual-API routing,
  rate-limit backoff, and credential loading. In this Hermes install the
  `scripts/` directory is **not bundled** (only `SKILL.md` + `references/`);
  install the upstream plugin/repo or use `pyzotero` directly.

## Langkah kerja

1. **Probe.** Check Zotero desktop is running (local API root responds). If
   it is not, reads fall back to the Web API; state which path was used.
2. **Read state.** Search items / list collections via local API or MCP read
   tools; see `references/read-operations.md`. Locate by item key, not title
   alone.
3. **Decide the operation.**
   - Create item / collection / note / attachment → `references/create-operations.md`
   - Update metadata / tags / collection membership → `references/update-operations.md`
   - Move to trash / permanently delete → `references/delete-operations.md`
   - Merge duplicates → `references/merge-duplicates.md`
   - Attach a PDF → `references/create-operations.md` (attach caveat); a
     missing PDF has no helper — follow the "find a missing PDF" guidance.
4. **Apply through pyzotero** (Web API) using the editable JSON from the read,
   preserving `version` for preconditions. For batch operations, check
   `successful`/`failed` buckets — do not assume all succeeded.
5. **Verify by reading back** the item key via local API/`zot.item(key)`;
   compare tags/collections/fields to intent. Report CREATE/UPDATE/DELETE,
   affected keys, and reversible vs irreversible effects.

## Output contract

This skill is interactive — there is no machine-readable result file. After every write, surface to the user: the operation performed (CREATE / UPDATE / DELETE), the affected item key(s), and any reversible vs. irreversible aspect (e.g. trash vs. permanent).

## Compatibility

- Tested with `pyzotero >= 1.5`; current PyPI release is 1.18.x. Local API
  requires Zotero desktop with **Settings → Advanced → "Allow other
  applications on this computer to communicate with Zotero"** enabled.
- Local API supports only API version 3; request `/api/` and read
  `Zotero-API-Version` if the client may outlive a version change.
- Zotero 10+ adds `Zotero-Server-ID` and local object versions that do **not**
  match Web API versions; do not reuse a Web API version number locally.
- Web API rate limit is approximately 100 requests / 10 seconds per key. The
  shared client's `safe_api_call()` handles 429 backoff automatically.
- **This install lacks `scripts/`** (`ModuleNotFoundError: zotero_client`,
  `pyzotero` not installed). Install `pyzotero` (or the upstream plugin) before
  claiming CRUD works; `scripts/add_literature.py` and `scripts/zotero_client.py`
  live in https://github.com/WenyuChiou/zotero-skills.

## Edge case

- **Zotero desktop closed** — reads must go to Web API (needs key); local
  writes are unavailable.
- **Setting disabled** — `/api/` returns 403; tell the user which preference
  to enable instead of retrying blindly.
- **Stale version (412/409)** — re-fetch the item, re-apply the change, retry
  once with backoff.
- **MCP write tool returns 400/501** — switch to pyzotero; do not report the
  item as created.
- **Long Windows path for PDF** — stage to a short `zot_`-prefixed filename
  before uploading.
- **Merge duplicates** — no native endpoint; follow the multi-step procedure,
  keep a reversible trash copy and `dc:replaces` relation.
- **Missing `scripts/` / missing `pyzotero`** — this install is the common
  case; say what is missing, install or use the repo, and do not pretend the
  write happened.
- **Group library** — local API exposes limited, read-only group metadata;
  writes to groups need the Web API and correct library type/id.

## Guardrail

Never print or commit API keys. Never delete permanently without explicit
confirmation; prefer trash. Always read back after a write. Do not edit
metadata beyond the requested change, and do not merge items without keeping
the provenance/children.

## Kriteria selesai

- [ ] Read path (local vs Web) and write path are stated.
- [ ] Every write is verified by reading the item back.
- [ ] Batch failures are surfaced, not hidden.
- [ ] Deletions are trash-first and reversible unless the user explicitly
      requested permanent deletion.
- [ ] No credential value appears in output.

## See also

- `references/api-setup.md` — API architecture, credentials, shared client.
- `references/read-operations.md`, `references/create-operations.md`,
  `references/update-operations.md`, `references/delete-operations.md`
- `references/merge-duplicates.md`, `references/error-handling.md`
- `references/endpoint-cheatsheet.md`, `references/api-reference.md`
- `references/item-types.md`
- `references/what-this-skill-can-do-read-first.md`,
  `references/safety-rules-agent-behavior-non-negotiable.md`

## Sumber

- https://zotero.org/support/dev/web_api/v3/local_api
- https://zotero.org/support/dev/web_api/v3/write_requests
- https://github.com/WenyuChiou/zotero-skills

## Verifikasi

- Jalankan `python3 -c "import pyzotero"`; bila gagal, catat sebagai blocker (bukan lulus).
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
