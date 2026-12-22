---
name: duffel
description: "Use when searching, booking or managing Duffel flights."
vendor: MuseAI-Skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# Duffel Flight Booking

## Pemicu

- Pengguna minta mencari, membandingkan, memesan, atau mengelola penerbangan lewat Duffel.
- Perlu memilih kursi, mengisi data penumpang, atau memvalidasi booking sebelum bayar.
- Perlu status order, quote pembatalan, atau membatalkan booking yang sudah ada.

**Bukan untuk:** hotel/akomodasi (`booking`); melacak status penerbangan live (`flightaware`); riset tarif umum tanpa booking (`flight-fare-research`); membayar tanpa persetujuan pengguna.

## When to use

- Use Duffel to search, book, pay for, or manage flights.
- Ada tugas nyata yang butuh prosedur ini, bukan sekadar membaca.

- Bukan untuk: pekerjaan satu perintah tunggal yang bisa dijalankan langsung di terminal.

## Seats

Use `seat-options` only after shortlisting. It returns passenger-specific,
bookable Duffel services; an omitted seat is unavailable, while `$0.00` is a
bookable seat with no added fee. Use `row` and `section` for adjacency. Seats on
opposite sides of an aisle are not adjacent. Seat maps are carrier-dependent
and inventory remains live.

Choose at most one seat per passenger per segment. Do not duplicate a seat.
Pass every choice to validation and booking using the returned one-based
passenger and segment numbers:

```sh
duffel validate-booking --offer-id off_… --booking-json '{...}' \
  --seat 1:1:28B --seat 2:1:28C
```

## Passenger details

After offer selection, ask in chat for only the values required by the booking
JSON or validation:

- each traveler's legal given/family name, birth date, title, and gender;
- one reachable trip email and phone, reusable for passengers when designated
  as their shared contact;
- the accompanying adult for each lap infant; and
- passport details only when validation requires them.

Use chat-supplied values only for this checkout; do not persist them elsewhere
or repeat them to the user. Never request payment-card data or account
credentials in chat.

Allowed titles are `mr`, `ms`, `mrs`, `miss`, and `dr`; gender is `m` or `f`.
A required passport uses `type: "passport"`, its number as
`unique_identifier`, a two-letter uppercase `issuing_country_code`, and
`expires_on` in `YYYY-MM-DD`. Do not send an empty document, invent identity
data, or ticket an unborn traveler; explain that booking must wait until birth.
Do not promise the same fare, availability, or adjacent seats later.

Mention loyalty once. If the user wants an account attached, collect its airline
IATA code and account number in chat and add it to the matching passenger's
`loyalty_programme_accounts`. Validation must confirm support and attachment;
omit a failed account only with the user's agreement. Mention optional seat
availability once without blocking.

Keep passengers in search order. Do not include Duffel passenger ids or fields
owned by the CLI (`id`, `infant_passenger_id`, `user_id`, `type`,
`selected_offers`, `services`, `payment`, or `payments`). The CLI assigns offer
slots, validates age/type compatibility, and rejects other undocumented fields
before checkout.

```json
{
  "data": {
    "passengers": [{
      "given_name": "Legal given name",
      "family_name": "Legal family name",
      "born_on": "1990-01-01",
      "title": "ms",
      "gender": "f",
      "email": "trip-contact@example.com",
      "phone_number": "+14155550123",
      "loyalty_programme_accounts": [
        {"airline_iata_code": "UA", "account_number": "…"}
      ]
    }]
  }
```

For a lap infant, add `"accompanying_adult": 1`, using the adult's one-based
position in the passenger array.

## Validate before payment

```sh
duffel validate-booking --offer-id off_… --booking-json '{...}'
```

Validation refreshes the live offer and checks expiry/current total, passenger
count/order/ages/types, required contacts and documents, lap-infant linkage,
seats, and loyalty. It creates no Stripe request and has no HITL. Ask for every
`required_missing` or `invalid` item together and rerun. Optional omissions do
not block, but requested loyalty must not be silently discarded.

Before `book`, compare every `selected_offer.slices[].from` and `.to` with the
chosen airports. Stop on any mismatch. Do not infer a route from search args,
flight number, or city name.

A first booking may require the user's account email and legal name for
a Duffel payment profile. This is not a passenger and is created internally
only after purchase approval. When validation requests it, pass the same values
to validation and booking:

