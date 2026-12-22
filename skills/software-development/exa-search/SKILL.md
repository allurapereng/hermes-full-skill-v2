---
name: exa-search
description: "Use when Exa MCP answers web, code or people queries."
vendor: ok-skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Exa MCP Search

## When to Use

- Online search needs current, dated results (news, releases, pricing) and the built-in search
  tool returns stale or blocked pages.
- Research must filter by domain, category (company, people, paper, news), publish date, or pull
  summaries/highlights instead of raw snippets.
- A known URL must be fetched fully for code/docs content, or a company/person profile must be
  built from web evidence.
- Trouble-shooting Exa MCP parameters (`tools/list`, hosted vs npm schema, session headers).
- Bukan untuk: pencarian lokal di repo (`search_files`/`rg`); mengambil halaman yang butuh
  login/JS (pakai browser); menggantikan `deep-research` untuk laporan multi-sumber panjang.

## Current Source Of Truth

- Hosted MCP endpoint: `https://mcp.exa.ai/mcp`
- Official source: `exa-labs/exa-mcp-server@54b04a646d08d8b4d9ec7a480ff5333621ff9958`
- Current npm package checked: `exa-mcp-server@3.5.1`; verified tarball SHA-256 `a8e23b87f9973fc0fdd7904666fbd9c841fea025b1bfd4017ab8c1b0d11f2a0f`
- Hosted MCP `serverInfo.version` reports `3.7.0`; tool schemas below are from live `tools/list` on 2026-12-08. The npm package is `3.5.1`.
- Hosted schema remains ahead of the open-source package: hosted `web_search_exa` requires `objective`, `web_search_advanced_exa` adds `decisions`, and hosted `web_fetch_exa` adds `offset` with a 20,000-character default. These are absent from npm 3.5.1.
- Tool schemas can change. Before adding new parameters, verify with `tools/list` through a normal HTTP client.

Direct MCP HTTP is the required invocation model for this skill. `curl` is fine, but keep the session and SSE parsing in small shell helpers instead of repeating low-level flags at every call site.

## Alur kerja

1. Tentukan kebutuhan: quick lookup → `web_search_exa`; filter tanggal/domain/kategori → 
   `web_search_advanced_exa`; baca URL tertentu → `web_fetch_exa`.
2. `initialize` → simpan `Mcp-Session-Id` bila ada → `notifications/initialized` → `tools/list`
   bila ragu schema.
3. Isi `objective` (wajib di hosted) dengan kalimat ranking, bukan sekadar kata kunci.
4. Panggil satu tool, baca JSON/SSE; bila snippet kurang, fetch URL terbaik.
5. Catat tanggal akses dan ketidakpastian; jangan tempel dump mentah ke jawaban.

## Tool Choice

| Need | Prefer | Notes |
| --- | --- | --- |
| General current web search | `web_search_exa` | Simple search. `query` and `objective`, optional `numResults`. |
| Filtered search, dates, domains, categories, summaries, highlights, subpages | `web_search_advanced_exa` | Enable explicitly in `tools=`. Use this for company/people/papers/news filters. |
| Read known URLs fully | `web_fetch_exa` | Use after search when highlights are insufficient. |
| Code examples/docs | `web_search_exa` | `get_code_context_exa` still exists but is deprecated. |
| Company research | `web_search_advanced_exa` with `category:"company"` | `company_research_exa` still exists but is deprecated. |
| People/profiles | `web_search_advanced_exa` with `category:"people"` | `people_search_exa` still exists but is deprecated. |

## Curl Pattern

1. POST `initialize`; keep the `Mcp-Session-Id` response header if one is returned. The hosted service may operate without a session header.
2. POST `notifications/initialized`, including the session header when present.
3. POST `tools/list` or `tools/call`, including the session header when present.
4. If response is `text/event-stream`, parse JSON from `data:` lines.

### Minimal Curl Helper

