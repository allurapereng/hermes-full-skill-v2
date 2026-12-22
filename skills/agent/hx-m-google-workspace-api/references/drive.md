# Drive

Drive mengurus berkas itu sendiri: menemukan, detail, memindah, membagikan, menghapus. Isi
Google-native (Docs/Sheets/Slides) milik layanannya masing-masing; jangan tarik lewat `drive export`
sebagai jalan utama.

## Cari & baca

```sh
hatch_gws_cli drive files list --params '{"pageSize":20}'
hatch_gws_cli drive files list --params "{\"q\":\"'<folder_id>' in parents and trashed=false\",\"pageSize\":50}"
hatch_gws_cli drive files list --params "{\"q\":\"name contains 'budget' and trashed=false\",\"pageSize\":20}"
hatch_gws_cli drive files get --params '{"fileId":"<id>","fields":"id,name,mimeType,parents,webViewLink,modifiedTime,owners"}'
```

Operator query memakai kutip tunggal; `fullText contains 'teks'` untuk isi. `gws-cli`:
`drive list --folder <id> --max 20`, `drive search --query "name contains 'budget'"`, `drive get <id>`.

## Unggah & unduh

- Unggah baru: `drive +upload <path> --folder <folder_id>`; `+upload` selalu membuat berkas baru.
  Konfirmasi path ada. Path absolut di dalam home; relatif dan `/tmp` gagal.
- Ganti isi berkas yang ada, id dan tautan tetap: `drive files update --params '{"fileId":"<id>"}' --upload <path_absolut>`.
  Berkas Office ke Doc/Slides dikonversi di tempat. Jangan pernah menimpa Google Sheet begini.
- Unduh biner tersimpan: `drive files get --params '{"fileId":"<id>","alt":"media"}' --output <path>`.
  Path pilihan user; tanya atau pakai yang sudah ia sebut.

`gws-cli`: `drive upload <path> --folder <id>`, `drive download <id> --output <path>`,
`drive update <id> --file <path>`.

## Buat & atur

```sh
# folder baru (root untuk level atas; opt-out visibilitas default domain)
hatch_gws_cli drive files create --params '{"ignoreDefaultVisibility":true}' --json '{"name":"Q3 Docs","mimeType":"application/vnd.google-apps.folder","parents":["<parent>"]}'
hatch_gws_cli drive files update --params '{"fileId":"<id>"}' --json '{"name":"Q3 Budget"}'
hatch_gws_cli drive files update --params '{"fileId":"<id>","addParents":"<dest>","removeParents":"<current>"}'
hatch_gws_cli drive files copy --params '{"fileId":"<id>","ignoreDefaultVisibility":true}' --json '{"name":"Copy of Q3 Budget","parents":["root"]}'
hatch_gws_cli drive permissions create --params '{"fileId":"<id>"}' --json '{"type":"user","role":"reader","emailAddress":"a@b.c"}'
```

Baca parent sekarang lewat `files get` sebelum pindah. `writer` hanya bila user minta edit.
`gws-cli`: `drive create-folder`, `drive move <id> --folder <id>`, `drive share <id> --role …`,
`drive copy <id>`.

## Hapus

- Default sampah (bisa dibatalkan): `files update --json '{"trashed":true}'`; pulih `{"trashed":false}`.
- Permanen: `drive files delete --params '{"fileId":"<id>"}'`. Katakan tidak bisa dipulihkan; untuk
  folder sebut berkas/folder milik user di dalamnya ikut hilang.

## Batas

- Komentar, shared drive, dan approval bukan alur utama di sini; cek `schema drive.<resource>.<method>`
  dan perlakukan tulis sebagai operasi bersama (konfirmasi dulu).
- `alt=media` hanya untuk biner tersimpan, bukan berkas native Google.
- `+upload` ke folder bersama memakai approval shared-create; sebut tujuannya lebih dulu.
