---
name: mcporter
description: "List, auth, and call MCP servers with mcporter."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [mcp, cli, tools, oauth, terminal]
triggers: ["mcporter", "mcp server", "list mcp tools", "call mcp tool", "mcp oauth"]
dependencies: ["Node.js", "npx or global mcporter", "Python 3 (stdlib client)"]
metadata:
  hermes:
    category: mcp
    related_skills: ["fastmcp", "mcporter"]
---

# mcporter

## When to use

- Discovering, calling, or managing MCP servers and tools from the terminal.
- Listing tools with schemas, authenticating OAuth, or calling ad-hoc HTTP/stdio servers.
- Driving a remote MCP server from Python when many tool calls are needed.

Bukan untuk: building or deploying your own MCP server (use `fastmcp`), bypassing OAuth scopes, or scanning hosts you do not own.

## Langkah kerja

Requires Node.js:

```bash
npx mcporter list          # no install
npm install -g mcporter    # or install globally
```

**Quick start**

```bash
mcporter list                              # configured servers
mcporter list <server> --schema            # tool schemas
mcporter call <server.tool> key=value      # call a tool
mcporter call <server.tool> key=value --output json
```

**Discovery and ad-hoc servers**

```bash
mcporter list --http-url https://some-mcp-server.com --name my_server
mcporter list --stdio "npx -y @modelcontextprotocol/server-filesystem" --name fs
```

mcporter auto-discovers servers configured by other MCP clients (Claude Desktop, Cursor, etc.). Registries: [mcpfinder.dev](https://mcpfinder.dev), [mcp.so](https://mcp.so).

**Calling syntax** — key=value, function form `"linear.create_issue(title: \"...\")"`, `--args '{"limit": 5}'`, or ad-hoc URL/stdio.

**Auth and config**

```bash
mcporter auth <server | url> [--reset]
mcporter config list | get <key> | add <server> | remove <server> | import <path>
```

Config lives in `./config/mcporter.json` (override with `--config`).

**Daemon and codegen**

```bash
mcporter daemon start | status | stop | restart
mcporter generate-cli --server <name>
mcporter inspect-cli <path> [--json]
mcporter emit-ts <server> --mode client | types
```

**Python stdlib client (many calls)**

- `_post(payload, sid)`: POST JSON with `Authorization`, `Accept: application/json, text/event-stream`, and `Mcp-Session-Id` if the server issued one in the `initialize` response headers.
- Protocol note: MCP revision **2026-07-28 removed protocol-level sessions and the GET stream**; servers on 2026-07-28+ expect no `Mcp-Session-Id`, while 2025-03-26/2025-06-18 servers may require it. Handle both: send the header only when initialization returned it.
- `notifications/initialized` often answers `202` with an empty body — return `{}` when blank instead of calling `json.loads('')`.
- Streamable HTTP may answer as SSE: if the body starts with `event:` or contains `data:`, parse the first `data:` line.
- Tool call shape: `{"jsonrpc":"2.0","id":N,"method":"tools/call","params":{"name":<tool>,"arguments":{…}}}`; results arrive as `result.content[]` with `type: "text"`, and `result.isError` marks failures that still return HTTP 200.
- Hosted file tools: a list call on `"~"` may reveal the resolved account root in an error message.

## Contoh

```bash
mcporter call linear.list_issues team=ENG limit:5 --output json
```

## Edge case

- `npx` slow or blocked → install globally or use the stdlib client.
- OAuth needs an interactive browser flow → run with a pty (`terminal(..., pty=true)`).
- Server on the 2026-07-28 spec rejects session headers or expects none → adjust per the protocol note above.
- Body is empty on a notification → treat as success; do not crash the parser.

## Guardrail

- Prefer `--output json` for parsing; never log bearer tokens or OAuth codes.
- Only call servers the user configured or explicitly requested; OAuth scope is the access boundary.
- Pin the target host for ad-hoc calls; do not pass user-supplied URLs without checking them.

## Kriteria selesai

- The requested tool call returned a parsed result (or a clearly reported error).
- Output is machine-verified (`--output json` or parsed JSON), not just exit code 0.
- Secrets did not appear in logs or replies.
