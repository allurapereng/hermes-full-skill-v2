---
name: tessie
description: "Use when inspecting or controlling a Tesla via Tessie."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: MuseAI-Skills
tags: [tesla, tessie, vehicle, api, commands]
triggers: ["check Tesla battery", "Tessie vehicle status", "unlock my Tesla", "tessie-api command", "Tesla range and charging state"]
dependencies: ["CLI tessie-api terpasang", "token Tessie tersimpan atau alur authorize-url", "VIN kendaraan"]
metadata:
  hermes:
    category: agent
    related_skills: ["tessie", "tesla", "tessie"]
---

# Tessie (Tesla Vehicle Control)

## When to use

- Memeriksa status/state Tesla (baterai, jangkauan, tidur/terjaga, posisi) lewat Tessie.
- Menjalankan perintah kendaraan yang disebut eksplisit: `honk`, `flash`, `remote_boombox`, buka kunci, atur/pembatalan update software, atau konfigurasi fleet telemetry.
- Melihat daftar kendaraan dan memilih VIN.
- **Bukan untuk:** mengelola akun/billing Tessie, kendaraan non-Tesla, atau mengarang perintah fisik yang tidak diminta pengguna.

## Purpose

Use `tessie-api` to list vehicles, inspect status/state, and run explicit Tessie vehicle commands.

## Tooling

Use:

```sh
tessie-api <subcommand> [options]
```

Core subcommands:
- `authorize-url`
- `set-token --token '<TOKEN>'`
- `disconnect`
- `verify`
- `vehicles`
- `status --vin '<VIN>'`
- `state --vin '<VIN>'`
- `command --vin '<VIN>' --command <command_name> [--wait-for-completion] [--extra-query k=v]`
- `request --method GET --path '/<VIN>/battery' [--query k=v] [--json-body '{"...":"..."}']`

JSON output contract:
- `authorize-url`: parse `ok`, `authorize_url`, and `connect_url`
- `set-token`: parse `ok` and `action`
- `disconnect`: parse `ok`, `action`, `path`, and `removed`
- `verify`: parse `ok`, `action`, and `error`
- all read/command calls: parse top-level `ok`, `status`, and `body`
- common `body` fields include `results[]`, `battery_level`, `battery_range`, `status`, and `result`

## Auth

Manage Tessie auth through the CLI helpers only.

Auth contract:
- Run `tessie-api verify` before Tessie API use when connection state is unknown.
- If no API key is configured, run `tessie-api authorize-url`. When `connect_url` is present, replace `<connect_url>` with the returned URL and share exactly this Markdown link: `[Connect Tessie](<connect_url>)`; do not paste the raw URL separately.
- The user can generate a token at `https://dash.tessie.com/settings/api`.
- If the user provides a key through the CLI flow, store it only through `tessie-api set-token --token '<TESSIE_API_TOKEN>'`; do not write auth files directly.
- Remove stored auth only through `tessie-api disconnect`.
- Never print token values.

## Alur kerja

1. `tessie-api verify`; bila belum ada token, jalankan `tessie-api authorize-url` dan kirim tautan Markdown `[Connect Tessie](...)`.
2. Bila VIN tidak diberikan, `tessie-api vehicles`, lalu minta pengguna memilih satu bila ada beberapa.
3. Untuk perintah yang bergantung kondisi kendaraan, baca `status` atau `state` dulu.
4. Jalankan `tessie-api command --vin '<VIN>' --command <name>` hanya untuk nama perintah Tessie yang eksplisit. Jangan menemukan alur pre-wake wajib atau perilaku helper yang tidak terdokumentasi.
5. Untuk data yang tidak punya subcommand, pakai `tessie-api request --method GET --path '/<VIN>/battery'`.
6. Bila error HTTP/API, laporkan `status` dan `body` dengan jelas (umum: 401, 408, 503).
7. Jangan pernah mencetak nilai token.

## Operating Rules

1. If VIN is not given, call `vehicles` and ask user to pick one when multiple exist.
2. Use `status` or `state` before impactful commands when the current vehicle condition matters.
3. `honk`, `flash`, `remote_boombox`, software-update scheduling or cancellation, and fleet telemetry configuration may proceed from a clear, unambiguous request without an additional confirmation. Other vehicle commands and raw API writes use the connector approval gate; invoke the resolved command directly and do not add a duplicate chat confirmation. Never invent a command or infer a physical action the user did not request.
4. Use `command --command <name>` only for explicit Tessie command names. Do not invent a mandatory pre-wake flow or undocumented helper behavior.
5. On HTTP or API errors, report `status` and `body` clearly. Common cases are `401`, `408`, and `503`.
6. Never print token values.
7. Read results preserve Tessie's raw timestamps and add semantic UTC and user-local forms for state observations, last-seen values, and record creation/update times.

## Perintah nyata

```sh
tessie-api verify
tessie-api vehicles
tessie-api status --vin '<VIN>'
tessie-api state --vin '<VIN>'
tessie-api command --vin '<VIN>' --command honk
tessie-api command --vin '<VIN>' --command unlock --wait-for-completion
tessie-api request --method GET --path '/<VIN>/battery'
```

## Jebakan

- Jangan menulis berkas auth langsung atau memakai `set-token` selain lewat CLI; jangan mencetak token di log/jawaban.
- `401` biasanya token tidak valid/tercabut; `408`/`503` bisa sementara — laporkan status/body, jangan mengulang buta sampai melakukan aksi ganda.
- Jangan menambah konfirmasi chat kedua untuk perintah yang sudah jelas dan berada di jalur approval connector.
- Jangan mengganti nama perintah dengan tebakan; hanya nama Tessie yang eksplisit.
- Jangan menganggap kendaraan bangun; ikuti aturan tanpa alur pre-wake karangan.
- Waktu mentah Tessie ≠ waktu lokal pengguna; sajikan bentuk user-local yang disediakan.
- `command` yang mengubah state fisik tidak boleh disimpulkan dari konteks yang ambigu.

## Verifikasi

- `tessie-api verify` mengembalikan `ok` dan status auth sebelum operasi.
- Setelah perintah, periksa `body.result`/`state` nyata; jangan mengklaim berhasil hanya dari exit code.
- Untuk pembacaan, cocokkan `battery_level`/`battery_range` dengan output `state`.
- Uji negatif: VIN salah atau perintah tak dikenal harus mengembalikan error yang dilaporkan, bukan sukses palsu.

## Sumber

- https://developer.tessie.com/reference/tesla-api-comparison — perbandingan Tessie API, Fleet API layer, MCP, dan rekomendasi penggunaan.
- https://developer.tessie.com/openapi.yaml — spesifikasi OpenAPI endpoint Tessie.
- https://developer.tessie.com/reference/honk.md — contoh endpoint perintah `honk`.
- https://developer.tessie.com/reference/unlock.md — contoh endpoint perintah `unlock`.
