---
name: ticketmaster
description: "Use when finding Ticketmaster events, seats, prices."
vendor: MuseAI-Skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# Ticketmaster

## Pemicu

- Pengguna menyebut konser, pertandingan, festival, atau "tiket" dan mau lihat jadwal, harga, atau kursi.
- Ada nama artis/tim + kota/tanggal, atau permintaan "tiket termurah" / "kursi terbaik" / "buat berdua".
- Butuh detail satu event (ID dari search-events) atau 3–5 grup kursi dengan harga total rombongan.

**Bukan untuk:** booking pesawat/hotel atau alur checkout lintas kategori (`booking`); data tiket di luar Ticketmaster; membeli tiket tanpa konfirmasi pengguna.

## When to Use
Search Ticketmaster events and seats with pricing.


## Purpose
Search events and get smart Ticketmaster seat recommendations.

For a user-facing event-ticket search or purchase, first read
`/opt/hatch/skills/booking/SKILL.md`,
`/opt/hatch/skills/booking/references/tickets.md`, and
`/opt/hatch/skills/booking/references/presentation.md`. Those files define the
routing, presentation, browser checkout, and commitment rules. Use this file
for the Ticketmaster CLI contract. Do not call `seat-view-carousel`, create
HTML, or use `widget.create` for a booking flow. Use the compact Markdown ticket
table and optional verified Markdown images.
Do not call `create_options` for ticket choices or checkout decisions.

## Output

Commands return JSON from Ticketmaster. Do not expect an
`ok` wrapper around endpoint output.

The CLI maps snake_case query params to Ticketmaster camelCase API params. The
response body is the raw Ticketmaster payload unless this CLI adds explicit
convenience fields for local rendering.

**search-events**: raw Ticketmaster Discovery search response. Events are in
`_embedded.events[]`; pagination is in `page`. For each event, use `id` as the
event ID for follow-up calls, `name` for the title, `url` for the public
Ticketmaster page, `dates.start.localDate`, `dates.start.localTime`, and
`dates.start.dateTime` for timing, `_embedded.venues[0]` for venue/city/state,
and `priceRanges[]` when Ticketmaster includes search-level pricing.
Each event may add `tmol_available`. When it is `false`, `url` and the
`tmMarketPlace` outlet URL are omitted and `box_office_url` contains a sanitized
venue link or `null`. An absent `tmol_available` means availability is unknown.

**event-details**: raw Ticketmaster Discovery event object. Read fields
directly from the event: `id`, `name`, `url`, `dates.start.*`,
`dates.timezone`, `dates.status.code`, `priceRanges[]`, `classifications[]`,
`images[]`, `_embedded.venues[]`, `_embedded.attractions[]`, and `_links`.

Timed event reads add `event_starts_at` / `event_ends_at` with canonical UTC
and user-local forms, plus runtime-generated `retrieved_at`. Prefer the
user-local form when answering; date-only event fields remain dates.

**top-picks**: raw Ticketmaster Top Picks response with CLI convenience fields
added for carousel rendering when available.

Top-picks contains `picks[]`, `_embedded.offer[]`, `eventDetails`, and `page`.
Seat-level pricing lives in `_embedded.offer[]`, keyed by `offerId`; each pick
references offers through `picks[].offers[]`. Use the first referenced matching
offer as the primary displayed price. `_embedded.offer[].totalPrice` is the
price **per ticket**, not the total for the requested quantity. Multiply it by
the requested quantity and show that computed full-party amount as the primary
price; label the per-ticket amount separately only when useful. Do not label one
ticket's `totalPrice` as the pair or party total. If
`eventDetails.allInclusivePricing` is true, say the displayed per-ticket price
and computed party total include fees and show
`eventDetails.listingsDisclaimer` when present. You may show `faceValue` only
as additional context, not as the main price.

Ticketmaster may return both camelCase and snake_case duplicates. Use this
precedence when reading fields:
- Checkout URL: `pick.redirect_url || pick.redirectUrl`
- Seat image: `pick.snapshot_image_url || pick.snapshotImageUrl || pick.snapshotURL`
- Price: `pick.total_price || _embedded.offer[offerId].totalPrice`

The CLI may add these convenience fields for carousel rendering:
`venue_map_url`, `snapshotURL`, `snapshot_image_url`, `redirect_url`,
`total_price`, `face_value`, and `currency`.

