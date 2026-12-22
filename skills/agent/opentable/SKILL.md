---
name: opentable
description: "Use when searching, booking, or changing OpenTable tables."
vendor: MuseAI-Skills
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
  - opentable
  - restaurant
  - reservation
  - booking
triggers:
  - cari restoran atau cek ketersediaan meja di OpenTable
  - booking, ubah, atau batalkan reservasi OpenTable
  - minta pengingat sebelum reservasi
dependencies:
  - opentable CLI
  - cron.add
metadata:
  hermes:
    category: agent
---

# OpenTable

## When to Use

- "carikan restoran Italia di Jakarta untuk 4 orang Jumat malam" — cari venue lalu cek slot nyata.
- "booking meja di restoran X jam 19:00 atas nama saya" — `lookup-rid` → `search-availability` → `book-reservation`.
- "geser reservasi saya ke jam 20:00" atau "batalkan reservasi saya" — butuh confirmation id.
- "ingatkan saya 30 menit sebelum makan malam" — bikin cron run-once setelah konfirmasi.

Bukan untuk: memesan tiket/aktivitas non-restoran, atau riset menu tanpa niat reservasi (pakai `places-search`); juga bukan untuk restoran yang tidak ada di OpenTable — pakai link resmi venue atau telepon.

## Konteks booking (baca dulu)

For a user-facing restaurant search or booking, first read
`/opt/hatch/skills/booking/SKILL.md`,
`/opt/hatch/skills/booking/references/restaurants.md`, and
`/opt/hatch/skills/booking/references/presentation.md`. Those files define the
end-to-end booking, fallback, and presentation rules. Use this file for the
OpenTable CLI contract. Keep reservation choices in plain Markdown. Do not call
`create_options` or a comparison/list widget during a restaurant booking.

## Alur kerja

1. Cek status koneksi: `opentable status`. Bila `not_connected`, tampilkan `connect_url` yang dikembalikan apa adanya, lalu lanjutkan lewat jalur fallback tanpa menunggu.
2. Resolve venue: `opentable lookup-rid "<nama>" --city "<kota>"` (variasikan ejaan/tanda baca bila tidak cocok; kota tetap).
3. Cek slot: `opentable search-availability <rid> --party-size <n> --date <YYYY-MM-DD> --time <HH:MM>`.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
5. Isi kontak dari profil tersimpan; tanya hanya field yang belum ada.
6. Booking: `opentable book-reservation …` (mengunci slot sekaligus memesan).
7. Setelah konfirmasi, tawarkan pengingat 30 menit sebelum reservasi lewat `cron.add`.
8. Untuk ubah: cari slot baru → `modify-reservation-with-lock` dengan confirmation id. Untuk batal/lihat: `cancel-reservation` / `get-reservation`.

```bash
opentable status
opentable lookup-rid "Sushi Tei" --city "Jakarta"
opentable search-availability <rid> --party-size 4 --date 2026-12-24 --time 19:00
opentable book-reservation <rid> --slot-id <slot> --party-size 4 --name "..." --email "..." --phone "..."
opentable get-reservation <confirmation-id>
opentable --help
```

## Detail alur lama

### Find a table
Use `lookup-rid` to resolve a named restaurant or discover restaurants by city, cuisine, and price. When the city is known, include `--city`. If there is no clear match, vary the restaurant name or adjust the filters. For example, try common spacing or punctuation variants, pass only the city name to `--city`, or drop `--country-code`. Keep the requested location fixed.

Then use `search-availability` to check open tables for the requested time and party size.

### Book
After `search-availability`, resolve the exact slot from the user's request.
Use authorized stored contact details when available; ask only for the name,
email, or phone fields still required at checkout. Then book with
`book-reservation` (it locks the slot and books in one step).
After `book-reservation` returns a confirmation, offer to remind the user 30 minutes before the reservation. If they accept or choose another lead time, use `cron.add` to create a run-once reminder for their chosen time, resolved from the confirmed reservation time.

### Modify
Find the new time with `search-availability`, resolve the exact requested slot, then update with `modify-reservation-with-lock`. Needs the reservation's confirmation id.

### Cancel or look up a reservation
Use `cancel-reservation` or `get-reservation`, both by the reservation's confirmation id.