```bash
EXA_URL="https://mcp.exa.ai/mcp?tools=web_search_exa,web_search_advanced_exa,web_fetch_exa"
EXA_SESSION_ID=""

exa_rpc() {
  local payload="$1"
  local session_header=()
  local response

  if [ -n "$EXA_SESSION_ID" ]; then
    session_header=(-H "Mcp-Session-Id: $EXA_SESSION_ID")
  fi

  response="$(curl -isS "$EXA_URL" \
    -H 'Content-Type: application/json' \
    -H 'Accept: application/json, text/event-stream' \
    "${session_header[@]}" \
    --data "$payload")"

  if [ -z "$EXA_SESSION_ID" ]; then
    EXA_SESSION_ID="$(printf '%s\n' "$response" | awk 'tolower($0) ~ /^mcp-session-id:/ { sub(/^[^:]+:[[:space:]]*/, ""); gsub(/\r/, ""); print; exit }')"
  fi

  printf '%s\n' "$response" | sed -n 's/^data: //p'
}

exa_init() {
  exa_rpc '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"exa-curl","version":"0.1.0"}}}' >/dev/null
  exa_rpc '{"jsonrpc":"2.0","method":"notifications/initialized"}' >/dev/null
}

exa_call() {
  local tool_name="$1"
  local arguments_json="$2"
  jq -nc --arg name "$tool_name" --argjson arguments "$arguments_json" \
    '{jsonrpc:"2.0",id:2,method:"tools/call",params:{name:$name,arguments:$arguments}}' |
    while IFS= read -r payload; do exa_rpc "$payload"; done
}

exa_init
exa_call web_search_exa '{"query":"latest AI safety research","objective":"Rank recent papers first; pull titles and dates.","numResults":5}'
```

Tool output format differs: `web_search_exa` returns formatted text, `web_search_advanced_exa` returns JSON text, and `web_fetch_exa` returns fetched page text. Hosted schema and package schema may differ; rely on `tools/list` for the endpoint being used.

## Perintah nyata

```bash
# 1. handshake langsung — cek server hidup dan versinya
curl -s --max-time 25 https://mcp.exa.ai/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  --data '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"probe","version":"0.1"}}}' \
  | head -c 400

# 2. daftar tool + schema (yang benar-benar dilayani endpoint)
curl -sN --max-time 25 'https://mcp.exa.ai/mcp?tools=web_search_exa,web_search_advanced_exa' \
  -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  --data '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' \
  | sed -n 's/^data: //p' | jq -r '.result.tools[].name'

# 3. pencarian berfilter lewat helper di atas
exa_init
exa_call web_search_advanced_exa '{"query":"Postgres 17 release notes","numResults":5,"category":"news"}'
```

## Research Practice

- For simple lookup, run one targeted `web_search_exa` call.
- For dated/current questions, calculate exact date ranges first and pass `startPublishedDate` / `endPublishedDate` through `web_search_advanced_exa`.
- For source-heavy tasks, fetch only the best URLs with `web_fetch_exa`; do not dump raw results into the final answer.
- For company/people/paper/news workflows, prefer `web_search_advanced_exa` categories rather than deprecated specialized tools.
- Mention source uncertainty when Exa returns sparse, conflicting, or old results.

## Jebakan

- **`tools=` query adalah whitelist.** Tool yang tidak disebutkan tidak muncul di `tools/list`;
  `web_search_advanced_exa` harus disebut eksplisit.
- **`objective` wajib di hosted `web_search_exa`.** Tanpa itu hosted menolak; npm 3.5.1 tidak
  menuntutnya, jadi uji manual dan uji skrip bisa berbeda.
- **Respons SSE, bukan JSON polos.** Ambil baris `data: ` dulu baru `jq`; satu respons bisa memuat
  beberapa event.
- **`Mcp-Session-Id` bisa tidak ada.** Jangan gagal bila header absen; teruskan tanpa header.
- **Format keluaran beda per tool.** `web_search_exa` teks terformat, advanced = JSON text,
  fetch = teks halaman. Jangan `jq` hasil `web_search_exa`.
- **Schema hosted ≠ npm.** `offset` di `web_fetch_exa` dan `decisions` di advanced tidak ada di npm;
  percaya `tools/list` endpoint yang dipakai.
- **Snippet bukan halaman.** Bila klaim bergantung pada detail, fetch URL-nya dan kutip bagian
  yang tepat; sebut tanggal akses.
- **Jangan storykan hasil kosong.** Hasil sedikit/konflik/ketinggalan zaman harus disebut.

## References

- Tool fields: `references/exa-tools.md`
- Core parameters: `references/core-parameters.md`

## Sumber

- https://docs.exa.ai/reference
- https://github.com/exa-labs/exa-mcp-server
- https://mcp.exa.ai/mcp
- https://exa.ai

## Verifikasi

- Jalankan `initialize` 2×; `serverInfo.version` harus sama (mis. `3.7.0`) dan respons stabil.
- `tools/list` harus memuat tool yang diminta di query `tools=`; uji satu nama tool palsu di
  `tools=` dan pastikan ia tidak muncul.
- Uji satu kasus salah: `tools/call` tanpa `objective` di hosted harus mengembalikan error JSON-RPC,
  bukan hasil kosong yang dianggap sukses.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/core-parameters.md` — Core Parameters
