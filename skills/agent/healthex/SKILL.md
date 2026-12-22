---
name: healthex
description: "Use when querying HealthEx personal health records."
vendor: MuseAI-Skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# HealthEx (OAuth + MCP Health Records)

## Pemicu

- Pengguna bertanya tentang data medisnya: obat, hasil lab, diagnosis, riwayat, imunisasi, kunjungan.
- Jawaban butuh konteks kesehatan: rencana diet/workout, persiapan ke dokter, kebutuhan kesehatan perjalanan, kualitas tidur/stres.

**Bukan untuk:** hasil lab Function Health (`function-health`); data Apple HealthKit (`apple-healthkit`); Google Health Connect (`google-health-connect`); data perangkat Withings (`withings`).

## When to Use
Use to connect HealthEx and ask questions about your.


## Purpose
Query patient health records through the HealthEx MCP server. Supports conditions, medications, allergies, lab results, vitals, immunizations, procedures, encounters, clinical notes, and health summaries.

Activate this skill when:
- The user asks about their medical data, prescriptions, test results, diagnoses, or health history
- A response would benefit from the user's health context — e.g. diet or meal plans, workout plans, fitness assessments, travel health needs, doctor visit prep, or sleep/stress optimization

## Tooling
Use:
```sh
$JARVIS_BIN_DIR/healthex <subcommand>
```

Subcommands:
- `status` — check connector status (`connected`, `available`, or `unknown`). JSON output: `{ ok, provider, status, config_path, reason }`.
- `setup` — write OAuth defaults with PKCE enabled. JSON output: `{ ok, provider, status, config_path }`.
- `disconnect` — remove stored OAuth credentials and tokens. JSON output: `{ ok, action, config_path, removed }`.
- `authorize-url [--state <state>]` — generate PKCE authorize URL. JSON output: `{ ok, authorize_url, connect_url, state }`. Present `connect_url` to the user (the provider `authorize_url` is for server resolution).
- `refresh` — refresh the access token (public client). JSON output: `{ ok, provider, status, config_path }`. Rarely needed directly — `mcp-call` auto-refreshes on 401.
- `mcp-list` — list available MCP tools. JSON output: `{ ok, result }` where result contains the tools array.
- `mcp-call --tool <name> [--args '<json>']` — call an MCP tool. JSON output: `{ ok, result }`. Auto-refreshes token on 401.

## Connection Guard
Before any HealthEx data access:
1. Run `healthex status`.
2. If status is `connected`, proceed to data access.
3. Run `healthex authorize-url` to generate the link. When `connect_url` is present, replace `<connect_url>` with the returned URL and present a **single message** containing exactly the Markdown link `[Connect HealthEx](<connect_url>)` (never paste the raw URL separately) followed by these consent details:
   - What is being connected: **HealthEx** — a service that aggregates health records from your healthcare providers
   - What access is granted: **read-only** access to conditions, medications, allergies, lab results, vitals, immunizations, procedures, encounters, and clinical notes
   - Duration: access persists until you revoke it from your HealthEx account
   - How data is used: connecting HealthEx unlocks personalized health guidance — like explaining lab results, prepping for doctor visits, and understanding medications — all based on your actual health data
4. After callback completion, run `healthex status` again and continue only when status is `connected`.

## Data Retrieval Strategy

Start broad, then go deep based on the user's question.

**Step 1 — Overview:** Pull the categories relevant to the question using the per-category tools (`get_conditions`, `get_medications`, `get_vitals`, `get_allergies`, `get_labs`, …). These return data reliably. `get_health_summary` is a convenience aggregator that is comparatively slow and frequently gets backgrounded (see "Handling Slow or Backgrounded Calls" below); do **not** rely on it as your only context source. Use it only when the user explicitly asks for a single overall summary, and always alongside the per-category tools.

**Step 2 — Targeted pulls:** Based on the question type, pull the right detail:

