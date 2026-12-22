---
name: hx-m-google-workspace-api
description: 'Use when kerja Google Workspace lewat CLI gws-cli.'
vendor: skillforge
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: agent
  hermes_meta:
    kind: router
supersedes: [google-calendar, google-contacts, google-docs, google-drive, google-forms, google-sheets, google-slides, google-tasks, gmail, google-workspace]
---

# Google Workspace — satu pintu, sembilan layanan

## When to use

- Tugas menyentuh Gmail, Calendar, Contacts, Drive, Docs, Sheets, Slides, Forms, atau Tasks milik
  user: cari, baca, tulis, kirim, atur, bagikan, hapus.
- Butuh bentuk perintah yang benar untuk satu layanan, termasuk terjemahan dari nama metode REST
  (`drive.files.list`, `gmail.users.messages.list`) ke verb CLI yang benar-benar terpasang.
- Bukan untuk: consent/OAuth manual (kecuali jalur mandiri di bawah), membaca isi Google-native
  lewat Drive (`drive export` bukan jalan utama), Google Health Connect, atau email saja tanpa
  kalender/drive — untuk itu pakai `himalaya` + App Password.

Deteksi backend dulu (`references/pilih-backend.md`). Dua backend CLI memakai satu biner dan satu
kredensial per akun; yang berbeda hanya tata bahasa perintah dan ketersediaan layanan. Bila
keduanya tidak ada, pakai jalur OAuth mandiri (`references/jalur-oauth.md`) yang skripnya tinggal di
arsip. Jangan meracik perintah dari ingatan: ambil dari berkas layanan, lalu cek `--help`/`schema`
untuk metode yang belum pernah dipakai di sesi ini.

## Pilih layanan

| Kebutuhan | Layanan | Berkas |
|---|---|---|
| Cari/baca/kirim/arsip email, label, draft | Gmail | `references/gmail.md` |
| Agenda, acara, undangan, RSVP, ACL kalender | Calendar | `references/kalender.md` |
| File, folder, unggah, bagikan, sampah | Drive | `references/drive.md` |
| Isi dokumen, tabel, format, tab | Docs | `references/docs.md` |
| Nilai sel, styling, tab spreadsheet | Sheets | `references/sheets.md` |
| Deck, slide, teks, gambar | Slides | `references/slides.md` |
| Form, pertanyaan, respons | Forms | `references/forms.md` |
| Daftar tugas, due date, selesai | Tasks | `references/tasks.md` |
| Cari, buat, ubah, hapus kontak | Contacts | `references/kontak.md` |
| Brief pagi gabungan agenda + email | Gmail + Calendar | `references/daily-brief.md` |
| Pasang OAuth sendiri tanpa biner CLI | semua | `references/jalur-oauth.md` |

Lintas layanan: `references/koneksi-akun.md` (status, connect, akun tambahan, disconnect, scope),
`references/aturan-aman.md` (matriks konfirmasi, bahasa keluaran, redaksi), dan
`references/pilih-backend.md` (deteksi biner + peta sintaks).

## Prasyarat

- Biner ada: `command -v hatch_gws_cli || command -v gws-cli`. Hanya satu yang dipakai per sesi;
  jangan campur dalam satu alur. Tanpa keduanya → `references/jalur-oauth.md`.
- `hatch_gws_cli <layanan> status` (atau `gws-cli auth status`) membalas `connected` sebelum
  operasi data. `not_connected` + `connect_url` → kirim tautan, tunggu user, jangan menebak URL.
- Path unggah selalu absolut dan di dalam home. Path relatif dan `/tmp` gagal.
- Sebut akun (`--account <id>`) hanya bila user punya lebih dari satu akun terhubung dan maksudnya
  spesifik; daftar dengan `hatch_gws_cli <layanan> accounts`.

## Prosedur

1. Petakan tugas ke satu baris tabel; buka berkas layanannya.
2. Cek backend + status akun. Belum terhubung → tautan, berhenti.
3. Baca dulu (list/search/get) untuk mendapat id opaque yang nyata; teruskan id itu apa adanya ke
   tulis, jangan pernah mengarang `fileId`/`messageId`/`resourceName`.
4. Tulis satu operasi, lalu baca balik hasilnya dari API — exit code bukan bukti.
5. Operasi yang mencapai orang lain (kirim, undang tamu, bagikan, publikasikan) minta konfirmasi
   lebih dulu dengan kalimat yang menyebut penerima, judul, dan efeknya.
