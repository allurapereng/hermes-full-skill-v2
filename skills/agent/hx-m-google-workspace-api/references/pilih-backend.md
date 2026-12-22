# Pilih backend & terjemahkan perintah

Dua biner memenuhi kontrak yang sama (satu akun, `status`/`disconnect`, JSON di stdout), tetapi
tata bahasanya tidak sama. Pilih satu dan tetaplah di situ selama sesi.

## Deteksi (satu perintah)

```sh
if command -v hatch_gws_cli >/dev/null; then echo hatch; elif command -v gws-cli >/dev/null; then echo gws-cli; else echo tidak-ada; fi
```

- `hatch` — harness Muse. Punya sembilan layanan termasuk `forms` dan `tasks`. Metode REST ditulis
  sebagai kata terpisah; parameter di `--params` (JSON), badan tulis di `--json`.
- `gws-cli` — paket pip MIT (`gws-cli`, terpasang 1.8.0 saat verifikasi). Hanya drive, docs,
  sheets, slides, gmail, calendar, contacts. Memakai verb; parameter jadi flag (`--query`, `--to`,
  `--max`).
- `tidak-ada` — laporkan backend tidak ada dan berhenti; jangan menulis perintah yang tak bisa
  dijalankan.

## Peta sintaks

| Maksud | `hatch_gws_cli` | `gws-cli` |
|---|---|---|
| Bentuk umum | `<layanan> <resource> <method>` | `<layanan> <verb>` |
| Skema metode | `schema drive.files.list` | `--help` pada verb |
| Cari file | `drive files list --params '{"q":"..."}'` | `drive search --query "..."` |
| Daftar isi folder | `drive files list --params '{"q":"'\''<id>'\'' in parents"}'` | `drive list --folder <id>` |
| Baca email | `gmail +read --id <id>` | `gmail read <id>` |
| Cari email | `gmail +triage --query "<q>" --max 20` | `gmail search "<q>" --max 20` |
| Kirim | `gmail +send --to … --subject … --body …` | `gmail send <to> <subject> <body>` |
| Buat acara | `calendar events insert --params '{"calendarId":"primary"}' --json '{…}'` | `calendar create <summary> --attendees …` |
| BacaSheet | `sheets spreadsheets values get --params '{"range":"Sheet1!A1:D10"}'` | `sheets read <range>` |
| TulisSheet | `sheets spreadsheets values update … --json '{"values":[…]}` | `sheets write <range> "<values>"` |
| Unggah Drive | `drive +upload <path> --folder <id>` | `drive upload <path> --folder <id>` |
| Unduh Drive | `drive files get --params '{"alt":"media"}' --output <path>` | `drive download <id> --output <path>` |
| Bagikan | `drive permissions create --params '{"fileId":…}' --json '{…}'` | `drive share <id> --role reader --email …` |

Aturan terjemahan: `+verb` dan verb pendek sama-sama shortcut; metode REST panjang
(`users.messages.list`) hanya ada di jalur `hatch`. Bila user memberi nama metode, pakai jalur
`hatch` kalau tersedia, dan turunkan verb terdekat kalau tidak.

## Ketersediaan per layanan

| Layanan | hatch | gws-cli 1.8.0 |
|---|---|---|
| gmail, calendar, contacts, drive, docs, sheets, slides | ya | ya |
| forms, tasks | ya | tidak (`No such command`) |

Kalau `gws-cli` yang terpasang dan tugasnya Forms/Tasks, katakan backend ini belum punya
layanannya; jangan memaksakan `documents`/`files` sebagai pengganti.

## Bukti yang menyertainya

`gws-cli --help` (1.8.0) mencantumkan 9 subperintah layanan dan tidak mencantumkan `tasks`/`forms`:

```text
│ drive     Google Drive file operations.
│ docs      Google Docs document operations.
│ sheets    Google Sheets spreadsheet operations.
│ slides    Google Slides presentation operations.
│ gmail     Gmail email operations.
│ calendar  Google Calendar event operations.
│ contacts  Google Contacts operations.
```

`gws-cli drive files list` gagal (`No such command 'files'`) — bukti bahwa metode REST mentah
bukan sintaks backend ini.
