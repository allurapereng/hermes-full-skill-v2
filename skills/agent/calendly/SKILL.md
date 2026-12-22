---
name: calendly
description: 'Use when Calendly events, types, or links need reading.'
vendor: MuseAI-Skills
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [calendly, scheduling, events, invitees, cli]
triggers:
  - "lihat jadwal atau event type Calendly"
  - "buat link koneksi atau cek status akun Calendly"
dependencies:
  - CLI `calendly` di PATH
  - koneksi Calendly yang sudah diotorisasi
metadata:
  hermes:
    category: agent
---

# Calendly

## When to Use

- Melihat scheduled events, event types, atau undangan pada akun Calendly.
- Mencari user URI / organization URI sebelum memanggil resource ber-scope user.
- Menghubungkan atau memutus koneksi Calendly lewat CLI.

- Bukan untuk: membuat event di Google/Outlook Calendar (`outlook-calendar`), menjadwalkan rapat lewat email (`himalaya`), atau membeli tiket/acara (`ticketmaster`).

## Langkah kerja

1. Jalankan `calendly status`; kalau belum terhubung, `calendly authorize-url` dan bagikan tautan markdown `[Connect Calendly](<connect_url>)` saja.
2. Setelah terhubung, `calendly me` untuk mendapatkan `user_uri` dan `organization_uri`.
3. Baca resource: `calendly list-events --user-uri <uri>` atau `calendly event-types --user-uri <uri> --active true`.
4. Untuk filter waktu, pakai `--min-start-time` / `--max-start-time` (ISO 8601) dan `--status active`.
5. Ikuti `next_page_token` sampai habis; jangan menganggap halaman pertama lengkap.
6. Ringkas memakai `event_starts_at.user_local` / `event_ends_at.user_local`, sebutkan zona waktu.
7. Mutasi (cancel/delete) hanya setelah konfirmasi eksplisit user.

```bash
calendly status
calendly authorize-url
calendly me
calendly disconnect   # hanya bila user minta memutus koneksi
calendly list-events --user-uri "$USER_URI" --status active --min-start-time 2026-12-01T00:00:00Z --count 20
calendly event-types --user-uri "$USER_URI" --active true
calendly request --method GET --path '/scheduled_events' --query 'user=<uri>' --query 'status=active'
```

```bash
# Ekuivalen REST, untuk debug (token dari env, jangan dicetak)
curl -s -H "Authorization: Bearer $CALENDLY_TOKEN" \
  "https://api.calendly.com/scheduled_events?user=$USER_URI&status=active&count=20" \
  | python3 -m json.tool
```

## Jebakan

- `list-events` butuh `user_uri` atau organization; tanpa itu API menolak.
- Respons berisi `next_page_token`; laporan yang hanya membaca halaman pertama sering kurang.
- `start_time` UTC vs `user_local` bisa beda hari — pakai `user_local` saat menampilkan.
- Jangan pernah mencetak access/refresh token; CLI menyimpannya lewat connector, bukan file yang dibaca agen.
- `calendly request` bisa menghapus/mengubah data — perlakukan seperti mutasi dan minta konfirmasi.
- Kalau token kedaluwarsa, refresh otomatis; bila tetap gagal cek `calendly status` lalu re-link.

## Kriteria selesai

- [ ] `calendly status` menunjukkan terhubung.
- [ ] `calendly me` mengembalikan user URI yang dipakai.
- [ ] Semua halaman (`next_page_token`) sudah diambil atau disebutkan berhenti di mana.
- [ ] Waktu ditampilkan dalam zona user.
- [ ] Tidak ada token yang tercetak di output.

## Sumber

- https://developer.calendly.com/api-docs/calendly-api/scheduled-events/list-scheduled-events
- https://developer.calendly.com/api-docs/overview/api/api-conventions
- https://developer.calendly.com/docs/api-guides/update-your-system-with-data-from-scheduled-events-admins-only
- https://developer.calendly.com/docs/getting-started/frequently-asked-questions