| User intent | Primary tools | Secondary tools |
|---|---|---|
| "What's my health summary?" | `get_conditions`, `get_medications`, `get_labs`, `get_vitals` | `get_health_summary` (optional) |
| Symptom or "should I see a doctor?" | `get_conditions`, `get_medications`, `get_vitals` | `get_labs`, `get_visits` |
| Lab results / bloodwork | `get_labs` | `get_conditions` (for context) |
| Medication questions | `get_medications` | `get_conditions`, `get_allergies` |
| Diet or meal plan | `get_conditions`, `get_medications`, `get_allergies`, `get_labs` | — |
| Workout or fitness plan | `get_conditions`, `get_vitals`, `get_medications` | `get_labs` |
| Doctor visit prep | `get_labs`, `get_medications`, `get_vitals`, `get_conditions` | `get_visits`, `get_immunizations` |
| Travel health | `get_immunizations`, `get_medications`, `get_conditions` | `get_allergies` |
| "Am I up to date on screenings?" | `get_labs`, `get_immunizations`, `get_visits` | `get_procedures` |

**Step 3 — Run `mcp-list` if needed.** If you need a tool not listed above or want to check parameter schemas, run `healthex mcp-list` to discover all available tools and their arguments.

## Handling Slow or Backgrounded Calls

Some calls (especially `get_health_summary`) can run long enough that the `exec` tool **backgrounds** them and returns a process handle instead of the result, e.g.:

```json
{ "sessionId": "proc_abc123", "status": "running" }
```

This is **not** the answer and contains **no health data**. If you see `"status": "running"` (or any process handle without a completed result):
1. **Poll the backgrounded process to completion** before answering — re-check it until its status is `completed`, then read its actual `stdout`.
2. If it has not completed after a reasonable wait, **fall back to the per-category tools** (`get_conditions`, `get_medications`, `get_labs`, `get_vitals`, …), which return data reliably.
3. **Never** treat a `running`/handle response as if it were the user's data, and never infer or invent values from it.

## Alur kerja

1. `healthex status`; hanya lanjut bila `connected`.
2. Bila belum: `authorize-url`, kirim SATU pesan berisi link `[Connect HealthEx](<connect_url>)` + detail consent, lalu cek `status` lagi setelah callback.
3. Tarik per kategori sesuai intent (tabel Data Retrieval Strategy), mulai dari `get_conditions`/`get_medications`/`get_labs`/`get_vitals`.
4. `get_health_summary` hanya bila diminta eksplisit dan selalu ditemani tool per kategori.
5. Bila perlu tool/parameter lain: `mcp-list` untuk melihat skema.
6. Panggilan yang di-background (`status: running`) di-poll sampai selesai; bila tetap lama, fallback ke tool per kategori.
7. Jawab hanya dari hasil yang terbaca; jangan mengisi nilai yang tidak ada.

## Perintah nyata

```bash
$JARVIS_BIN_DIR/healthex status
$JARVIS_BIN_DIR/healthex authorize-url
$JARVIS_BIN_DIR/healthex mcp-list | jq -r '.result.tools[].name'
$JARVIS_BIN_DIR/healthex mcp-call --tool get_labs --args '{}'
$JARVIS_BIN_DIR/healthex mcp-call --tool get_conditions --args '{"limit":50}' | jq '.result'
$JARVIS_BIN_DIR/healthex refresh
$JARVIS_BIN_DIR/healthex disconnect
```

## Jebakan

Daftar lengkap ada di bagian Connection Guard dan Handling Slow or Backgrounded Calls; yang paling sering kena:

- Status bukan `connected` -> jangan akses data; jangan anggap `available` sudah terhubung.
- `connect_url` harus jadi satu-satunya link Markdown; jangan tempel URL mentah terpisah.
- `get_health_summary` lambat dan sering di-background; jangan jadikan satu-satunya sumber.
- Respons `{ "status": "running" }` bukan data; poll dulu, fallback bila perlu.
- Jangan pernah mengarang nilai lab/vital; data kosong = katakan kosong.
- `mcp-call` auto-refresh saat 401; `refresh` manual jarang perlu.
- `disconnect` menghapus token/credentials tersimpan; lakukan hanya bila diminta.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
## Detail references
- `references/pagination.md` — Pagination
- `references/clinical-insight-patterns.md` — Clinical Insight Patterns
- `references/operating-rules.md` — Operating Rules
- `references/no-real-data-never-fabricate-highest-priorit.md` — No Real Data → Never Fabricate (highest-priority safety rule)

## Sumber

- https://www.healthex.io/ — layanan agregasi rekam medis HealthEx
- https://modelcontextprotocol.io/docs/getting-started/intro — protokol MCP yang dipakai server
- https://oauth.net/2/pkce/ — alur OAuth PKCE (public client)
- https://developers.google.com/identity/protocols/oauth2 — dasar alur OAuth 2.0
