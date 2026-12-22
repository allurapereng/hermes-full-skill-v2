---
name: flightaware
description: "Use when tracking a flight or checking its status."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: MuseAI-Skills
tags: [flightaware, flight, status, tracking, aeroapi]
triggers: ["where is my flight", "flight status", "flight arrival delay", "track a flight", "canonical flight number"]
dependencies: ["koneksi FlightAware terbundel", "tidak perlu API key pengguna"]
metadata:
  hermes:
    category: agent
    related_skills: ["flightaware", "travel-planning", "booking"]
---

# FlightAware

## When to use

- Pengguna bertanya status atau posisi penerbangan tertentu ("where is my flight", "is UA123 on time", "when does it land").
- Pengguna ingin cek keberangkatan/kedatangan, gate, atau riwayat penerbangan pada tanggal tertentu.
- Pengguna menyebut nomor penerbangan ambigu dan perlu dinormalkan ke nomor ICAO.
- **Bukan untuk:** memesan tiket, mengubah reservasi, menghubungi maskapai, info bagasi/kebijakan/terminal (pakai web search dan katakan sumbernya), atau melacak penerbangan yang diblokir/datang tanpa data.

## Connecting

There is nothing for the user to connect and no key to enter. Run `flightaware status` to check it is reachable, or `flightaware status --verify` to also confirm a live read works. If status comes back unavailable, tell the user FlightAware is not reachable from this device right now and try again later. Never ask the user for a FlightAware API key.

## Alur kerja

1. Cek ketersambungan: `flightaware status --verify`. Bila tidak tersedia, sampaikan terus terang dan jangan mengarang data.
2. Normalkan nomor penerbangan. Utamakan nomor ICAO maskapai (`UAL123`, bukan `UA123`). Bila ambigu, selesaikan dulu dengan `canonical-flight`.
3. Ambil penerbangan pada tanggal yang benar; pilih leg yang tepat bila ada code-share atau beberapa segmen. Jangan menebak `fa_flight_id`.
4. Untuk "where is my flight", ambil flight dulu, lalu posisi/track-nya.
5. Baca field waktu semantik (`scheduled_gate_departure_at`, `estimated_takeoff_at`, `actual_landing_at`, `scheduled_gate_arrival_at`) dan balas memakai nilai `user_local`. Untuk sampel posisi, pakai `position_observed_at`.
6. Untuk pembatalan, ikuti aturan bukti di bawah sebelum menyatakan "dibatalkan".
7. Balas dalam bahasa biasa tentang penerbangannya; jangan tampilkan perintah, id, token, atau kode status mentah.

## Perintah nyata

```bash
flightaware status --verify
flightaware --help
flightaware <command> --help
flightaware canonical-flight --help
```

Untuk hal di luar alur umum (lookup pemilik/tipe pesawat, query rute dan jumlah, sintaks pencarian lanjutan), pakai `flightaware --help` lalu `flightaware <command> --help` untuk opsi spesifik.

## Rules

- Use the airline's ICAO flight number when you can (`UAL123`, not `UA123`). If the user's flight number is ambiguous, resolve it with `canonical-flight` first.
- For "where is my flight", get the flight first, pick the right date and leg, then look up its position or track. Do not guess an `fa_flight_id`.
- A cancellation is a high-impact terminal claim. Never report it as confirmed or stop a flight watch from `cancelled: true` alone. If the flight carries `muse_cancellation_evidence.classification: conflicting_provider_fields`, recheck the exact dated leg. If the fields still conflict, seek confirmation from an airline or airport source; otherwise say the cancellation is unconfirmed and keep monitoring. Only treat the cancellation as confirmed when FlightAware's boolean and status text agree, or an independent source confirms it.
- If FlightAware says a flight or aircraft is blocked or has no data, tell the user plainly and do not try to work around it.
- Flight reads preserve AeroAPI's raw times and add semantic UTC/user-local fields such as `scheduled_gate_departure_at`, `estimated_takeoff_at`, `actual_landing_at`, and `scheduled_gate_arrival_at`. Prefer their `user_local` values in replies. Position samples similarly add `position_observed_at`.
- FlightAware does not cover airline policies, terminal maps, baggage, booking, or customer service. For those, use web search and make clear which details came from the web rather than FlightAware.
- Reply in plain language about the flight, not about how you looked it up. Do not show the user commands, ids, tokens, or raw status codes.

## Limits

- You can't book travel, buy tickets, change a reservation, or contact an airline or airport.
- Filing a flight intent changes state in FlightAware, so only do it when the user clearly asks and the exact flight is unambiguous; no additional confirmation is required.

## Jebakan

- Jangan menjawab "dibatalkan" hanya dari `cancelled: true`; cek keselarasan boolean dan teks status atau sumber independen.
- Jangan memakai tanggal hari ini secara otomatis untuk penerbangan yang disebut dengan tanggal lain.
- Jangan menampilkan `fa_flight_id` atau raw status ke pengguna.
- Jangan meminta API key FlightAware ke pengguna.
- Data diblokir bukan "tidak ada penerbangan"; katakan datanya diblokir/tidak tersedia.

## Verifikasi

- Jalankan `flightaware status --verify` dan pastikan read hidup berhasil sebelum lookup.
- Untuk satu penerbangan, cocokkan ICAO ident, tanggal, dan leg sebelum membaca posisi.
- Uji satu kasus salah (nomor penerbangan tidak ada atau tanggal tanpa leg); jawaban harus menyatakan tidak ditemukan, bukan flight lain.
- Pastikan jawaban akhir memakai waktu `user_local` dan tidak membocorkan command/id internal.

## Detail references

- `references/common-flows.md` — Common flows

## Sumber

- https://flightaware.com/commercial/aeroapi — AeroAPI, cakupan endpoint dan data penerbangan.
- https://static.flightaware.com/rsrc/aeroapi/aeroapi-openapi.yml — spesifikasi OpenAPI AeroAPI (flight, position, history).
- https://www.flightaware.com/aeroapi/portal/documentationoverview — dokumentasi developer AeroAPI.
- https://www.flightaware.com/commercial/aeroapi/faq.rvt — FAQ status penerbangan dan interpretasi hasil.