### Book an experience
Find it with `list-experiences`, check times with `search-availability --include-experiences true`, resolve the exact requested experience and slot, then book with `book-reservation --experience-json` (include the experience `id` and `version`).

## Connecting
OpenTable needs a one-time in-chat consent before any command returns data. Run
`opentable status`. For a direct reservation request, if it is `not_connected`,
recommend connecting OpenTable as the preferred low-friction path and post the
exact returned `connect_url`. Do not invent one. Explain briefly that this
enables live availability, saved-profile use, and smoother booking. Do not wait
idle for the connection or make it a prerequisite: continue the same request
through the venue's official reservation link, another reputable platform, and
`phone.place_call` when available. If the user connects after a fallback path
started, follow the duplicate-protection rule in
`/opt/hatch/skills/booking/references/restaurants.md` before resuming the
OpenTable request. If status is `unavailable`, skip the connection offer and
use those fallback paths immediately. If the request is specifically to connect
OpenTable rather than reserve a table, post the link immediately and wait for
the user to connect. Disconnect with `opentable disconnect`. Do not send the
user to Settings.

## Other commands
The flows above cover the common cases. For anything else (a restaurant's policies, seating and dining-area options, releasing a stuck slot lock), run `opentable --help` for the full command list and `opentable <command> --help` for its flags.

## Batas (limits)

- The connector cannot book a slot that needs a card, deposit, or prepayment. These show up as a `cancellation_policy` on the slot in `search-availability`, or an experience marked `prePaymentRequired`. When these requirements are present, or a booking is rejected for needing a card, continue the same reservation with `browser.spawn_task` following `/opt/hatch/skills/booking/references/browser-booking.md`. Use the returned `booking_url` with `ref=19075` added if missing, or the restaurant's `profile_url` if no booking URL is returned.
- Bookings are for 1 to 20 diners. For a larger party, tell the user to arrange it with the restaurant directly. Do not book a smaller table or split the group to fit.

## Jebakan

- **`connect_url` tidak boleh dikarang.** Hanya string yang dikembalikan `status`; kalau kosong, jangan tampilkan link buatan.
- **Jangan menunggu koneksi.** Fallback (link resmi venue, platform lain, telepon) berjalan paralel; koneksi belakangan harus dicek aturan duplikasi sebelum melanjutkan.
- **`not_connected` ≠ gagal.** Status ini hanya berarti belum ada consent; command tidak mengembalikan data.
- **Rid salah membuat availability kosong.** Cari ulang dengan nama/kota alternatif antes menyimpulkan "tidak ada meja".
- **Jangan geser slot.** Jam/party size yang dikembalikan harus sama dengan permintaan, bukan yang paling dekat.
- **Prepaid/deposit bukan error sementara.** Langsung pindah ke alur `browser.spawn_task`, jangan mengulang `book-reservation`.
- **Party > 20 tidak boleh dipecah** menjadi dua booking.

## Guardrail

- Jangan kirim `connect_url` atau `booking_url` tanpa menyalin nilai dari output alat.
- Jangan menjalankan `cancel-reservation` tanpa confirmation id yang cocok.
- Jangan membuat pengingat sebelum booking mengembalikan konfirmasi.
- Jangan memakai widget `create_options` saat booking restoran.

## Verifikasi

- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.

## Kriteria selesai

- [ ] `opentable status` diperiksa; `connect_url` hanya dari output.
- [ ] Venue ter-resolve dengan rid yang cocok dengan nama/kota user.
- [ ] Slot yang dibooking sama persis dengan jam, tanggal, dan jumlah tamu.
- [ ] Confirmation id tersimpan dan dikutip ke user.
- [ ] Pengingat ditawarkan (bila user setuju, cron dibuat).
- [ ] Jalur fallback dipakai bila prepaid/deposit atau koneksi tidak tersedia.

## Sumber

- `https://help.opentable.com/` — pusat bantuan resmi reservation, perubahan, dan pembatalan.
- `https://platform.opentable.com/` — halaman mitra/restoran: kebijakan, seating, dan pengelolaan reservasi.
- `https://www.opentable.com/legal/terms-and-conditions` — ketentuan layanan yang mengatur booking dan pembatalan.

## Detail references
- `references/rules.md` — Rules
