---
name: openhue
description: 'Use when controlling Hue lights, rooms, and scenes.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [hue, smart-home, lighting, cli]
triggers:
  - "nyalakan/matikan lampu Hue"
  - "openhue set light / room / scene"
  - "atur brightness, warna, suhu warna Hue"
dependencies:
  - Hue Bridge di LAN yang sama dengan host
  - openhue CLI (tarball rilis Linux / brew di macOS)
  - Pairing tombol bridge saat pertama kali
metadata:
  hermes:
    category: smart-home
---

# OpenHue CLI

Kontrol lampu, room, dan scene Philips Hue dari terminal lewat Hue Bridge lokal.
Perintah `get` memverifikasi keadaan; `set` mengubahnya. Nama resource **case-sensitive**.

## When to use

- "Nyalakan/matikan lampu", "redupkan ruang tamu", "mode film".
- Mengatur brightness (0-100), suhu warna (mirek 153-500), atau warna/RGB lampu tertentu.
- Menjalankan scene Hue atau mengatur semua lampu di satu room sekaligus.

Bukan untuk: lampu non-Hue / smart plug merek lain -> tidak tercakup; otomasi jadwal panjang -> cron/`watchers` yang memanggil perintah ini; mengubah konfigurasi bridge (grup/zona baru) -> aplikasi Hue.

## Langkah kerja

1. Install bila belum: Linux pakai tarball rilis (`openhue_Linux_x86_64.tar.gz`, arm64
   ada), macOS `brew install openhue/cli/openhue-cli`.
2. Pairing pertama: jalankan perintah apa pun, lalu **tekan tombol di Hue Bridge** saat diminta.
3. Selalu daftar dulu untuk tahu nama persis: `openhue get lights`, `openhue get rooms`,
   `openhue get scenes` (bisa difilter: `openhue get scenes --room "Living Room"`).
4. Set: `openhue set light "Nama" --on --brightness 50 --temperature 300` atau
   `openhue set room "Ruang Tamu" --off`.
5. Scene: `openhue set scene "Relax" --room "Bedroom"` (cek daftar scene dulu).
6. Verifikasi: `openhue get light "Nama" --json` dan cocokkan `on`/brightness.

## Contoh

```bash
openhue get lights --json                     # inventaris + state
openhue set light "Bedroom Lamp" --on --brightness 50 --temperature 300
openhue set room "Living Room" --on --brightness 10
openhue set light --room "Living Room" "Hue Play Right" --off   # nama kembar di room lain
openhue set light "Kitchen Strip" --on --color dark_orange      # nama warna snake_case
openhue set light "Kitchen Strip" --on --rgb "#FF5500"
```

## Edge case

- **Nama kembar** (beberapa lampu bernama sama di room berbeda): tambahkan `--room "..."`.
- **Nama warna** memakai snake_case (`alice_blue`, `dark_golden_rod`); hex via `--rgb` lebih aman.
- **Lampu white-only**: `--color`/`--rgb` tidak berefek; pakai `--temperature`.
- **Brightness di luar 0-100** atau temperature di luar 153-500 ditolak/di-clamp CLI.
- **Bridge beda subnet/VLAN**: CLI tidak menemukan bridge; host harus satu LAN.
- **Pairing hilang** setelah bridge reset -> ulangi tekan tombol.
- `--cie-x`/`--cie-y` untuk warna presisi (koordinat CIE), bukan RGB.

## Guardrail

- Jangan mengubah keadaan tanpa tahu nama resource: `get` dulu, jangan menebak nama.
- Untuk perintah yang mematikan lampu di banyak room, sebutkan room yang terdampak sebelum eksekusi.
- Jangan mengklaim lampu sudah menyala/redup hanya dari exit code — baca `get light --json`.
- Jangan menjalankan loop cepat berulang ke bridge; satu set per permintaan.

## Kriteria selesai

- `openhue get light/room --json` sesudah `set` menunjukkan state yang diminta (on/off, brightness, temperature/color).
- Nama resource dan room yang disentuh dilaporkan.
- Bila sebagian gagal (mis. lampu offline), nama lampu yang gagal disebutkan.

## Sumber

- https://www.openhue.io/cli/commands/lights (dibuka 2026-12-21) — flag `--on/--off`, `-b`, `-t`, `-c`, `--rgb`, `--cie-x/y`, `--room`, `--json`, daftar nama warna snake_case, contoh pemakaian.
- https://www.openhue.io/cli/commands/scenes (dibuka 2026-12-21) — `get scene --room/-r`, `--json`, nama atau ID.
- https://github.com/openhue/openhue-cli/blob/main/SKILL.md (terlihat di hasil pencarian, 2026-12-21).