6. Untuk kerja berulang atau bervolume: jalankan berurutan, mulai `--max` kecil, dan berhenti saat
   `kind: connector_rate_limited` (`terminal_for_attempt: true`) — jangan tidur lalu ulang.

## Perintah nyata

```bash
# deteksi backend — pakai satu saja per sesi
if command -v hatch_gws_cli >/dev/null; then echo hatch; elif command -v gws-cli >/dev/null; then echo gws-cli; else echo tidak-ada; fi

hatch_gws_cli gmail status            # harus "connected"; gws-cli: gws-cli auth status
hatch_gws_cli drive accounts          # daftar akun terhubung

# baca dulu -> ambil id nyata -> baru operasi tulis
hatch_gws_cli gmail +triage --query 'is:unread newer_than:3d' --max 10 --format json
hatch_gws_cli gmail +read --id <message_id> --headers --format json
hatch_gws_cli drive files list --params '{"q":"mimeType=\"application/vnd.google-apps.spreadsheet\"","pageSize":10}'
hatch_gws_cli sheets spreadsheets values get --params '{"spreadsheetId":"<id>","range":"Sheet1!A1:D20"}'
hatch_gws_cli drive +upload /root/dokumen/laporan.pdf --folder <folder_id>
hatch_gws_cli drive permissions create --params '{"fileId":"<id>"}' --json '{"role":"reader","type":"user","emailAddress":"<email>"}'

# backend gws-cli memakai verb, bukan metode REST
gws-cli drive search --query "budget"
gws-cli gmail search "is:unread" --max 10
gws-cli sheets read "Sheet1!A1:D20"
```

## Jebakan

- `hatch_gws_cli` memakai metode REST mentah sebagai kata terpisah (`drive files list`) dengan
  `--params`/`--json`; `gws-cli` memakai verb (`drive list`, `sheets read`). Perintah dari satu
  backend gagal di backend lain — itu salah sintaks, bukan salah izin.
- `gws-cli` 1.8.0 tidak punya `tasks` dan `forms`; layanan itu butuh wrapper Muse. Jangan
  menyimpulkan "tidak didukung Google".
- `gmail +search` tidak ada; pencarian memakai `+triage` (atau `gmail search` di `gws-cli`).
- Unggah `.xlsx` menimpa Google Sheet dan membuang tab lain; ubah Sheet lewat API values/batchUpdate.
- `files update --upload` mengganti seluruh isi dokumen/deck: editan user sejak unggahan terakhir
  hilang. Baca salinan terbit dulu; kalau berubah, bilang dan tunggu persetujuan.
- Semua-day memakai `date`, acara berjam memakai `dateTime` ber-offset; jangan campur, jangan
  geser zona untuk tanggal.
- Hapus permanen tidak bisa dibatalkan; default-nya sampah/trash yang masih bisa dipulihkan.
- `resultSizeEstimate` hanya perkiraan; hitung dari hasil nyata bila user minta angka.

## Verifikasi

- Satu kasus sah + satu kasus salah; keduanya harus memberi status berbeda (200 vs 401/404).
- Tulis: baca ulang objek dan bandingkan field yang diubah, bukan hanya pesan sukses.
- Ulangi perintah baca 2×; hasil harus sama.
- Kutip status HTTP atau `kind` galat di laporan, jangan ringkasan tanpa bukti.

## Rujukan

- `references/pilih-backend.md`, `references/koneksi-akun.md`, `references/aturan-aman.md`
- `references/<layanan>.md` — perintah, bentuk parameter, batas, dan jebakan per layanan
- `parity.csv` — peta kapabilitas 9 sumber → berkas tujuan
- `provenance.md` — asal, tipe merge, manifes arsip
- `verification.md`, `tembak-out.txt` — gerbang, ukuran, dan bukti eksekusi

## Sumber

- https://developers.google.com/workspace/gmail/api/reference/rest — resource `users.messages`/`users.threads`, format `full`/`metadata`, batas kuota.
- https://developers.google.com/workspace/drive/api/reference/rest/v3 — `files.list`, `permissions.create`, unggah media.
- https://developers.google.com/workspace/calendar/api/v3/reference — `events` dan aturan `date` vs `dateTime`.
