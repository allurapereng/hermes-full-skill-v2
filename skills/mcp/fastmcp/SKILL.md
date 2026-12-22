---
name: fastmcp
description: "Use when building a Python MCP server with FastMCP."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [mcp, fastmcp, python, server, tools]
triggers: ["build MCP server Python", "FastMCP", "@mcp.tool", "fastmcp inspect", "MCP resource prompt", "deploy FastMCP HTTP"]
dependencies: ["python3", "pip/uv", "fastmcp", "httpx (template API)"]
metadata:
  hermes:
    category: mcp
    related_skills: ["mcp/mcporter", "mcp/native-mcp"]
---

# fastmcp

> Isi dan template dipertahankan; ditambah contoh server minimal, env, dan gerbang uji CLI. Cek versi: CLI FastMCP berubah antar mayor (2.x → 3.x/4.x).

## When to use

- Membuat MCP server Python baru (tool/resource/prompt).
- Membungkus API, database, CLI, atau pemrosesan berkas sebagai tool MCP.
- Smoke-test dengan FastMCP CLI sebelum dipasang ke Hermes/klien lain, atau menyiapkan deploy HTTP.
- **Bukan untuk:** server sudah ada dan hanya perlu dihubungkan ke Hermes (pakai `native-mcp`), akses CLI ad-hoc ke server yang ada (pakai `mcporter`), atau menulis server di TypeScript.

## Langkah kerja

1. Pasang: `pip install fastmcp` lalu `fastmcp version`; `pip install httpx` bila pakai template API.
2. Scaffold atau mulai dari template: `scripts/scaffold_fastmcp.py`, `templates/api_wrapper.py`, `database_server.py`, `file_processor.py`.
3. Definisikan instance `FastMCP("nama")` dan tool dengan type hint + docstring (schema & deskripsi dibuat otomatis).
4. Jaga permukaan kecil: satu jalur baca, satu jalur cari/list, opsional health; auth lewat env.
5. Uji: `fastmcp inspect server.py:mcp`, `fastmcp list server.py --json`, lalu `fastmcp call server.py <tool> --json` untuk tiap tool.
6. Pasang ke klien atau deploy HTTP sesuai `references/fastmcp-cli.md`; di Hermes, daftarkan di `~/.hermes/config.yaml` lalu `hermes mcp list`.
7. Verifikasi satu `tools/call` nyata dari klien, bukan hanya import sukses.

## FastMCP

Build MCP servers in Python with FastMCP, validate them locally, install them into MCP clients, and deploy them as HTTP endpoints.

### When to Use

Use this skill when the task is to:

- create a new MCP server in Python
- wrap an API, database, CLI, or file-processing workflow as MCP tools
- expose resources or prompts in addition to tools
- smoke-test a server with the FastMCP CLI before wiring it into Hermes or another client
- install a server into Claude Code, Claude Desktop, Cursor, or a similar MCP client
- prepare a FastMCP server repo for HTTP deployment

Use `native-mcp` when the server already exists and only needs to be connected to Hermes. Use `mcporter` when the goal is ad-hoc CLI access to an existing MCP server instead of building one.


### Prerequisites

Install FastMCP in the working environment first:

```bash
pip install fastmcp
fastmcp version
```

For the API template, install `httpx` if it is not already present:

```bash
pip install httpx
```

### Included Files

#### Templates

- `templates/api_wrapper.py` - REST API wrapper with auth header support
- `templates/database_server.py` - read-only SQLite query server
- `templates/file_processor.py` - text-file inspection and search server

#### Scripts

- `scripts/scaffold_fastmcp.py` - copy a starter template and replace the server name placeholder

#### References

- `references/fastmcp-cli.md` - FastMCP CLI workflow, installation targets, and deployment checks

### Common Patterns

#### API Wrapper Pattern

Use when exposing a REST or HTTP API as MCP tools.

Recommended first slice:

- one read path
- one list/search path
- optional health check

Implementation notes:

- keep auth in environment variables, not hardcoded
- centralize request logic in one helper
- surface API errors with concise context
- normalize inconsistent upstream payloads before returning them

Start from `templates/api_wrapper.py`.

