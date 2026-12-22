---
name: peloton
description: Use when browsing Peloton classes or booking rides.
vendor: MuseAI-Skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# Peloton

## When to Use

- User asks to browse on-demand or live Peloton fitness classes, search classes by terms like "seated strength", or filter by discipline/duration/instructor.
- User asks to schedule, reschedule, or delete a class on their Peloton calendar, or generate a deeplink to a class.
- User asks about their Peloton connection state ("am I connected?", "disconnect").
- Bukan untuk: mengubah akun/profil Peloton (email, langganan, pembayaran), membaca data layanan fitness lain (itu `withings`/`apple-healthkit`), atau menebak kelas tanpa CLI — semua baca kelas lewat CLI `peloton`, bukan konstruksi URL manual.

## Purpose
Connect to Peloton to browse on-demand and live fitness classes, manage schedules, and book workouts.

## Alur Kerja

1. **Baca langsung tanpa preflight.** Untuk permintaan baca kelas, panggil perintah baca yang diminta; jangan tambah `peloton status`.
2. **Pencarian natural-language** → `peloton search-class --query "<teks>" --limit 10 --page 0`; presentasikan `body.classes[]`.
3. **Filter terstruktur** → ambil ID dari `peloton metadata-mappings`, lalu `peloton ride-archived` / `ride-live` dengan `--super-genre-id`, `--class-type-id`, `--instructor`.
4. **Live** → default jendela 7 hari: `--days 7 --exclude-complete true`.
5. **Jadwalkan** (permintaan jelas) → `schedule-event` (on-demand: `--ride-id`; live: `--join-token`), `reschedule-event`, `delete-scheduled-event`.
6. **Bila `not_connected`** → ikuti Auth: `peloton status` → minta konfirmasi eksplisit → `peloton authorize-url` sekali → tautan `[Connect Peloton](<connect_url>)` → cek `peloton status` lagi setelah callback.
7. **Verifikasi** hasil tulis: panggil ulang jadwal/status (atau `ride-live --days 7`) untuk memastikan event benar-benar ada/berubah.

## Tooling
Use the installed CLI directly from `PATH`.

Core auth commands:
- `peloton status`
- `peloton authorize-url`
- `peloton disconnect`

### Class Browsing
- `peloton ride-archived [--limit 10] [--page 0] [--fitness-discipline cycling] [--duration 1800] [--sort-by popularity] [--difficulty-level beginner] [--has-closed-captions true] [--super-genre-id <ID>] [--browse-category cycling] [--class-type-id <ID>] [--instructor <ID>] [--desc true]`
- `peloton ride-live [--limit 10] [--schedule-type live] [--exclude-complete true] [--days 7] [--fitness-discipline cycling] [--super-genre-id <ID>] [--browse-category cycling] [--class-type-id <ID>] [--instructor <ID>] [--desc true]`
- `peloton search-class --query "<text>" --limit 10 --page 0 [--include-raw] [--include-schema]` — search classes by natural-language or partner-provided terms such as "seated strength". Always pass `--limit` and `--page`; use `--limit 10 --page 0` unless the user asks for a different local result window. Use `--include-raw` or `--include-schema` only when inspecting the response shape.

Response structure: class browsing commands return a presentation-ready `body.classes[]` array. `search-class` also returns local-window fields: `body.count`, `body.total`, `body.page`, `body.limit`, `body.has_more`, and `body.pagination_mode: "local_window"`. Peloton search does not support API pagination; `--limit` and `--page` only slice the returned result set locally. For different results, refine the query instead of trying to fetch another provider page. Raw provider arrays may be present only for debug commands that request them.

Class reads preserve Peloton's raw epoch fields and add semantic
`class_scheduled_start_at`, `class_starts_at`, `class_ends_at`, and
`class_originally_aired_at` values with UTC and user-local forms when those
source fields are present. Prefer the semantic fields.

#### Filter IDs
- `peloton metadata-mappings` — returns all filter taxonomies: instructors, class_types, equipment, fitness_disciplines, difficulty_levels, and content_formats. Use the returned IDs for `--super-genre-id`, `--class-type-id`, and `--instructor` filters instead of hardcoding values.

### Scheduling
- `peloton schedule-event --ride-id <ID> --scheduled-start-time <EPOCH>` — schedule an on-demand class
- `peloton schedule-event --join-token <TOKEN>` — schedule a live class
- `peloton delete-scheduled-event --join-token <TOKEN>` — remove a scheduled class
- `peloton reschedule-event --join-token <TOKEN> --scheduled-start-time <EPOCH>` — move to new time

### Deeplinks
- `peloton deeplink --class-id <ID>` — generate a link to view the class in Peloton

## Perintah Nyata

```bash
# 0. CLI ada di PATH? (bukan preflight status untuk baca kelas)
command -v peloton && peloton --help | head -5

# 1. Pencarian kelas (wajib --limit + --page; window lokal)
peloton search-class --query "seated strength" --limit 10 --page 0 \
  | jq -r '.body.classes[] | [.title, .instructor.name, .duration_minutes] | @tsv'

# 2. Filter resmi: ambil ID dulu, jangan hardcode
peloton metadata-mappings | jq -r '.body.instructors[] | [.id, .name] | @tsv' | head -10
peloton metadata-mappings | jq -r '.body.class_types[] | [.id, .name] | @tsv' | head -10

# 3. Archived dengan filter (contoh: cycling 30 menit, beginner)
peloton ride-archived --limit 10 --page 0 --fitness-discipline cycling \
  --duration 1800 --difficulty-level beginner --sort-by popularity \
  | jq -r '.body.classes[] | [.title, .duration_minutes, .class_starts_at // "n/a"] | @tsv'

# 4. Live 7 hari, tanpa yang sudah selesai
peloton ride-live --limit 10 --schedule-type live --exclude-complete true --days 7 \
  | jq -r '.body.classes[] | [.title, .class_starts_at, .duration_minutes] | @tsv'

# 5. Jadwalkan on-demand pada epoch tertentu, lalu buktikan ada
ts=$(date -d '2027-01-05 07:00' +%s)
peloton schedule-event --ride-id "$RIDE_ID" --scheduled-start-time "$ts"
peloton ride-live --days 14 | jq -r '.body.classes[] | select(.class_starts_at|startswith("2027-01-05")) | .title'

# 6. Deeplink kelas untuk dibagikan
peloton deeplink --class-id "$CLASS_ID"

# 7. Hanya bila not_connected / user minta kelola koneksi
peloton status
```

