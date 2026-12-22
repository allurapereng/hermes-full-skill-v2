# Sheets

Tulis dan format lewat Sheets API, jangan mengunggah berkas di atasnya.

## Baca

```sh
hatch_gws_cli sheets spreadsheets values get --params '{"spreadsheetId":"<id>","range":"Sheet1!A1:D10"}'
hatch_gws_cli sheets +read --spreadsheet <id> --range "Sheet1!A1:D10"
hatch_gws_cli sheets spreadsheets get --params '{"spreadsheetId":"<id>"}'
```

`spreadsheets.get` tidak mengembalikan data sel kecuali diberi field mask. `gws-cli`:
`sheets read "<range>"`, `sheets metadata`.

## Tulis

```sh
hatch_gws_cli sheets spreadsheets values append --params '{"spreadsheetId":"<id>","range":"Sheet1!A:D","valueInputOption":"USER_ENTERED"}' --json '{"values":[["a","b"],["c","d"]]}'
hatch_gws_cli sheets +append --spreadsheet <id> --range "Sheet1!A:D" --values '[["a","b"]]'
hatch_gws_cli sheets spreadsheets create --json '{"properties":{"title":"My Sheet"}}'
```

`valueInputOption: USER_ENTERED` agar tanggal, mata uang, dan formula diurai Sheets.
`gws-cli`: `sheets write "<range>" "<nilai>"`, `sheets append`, `sheets clear`, `sheets add-sheet`.

## Format

1. Tulis nilai dulu (`create`, `values.update`, `values.append`).
2. Styling dalam satu `spreadsheets.batchUpdate`: `repeatCell` + `userEnteredFormat` untuk header
   dan number format, `updateSheetProperties` untuk `gridProperties.frozenRowCount`,
   `updateDimensionProperties` untuk lebar kolom. Spreadsheet baru bisa membawa format di badan
   `create`.
3. Baca balik dengan field mask sebelum menyebut siap:
   `--params '{"spreadsheetId":"<id>","ranges":"<tab>!A1:F10","fields":"sheets(properties(title,gridProperties(frozenRowCount)),data(rowData(values(formattedValue,effectiveFormat(backgroundColor,numberFormat,textFormat)))))"}'`.
4. Jangan pernah menimpa `.xlsx` lewat `drive files update`; unggahan membuang semua tab dan editan
   user. Untuk memberi workbook unduhan, bangun artefak spreadsheet dan lampirkan berkasnya.

## Aturan

- A1 notation kecuali user minta jalur API lain.
- Buat, kosongkan sel, dan ubah sheet milik user: boleh. Sheet dibagikan: konfirmasi.
- `spreadsheets.get`/`+read` sebelum menulis bila struktur atau isi perlu diperiksa.
- Id spreadsheet dan sheet opaque; jangan ditampilkan.
- Rentang tak terbatas (`A:D`) untuk append; rentang pasti untuk update agar tidak menimpa lebih.

## Jebakan

- `valueInputOption` salah (`RAW`) → formula tersimpan sebagai teks, tanggal jadi string.
- `values.update` tanpa `range` yang cocok menimpa blok lain.
- Tab dengan spasi butuh kutip: `'Q2 Plan'!A1:B2`.
- `batchUpdate` menyusun request berurutan; `addSheet` di tengah mengubah index sheet sesudahnya.
- Nama tab duplikat ditolak; cek `metadata` dulu.