#### Database Pattern

Use when exposing safe query and inspection capabilities.

Recommended first slice:

- `list_tables`
- `describe_table`
- one constrained read query tool

Implementation notes:

- default to read-only DB access
- reject non-`SELECT` SQL in early versions
- limit row counts
- return rows plus column names

Start from `templates/database_server.py`.

#### File Processor Pattern

Use when the server needs to inspect or transform files on demand.

Recommended first slice:

- summarize file contents
- search within files
- extract deterministic metadata

Implementation notes:

- accept explicit file paths
- check for missing files and encoding failures
- cap previews and result counts
- avoid shelling out unless a specific external tool is required

Start from `templates/file_processor.py`.

### Quality Bar

Before handing off a FastMCP server, verify all of the following:

- server imports cleanly
- `fastmcp inspect <file.py:mcp>` succeeds
- `fastmcp list <server spec> --json` succeeds
- every new tool has at least one real `fastmcp call`
- environment variables are documented
- the tool surface is small enough to understand without guesswork

### Troubleshooting

#### FastMCP command missing

Install the package in the active environment:

```bash
pip install fastmcp
fastmcp version
```

#### `fastmcp inspect` fails

Check that:

- the file imports without side effects that crash
- the FastMCP instance is named correctly in `<file.py:object>`
- optional dependencies from the template are installed

#### Tool works in Python but not through CLI

Run:

```bash
fastmcp list server.py --json
fastmcp call server.py your_tool_name --json
```

This usually exposes naming mismatches, missing required arguments, or non-serializable return values.

#### Hermes cannot see the deployed server

The server-building part may be correct while the Hermes config is not. Load the `native-mcp` skill and configure the server in `~/.hermes/config.yaml`, then verify with `hermes mcp list` (must show `✓ enabled`) and one real `tools/call`.

### References

For CLI details, install targets, and deployment checks, read `references/fastmcp-cli.md`.

## Contoh

```python
from fastmcp import FastMCP
mcp = FastMCP("demo")

@mcp.tool
def add(a: int, b: int) -> int:
    """Add two numbers"""
    return a + b

if __name__ == "__main__":
    mcp.run()
```

```bash
fastmcp inspect server.py:mcp
fastmcp call server.py add --json '{"a": 2, "b": 3}'
```

## Edge case

| Gejala | Penanganan |
|---|---|
| `fastmcp` command not found | Pasang di environment aktif (`pip install fastmcp`) — cek `which python` vs `which pip`. |
| `inspect` gagal | Import punya efek samping/fatal, nama objek di `<file.py:object>` salah, atau dependensi template belum terpasang. |
| Tool jalan di Python tapi CLI gagal | Nama tool/argumen tidak cocok atau return tidak serializable; uji `list --json` lalu `call`. |
| Hermes tidak melihat server | Konfigurasi belum benar: pakai `native-mcp`, daftar di config, cek `hermes mcp list` must show enabled. |
| Versi mayor berbeda | CLI 2.x vs 3.x/4.x berbeda; cek `fastmcp --help` dan dokumen versi terpasang. |
| Tool mengembalikan payload besar | Batasi baris/preview dan kembalikan ringkasan + pointer. |

## Guardrail

- Default read-only untuk database; tolak SQL non-SELECT di versi awal; batasi jumlah baris.
- Jangan tanam rahasia di kode — env var terdokumentasi.
- Jangan shell-out kecuali perlu; validasi path eksplisit.
- Tool surface harus kecil dan bisa dipahami.

## Kriteria selesai

- [ ] Import bersih; `fastmcp inspect` dan `list --json` sukses.
- [ ] Setiap tool baru punya minimal satu `fastmcp call` nyata.
- [ ] Env terdokumentasi dan klien (Hermes) melihat server enabled dengan satu `tools/call` sukses.

## Sumber

- https://github.com/PrefectHQ/fastmcp — Repo FastMCP
- https://raw.githubusercontent.com/PrefectHQ/fastmcp/main/README.md — README FastMCP — contoh server & tiga pilar
- https://github.com/modelcontextprotocol/python-sdk — MCP Python SDK resmi