Each pick may include: `{ type, selection, section, row, seats, area, quality, descriptions, listingDetails, offers, snapshotImageUrl, redirectUrl }`.

**seat-view-carousel**: Legacy HTML output. Do not use it in a booking flow.
Images are Ticketmaster-hosted, for example
`https://app.ticketmaster.com/maps/geometry/...`. Checkout URLs must be valid
HTTPS URLs; `https://ticketmaster.evyy.net/...` affiliate redirect URLs with
preselected seats are valid when returned.

Do not generate or render the carousel or a buy-now list widget in a booking
flow. Put three to five exact ticket groups in the booking skill's Markdown
table. A verified `snapshot_image_url` may appear below the table with ordinary
Markdown image syntax and an exact section label. Keep each valid checkout URL
as a compact Markdown link in the relevant option or next action.

## Auth
No user setup is required for Ticketmaster service access.

## Alur kerja

1. Cari event: `ticketmaster search-events --keyword "<acara>" --city "<kota>" --size 5 --sort date,asc`; ambil `id` dari `_embedded.events[]`.
2. Baca `tmol_available`: bila `false`, event tidak dijual di Ticketmaster — jangan lanjut ke `top-picks`.
3. Ambil detail: `ticketmaster event-details --event-id <ID>` untuk `dates.start`, zona waktu, venue, `classifications`.
4. Minta kursi: `ticketmaster top-picks --event-id <ID> --quantity N --sort listprice` (hemat) atau `--sort quality` (terbaik).
5. Cocokkan `picks[].offers[]` ke `_embedded.offer[].offerId`; ambil `totalPrice` (per tiket) lalu kalikan `--quantity`.
6. Sajikan 3–5 opsi dalam tabel Markdown + link `redirect_url || redirectUrl`; `snapshot_image_url` hanya bila URL valid.

## Perintah nyata

```bash
ticketmaster search-events --keyword "Lakers" --city "Los Angeles" --size 5 --sort date,asc \
  | jq -r '._embedded.events[] | [.id,.name,.dates.start.localDate] | @tsv'
ticketmaster event-details --event-id vvG1IZ_AKnSEae \
  | jq '{name, start:.dates.start, venue:._embedded.venues[0].name}'
ticketmaster top-picks --event-id vvG1IZ_AKnSEae --quantity 2 --sort listprice \
  | jq -r '.picks[] | [.section,.row,(.seats|tostring),.total_price] | @tsv'
ticketmaster top-picks --event-id vvG1IZ_AKnSEae --quantity 4 --sort quality --limit 20 \
  | jq -r '.picks[].section' | sort -u
ticketmaster top-picks --event-id vvG1IZ_AKnSEae --quantity 2 --selection Standard --sort listprice \
  | jq '.eventDetails.allInclusivePricing'
```

Catatan lingkungan: CLI `ticketmaster` disediakan runtime Muse (tidak ada di PATH shell biasa).

## Jebakan

- `priceRanges[]` di search-events sering absen atau tidak lengkap; jangan bilang "harga tidak tersedia" — panggil `top-picks`.
- `_embedded.offer[].totalPrice` adalah harga **per tiket**: total rombongan = `totalPrice × quantity`.
- Respons bisa memuat duplikat camelCase/snake_case; pakai `pick.redirect_url || pick.redirectUrl`, `pick.snapshot_image_url || pick.snapshotImageUrl || pick.snapshotURL`.
- `tmol_available: false` → `url` dihapus; pakai `box_office_url`, dan bila `null` jangan karang link.
- Jangan panggil `seat-view-carousel` atau `create_options` di alur booking; cukup tabel Markdown + link ringkas.
- Field `error` di respons dilewati diam-diam, jangan ditampilkan ke pengguna.
- `--sections` jangan ditebak: nama section tiap venue beda; ambil daftar dulu lewat `--sort quality --limit 20`.
- `allInclusivePricing: true` → sebut harga sudah termasuk biaya dan tampilkan `listingsDisclaimer`.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/operating-rules.md` — Operating Rules
- `references/tooling.md` — Tooling

## Sumber

- https://developer.ticketmaster.com/products-and-docs/apis/discovery-api/v2/ — kontrak Discovery API v2 (search, event, offer)
- https://developer.ticketmaster.com/products-and-docs/tutorials/events-search/search_events_with_discovery_api/ — alur search-events dan field respons
- https://developer.ticketmaster.com/products-and-docs/apis/discovery-api/v2/#search-events-v2 — semantik parameter dan pagination
