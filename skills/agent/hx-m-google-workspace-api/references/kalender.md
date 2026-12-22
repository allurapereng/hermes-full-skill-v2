# Calendar

Waktu: acara berjam memakai `dateTime` RFC3339 ber-offset (`2026-04-16T14:00:00-07:00`); acara
all-day memakai `date` saja (`2026-04-16`). Jangan campur keduanya pada satu acara.

## Baca

```sh
hatch_gws_cli calendar +agenda --params '{"timeMin":"<iso>","timeMax":"<iso>"}'
hatch_gws_cli calendar events list --params '{"calendarId":"primary","timeMin":"<iso>","singleEvents":true,"orderBy":"startTime"}'
hatch_gws_cli calendar events get --params '{"calendarId":"primary","eventId":"<id>"}'
```

`gws-cli`: `calendar list`, `calendar get <id>`, `calendar calendars`, `calendar freebusy`.

Percayai hasil `+agenda` untuk jendela yang diminta. Dapatkan "hari ini"/"besok" terhadap tanggal
sekarang.

## Tulis

```sh
hatch_gws_cli calendar events insert --params '{"calendarId":"primary"}' --json '{
  "summary":"…","start":{"dateTime":"…"},"end":{"dateTime":"…"},"attendees":[{"email":"…"}]}'
hatch_gws_cli calendar events patch --params '{"calendarId":"primary","eventId":"<id>"}' --json '{…}'
hatch_gws_cli calendar events delete --params '{"calendarId":"primary","eventId":"<id>"}'
```

`gws-cli`: `calendar create "<ringkasan>" --start … --end … --attendees a@b,c@d`,
`calendar update <id>`, `calendar delete <id>`, `calendar quick-add "<teks>"`, `calendar rsvp`.

Jawaban yang memuat acara tersimpan menambah `event_starts_at`/`event_ends_at` (UTC + lokal);
instans berulang menambah `event_original_starts_at`. Batas all-day tetap tanggal.

## Konfirmasi

- Privat: buat, ubah, hapus — boleh dari permintaan jelas.
- Dengan tamu, perubahan yang mengabari tamu, kelola kalender/ACL: minta konfirmasi; sebut acara,
  waktu, penerima, efek notifikasi.

## Berulang & tamu

`events insert` dengan `recurrence: ["RRULE:FREQ=WEEKLY;COUNT=10"]`; baca instans lewat
`events instances`; ubah satu instans dengan `originalStartTime`. RSVP lewat `attendees[].responseStatus`
pada `patch`, atau `calendar rsvp` di `gws-cli`.

## Jebakan

- `timeMin` tanpa `timeMax` bisa menarik berbulan-bulan data; selalu batasi jendela.
- `singleEvents:false` mengembalikan deret, bukan kemunculan; untuk agenda harian set `true`.
- All-day `end.date` eksklusif (acara 16 hanya sampai 16, `end` = 17).
- Zona salah = acara bergeser, bukan gagal; salin offset dari `timeZone` kalender.
- Daftar kalender berbeda dari daftar acara: `calendarList` untuk melihat kalender yang bisa diakses.
