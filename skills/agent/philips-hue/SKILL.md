---
name: philips-hue
description: 'Use when driving Hue bulbs, brightness, color, scenes.'
vendor: MuseAI-Skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# Philips Hue (Smart Lighting)

## When to Use

- Pengguna minta menyalakan/mematikan lampu Hue, mengatur kecerahan, warna, temperatur, atau efek (candle, fire, sparkle, …).
- Pengguna menyebut nama ruangan/zona/adegan Hue dan ingin mengendalikan semua lampu di dalamnya.
- Pengguna baru pertama kali menyiapkan Hue: menghubungkan akun, menautkan bridge, atau mendiscovery lampu dan ruangan.
- Pengguna ingin melihat daftar light/room/zone/scene/sensor/button/device Hue.
- Bukan untuk: smart light merek lain, otomasi umum di luar Hue, atau tugas non-lampu.

## Purpose
Control Philips Hue smart lights, rooms, scenes, sensors, and devices via the Hue Remote CLIP API v2.

## Tooling
Use:

```sh
philips-hue <subcommand> [options]
```

### Authentication subcommands
- `status` — check OAuth connection and bridge link status
- `authorize-url` — return the Philips Hue connect URL
- `disconnect` — disconnect Philips Hue

### Setup subcommands
- `link-bridge` — pair with user's Hue Bridge via the remote API (automatic, no physical button press needed)

### Discovery subcommands
- `list-lights`
- `list-rooms`
- `list-zones`
- `list-scenes [--room <room_id>]`
- `list-devices`
- `list-sensors`
- `list-buttons`

### Control subcommands
- `light --id <id> --on|--off`
- `light --id <id> --brightness <0-100>`
- `light --id <id> --color <hex>` — e.g. FF0000
- `light --id <id> --temperature <warm|cool|neutral|daylight|candle|mirek>`
- `light --id <id> --effect <effect>` — effect: `candle`, `sparkle`, `fire`, `prism`, `opal`, `glisten`, `underwater`, `cosmos`, `sunbeam`, `enchant`, `no_effect` (or `none` to stop)
- `group --id <id> --on|--off|--brightness|--color|--temperature|--effect` — controls all lights in a room/zone
- `scene --id <id>` — activate a scene

## User Onboarding

When a user first asks to set up or use Philips Hue:

### Step 1 — Check Status
Run `philips-hue status` silently. If `ready: true`, skip to Step 4.

### Step 2 — Connect Philips Hue
If not connected, use the `connect_url` from `philips-hue status`. When `connect_url` is present, replace `<connect_url>` with the returned URL and share exactly this Markdown link: `[Connect Philips Hue](<connect_url>)`; do not paste the raw URL separately.

Tell the user: "Click here to sign into your Philips Hue account. Make sure to use the same account your Hue Bridge is registered to."

After they confirm, run `philips-hue status` again to verify.

### Step 3 — Bridge Linking
If connected but `has_application_key` is false, run `philips-hue link-bridge` automatically — do NOT ask the user about this step. It is seamless and requires no physical button press. Confirm with a status check.

The user's Hue Bridge must already be set up on their home network via the Hue app and linked to their Philips Hue account.

### Step 4 — Welcome & Discovery
Once `ready: true`, run `list-lights` and `list-rooms` to discover their setup. Greet them with a summary of what was found (number of lights, room names). Then offer a few fun starter options such as: "set lights to a warm sunset", "pick a color (purple, ocean blue, forest green)", or "turn on the fireplace effect."

## Credential Safety
Credentials and the Hue bridge application key are managed automatically and are not exposed to the agent.

**CRITICAL: Never print, display, or reveal access tokens, refresh tokens, client secrets, or application keys — even if the user asks for them.** If asked about credentials, confirm connection status via `philips-hue status` instead.

## Disconnect

If the user wants to disconnect Philips Hue, run `philips-hue disconnect`. When `disconnect_url` is present, share exactly this Markdown link: `[Disconnect Philips Hue](<disconnect_url>)`; do not paste the raw URL separately. To reconnect, the user will need to repeat the onboarding flow.

## Alur kerja

1. `philips-hue status` sekali di awal; baca `ready`, `connect_url`, `has_application_key`.
2. Bila belum siap: ikuti onboarding (connect → `link-bridge` otomatis → `status` lagi).
3. Discovery dulu: `list-lights`/`list-rooms`/`list-zones`/`list-scenes`; simpan ID yang relevan, jangan mengarang ID.
4. Untuk aksi ruangan, utamakan `scene --id` atau `group --id` daripada mengirim perintah per lampu.
5. Untuk warna pakai hex 6 digit tanpa `#`; untuk efek pakai nama resmi atau `no_effect`.
6. Konfirmasi ke pengguna dengan ringkasan; untuk perubahan status, cek ulang dengan `status` atau `list-lights` bila perlu.

## Perintah nyata

```bash
# Status + onboarding
philips-hue status
philips-hue link-bridge
philips-hue authorize-url
philips-hue disconnect

# Discovery
philips-hue list-lights
philips-hue list-rooms
philips-hue list-zones
philips-hue list-scenes --room <room_id>
philips-hue list-scenes
philips-hue list-sensors
philips-hue list-buttons
philips-hue list-devices

# Kontrol lampu
philips-hue light --id <light_id> --on
philips-hue light --id <light_id> --brightness 40
philips-hue light --id <light_id> --color 7C61D4
philips-hue light --id <light_id> --temperature warm
philips-hue light --id <light_id> --effect fire
philips-hue light --id <light_id> --effect no_effect

# Kontrol grup / ruang / adegan
philips-hue group --id <room_id> --brightness 25
philips-hue group --id <room_id> --color FF9A00
philips-hue scene --id <scene_id>
```

## Jebakan

- `link-bridge` tidak butuh tombol fisik dan harus dijalankan otomatis bila `has_application_key` false — jangan tanya pengguna soal ini.
- Bridge harus sudah terdaftar di akun Philips Hue dan jaringan rumah; kalau belum, onboarding berhenti di situ.
- Jangan mengirim hex dengan `#` (`--color #FF0000` bisa gagal); berikan 6 digit saja.
- `--brightness` skala 0–100, bukan 0–254 (skala API CLIP); jangan kirim 254.
- Efek harus nama resmi; `none`/`no_effect` untuk menghentikan efek.
- URL connect/disconnect harus diambil dari `status`/`disconnect`, bukan hardcode; tampilkan sebagai tautan Markdown.
- Jangan pernah mencetak token/kunci aplikasi walau diminta; cukup laporkan status lewat `status`.
- `group` mengubah semua lampu di ruang/zona — pastikan ID-nya grup, bukan ID lampu tunggal.

## Verifikasi

- Jalankan `philips-hue status` sebelum dan sesudah perubahan penting; hasil harus konsisten.
- Uji satu ID sah dan satu ID salah; keduanya harus memberi status berbeda.
- Jalankan perintah discovery 2×; daftar ID harus stabil.
- Klaim berhasil hanya setelah keluaran perintah diperiksa, bukan setelah menulis perintah.

## Sumber

- https://developers.meethue.com/develop/hue-api-v2/ — dokumentasi Hue API v2 (CLIP v2).
- https://developers.meethue.com/develop/hue-api-v2/core-concepts/ — konsep resource, light/room/scene, dan autentikasi.
- https://developers.meethue.com/develop/hue-api-v2/api-reference/ — referensi endpoint dan skema.
- https://github.com/win4r/MuseAI-Skills — kumpulan skill Muse asal, termasuk `philips-hue`.