```sh
duffel validate-booking --offer-id off_… --booking-json '{...}' \
  --customer-email owner@example.com \
  --customer-given-name Account --customer-family-name Owner
```

## Review, cancellation, and limits

```sh
duffel booking-status
duffel booking-status ord_…
duffel cancellation-quote ord_…
duffel cancel-booking ore_…
```

Without an id, `booking-status` lists locally authorized orders and can recover
a lost order id. `cancellation-quote` does not cancel; report its exact known
refund, destination, airline credits, and expiry. A null refund amount is
unknown, not zero: say that the carrier did not provide a quote. `cancel-booking`
re-checks the exact quote and asks once before the irreversible cancellation.
Do not invent an unknown refund or fee.

Unsupported: paid bags or other services, partial-passenger cancellation,
date/time or name changes, pets, unaccompanied-minor service, check-in, and
boarding passes. Do not improvise with raw APIs; direct the user to the
airline or support.

## Approval rules

- No HITL: search, seat options, validation, booking status, cancellation quote.
- Exactly one HITL: native `book`, airline browser checkout, or cancellation. The
  airline browser checkout uses the same single purchase-approval boundary as
  `book`.
- Any change to flight, date, passengers, fare, services, or total requires a
  fresh purchase approval.
- Retry `search` only when its response explicitly says `retriable: true`;
  successful, duplicate, in-progress, terminal, and budget-exhausted searches
  must not be repeated in the same turn. Other reads may be retried. Do not
  automatically retry an ambiguous mutation.

## Alur kerja

1. `search` offer; saring 2-3 kandidat sebelum memilih (jangan pilih dari daftar panjang tanpa alasan).
2. Setelah shortlist, `seat-options` untuk kursi yang benar-benar bisa dipesan.
3. Kumpulkan data penumpang hanya yang diminta booking JSON/validasi; jangan minta data kartu di chat.
4. `validate-booking`; minta semua item `required_missing`/`invalid` sekaligus, lalu ulangi.
5. Sebelum `book`: bandingkan `selected_offer.slices[].from/.to` dengan bandara yang dipilih; stop bila beda.
6. Butuh persetujuan pembelian tepat satu kali; perubahan apa pun butuh persetujuan baru.
7. Setelah booking: `booking-status`; pembatalan lewat `cancellation-quote` lalu `cancel-booking`.

## Perintah nyata

```bash
duffel validate-booking --offer-id off_... --booking-json '{...}' --seat 1:1:28B --seat 2:1:28C
duffel validate-booking --offer-id off_... --booking-json '{...}' \
  --customer-email owner@example.com --customer-given-name Account --customer-family-name Owner
duffel booking-status
duffel booking-status ord_...
duffel cancellation-quote ord_...
duffel cancel-booking ore_...
```

## Jebakan

Daftar lengkap ada di bagian Seats/Passenger details/Approval rules; yang paling sering kena:

- Kursi tidak disebut = tidak tersedia; `$0.00` berarti bisa dipesan tanpa biaya tambahan.
- Maksimal satu kursi per penumpang per segmen; nomor penumpang/segmen di `--seat` berbasis satu.
- Jangan kirim field milik CLI (`id`, `infant_passenger_id`, `type`, `selected_offers`, `services`, `payment`).
- Validasi me-refresh offer; total/expiry bisa berubah. Jangan janjikan tarif yang sama nanti.
- Bayi pangkuan butuh `accompanying_adult` dengan posisi (1-based) orang dewasa.
- Refund `null` = belum tahu, bukan nol; katakan carrier belum memberi quote.
- Retry `search` hanya bila respons eksplisit `retriable: true`; mutasi ambigu jangan auto-retry.
- Layanan tak didukung (bagasi berbayar, ganti tanggal/nama, pets, check-in) -> arahkan ke airline/support, jangan raw API.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/search-and-compare.md` — Search and compare
- `references/tracked-fare-monitoring.md` — Tracked fare monitoring
- `references/book-once.md` — Book once
- `references/when-to-use.md` — When to Use
- `references/recovery.md` — Recovery
- `references/booking-flow.md` — Booking flow

## Sumber

- https://duffel.com/docs/api/overview — autentikasi, versi API, konvensi
- https://duffel.com/docs/api/v2/offer-requests/create-offer-request — pencarian offer
- https://duffel.com/docs/api/v2/seat-maps — kursi per segmen
- https://duffel.com/docs/api/v2/orders/create-order — membuat order setelah validasi