## Auth
Peloton is an OAuth-backed skill.

For normal class reads, call the requested read command directly; do not add a `peloton status` preflight. If a command reports `not_connected`, or the user asks to manage the connection:
1. Run `peloton status`.
2. If status is `not_connected`, complete the link flow first.
3. Before running `peloton authorize-url`, ask for explicit confirmation:
   - state the provider name: `peloton`
   - warn: `This stores a persistent access token for Peloton. Your assistant will have ongoing access until you disconnect it locally or revoke it in Peloton settings.`
   - never show raw OAuth scope strings or scope names in the connection message
4. Run `peloton authorize-url` once. When `connect_url` is present, replace `<connect_url>` with the returned URL and share exactly this Markdown link: `[Connect Peloton](<connect_url>)`; do not paste the raw URL separately.
5. Do not call `peloton authorize-url` again while waiting for the user to approve the link or for the callback to complete; use `peloton status` to check pending connection state.
6. After callback completion, run `peloton status` again and continue only when status is `connected`. If status is still `not_connected`, say the connection is still pending or failed and ask whether to generate a new link.

Credential storage:
- Never print `client_secret`, `access_token`, or `refresh_token`.

## Operating Rules
1. For account linking, follow the Auth section.
2. Do not show raw internal identifiers, difficulty scores, star ratings, rating counts, or class URLs in user-facing results unless the user explicitly asks for technical/debug details. Use titles, instructor names, and times for fallback text.
3. For natural-language class searches, call `peloton search-class` with `--limit 10 --page 0`. Use `ride-archived` only when the user requests its structured filters or unsearched archived browsing. Present the returned `body.classes[]` with `widget.create`, using `kind: "list"` and a list title and `items` inside `data`. Put each class title in `title`, instructor and `duration_minutes` in `subtitle`, and a relevant class time in `tertiary_title` when available. Copy `thumbnail_url` into `image_url` when present. Use `type: "link"` with `data.url` copied from the returned HTTP(S) `deeplink_url`; use `type: "generic"` when no such link is returned. Place the returned `embed_token` in the reply. Do not duplicate the class list in plain text. If there are no classes, say so; if widget creation fails, use concise Markdown bullets with title, instructor, and duration. Do not print class IDs or image CDN URLs as text.
4. For other class browsing commands, use the same list presentation with `body.classes[]`. Use raw provider arrays only for requested debugging. Do not construct class URLs yourself.
5. Use the CLI-provided `duration_minutes` field for displaying class duration.
6. For live classes, default to a 7-day window using `--days 7 --exclude-complete true`.
7. Scheduling and deleting scheduled classes may proceed from a clear, unambiguous user request without an additional confirmation.
8. Token refresh on expired-token errors is automatic. If API calls still fail after auto-refresh, re-check `peloton status` and re-link if needed.

## Jebakan

- **`peloton status` sebagai preflight untuk baca kelas.** Tidak perlu; hanya menambah latensi dan bisa memicu alur Auth.
- **Hardcode ID instructor/class-type.** Ambil dari `peloton metadata-mappings`; ID bisa berubah per akun/versi.
- **Mencoba halaman kedua lewat `--page`.** Peloton search tidak mendukung paginasi API; `--page` hanya memotong hasil lokal. Perbaiki query, jangan "halaman berikutnya".
- **Mencetak ID kelas, skor kesulitan, rating, atau URL CDN apa adanya** ke user (kecuali diminta debug).
- **Memasang `--limit` besar untuk "semua kelas".** Default 10; batasi window dan sebut jumlah total (`body.total`).
- **Menjadwalkan live tanpa `--join-token`** atau on-demand tanpa `--ride-id`; keduanya jalur berbeda.
- **Mengulang `authorize-url` saat menunggu callback** — cek `peloton status`, jangan buat tautan baru.
- **Menganggap status `not_connected` setelah callback = gagal permanen**; tanya user mau tautan baru atau belum.
- **Epoch salah satuan** (detik vs milidetik) saat `--scheduled-start-time` — konversi dengan `date +%s`.
- **Kelas sudah lewat** tetap dijadwalkan pada `ride-live`; pakai `--exclude-complete true`.

## Verifikasi

- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Setelah `schedule-event`/`delete-scheduled-event`, panggil ulang daftar jadwal untuk membuktikan perubahan.

## Sumber

- https://www.onepeloton.com/ — katalog kelas & jadwal publik (acuan judul/durasi yang ditampilkan CLI).
- https://api.onepeloton.com/api/v2/ride/archived?limit=1 — endpoint kelas publik; 401 tanpa sesi (bukti bahwa auth diperlukan).
- https://github.com/geudrik/peloton-client-library — klien tidak resmi (bentuk endpoint auth/kelas yang sama).
- https://members.onepeloton.com/ — halaman member tempat jadwal & deeplink mendarat.
