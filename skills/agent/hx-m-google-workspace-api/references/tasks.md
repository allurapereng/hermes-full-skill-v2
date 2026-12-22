# Tasks

Hanya di backend `hatch_gws_cli`; `gws-cli` 1.8.0 belum punya subperintah `tasks`.

Resource `tasklists` dan `tasks`, jadi perintah tugas menulis `tasks` dua kali
(`hatch_gws_cli tasks tasks list` = layanan `tasks`, resource `tasks`, metode `list`).

`due` adalah RFC3339 (`2026-04-16T00:00:00Z`) tetapi Google Tasks hanya memakai tanggalnya: tanpa
jam, tanpa pengingat. Daftar default `@default`.

## Lihat

```sh
hatch_gws_cli tasks tasklists list
hatch_gws_cli tasks tasks list --params '{"tasklist":"@default","showCompleted":false}'
hatch_gws_cli tasks tasks list --params '{"tasklist":"@default","dueMin":"<iso>","dueMax":"<iso>"}'
hatch_gws_cli tasks tasks get --params '{"tasklist":"@default","task":"<id>"}'
```

Sertakan `"showCompleted":true,"showHidden":true` untuk tugas selesai (mereka menghilang dari
tampilan default seiring waktu).

## Tulis

```sh
hatch_gws_cli tasks tasks insert --params '{"tasklist":"@default"}' --json '{"title":"Beli susu","notes":"…","due":"<tanggal>"}'
hatch_gws_cli tasks tasks patch --params '{"tasklist":"@default","task":"<id>"}' --json '{"status":"completed"}'
hatch_gws_cli tasks tasks move --params '{"tasklist":"@default","task":"<id>","parent":"<id>","previous":"<id>"}'
hatch_gws_cli tasks tasks delete --params '{"tasklist":"@default","task":"<id>"}'
hatch_gws_cli tasks tasks clear --params '{"tasklist":"@default"}'
hatch_gws_cli tasks tasklists insert --json '{"title":"Kerja"}'
```

- `status` `needsAction` membuka kembali; `patch` hanya field yang berubah.
- `move`: buang `parent` untuk level atas, buang `previous` untuk pindah ke puncak.
- `clear` menyembunyikan tugas selesai (masih bisa diambil dengan `showHidden`), bukan menghapus.

Teruskan id tasklist dan task dari pembacaan langsung ke penulisan. `@default` hanya selama user
belum menunjuk daftar lain; setelah terbaca di daftar tertentu, targetkan daftar itu.

## Batas

- Berbasis tanggal: jangan janjikan jam atau notifikasi. Untuk pengingat berwaktu, sarankan Calendar.
- Personal: tidak ada berbagi daftar, penugasan ke orang lain, atau lampiran.
- `due` tetap tanggal; cap waktu nyata ada di `task_recorded_updated_at`/`task_completed_at`.

## Jebakan

- Menulis ke `@default` padahal tugas ditemukan di daftar lain → 404.
- `title` wajib; `notes`/`due` opsional dan hanya bila user memberinya.
- `tasklists delete` menghapus semua tugas di dalamnya tanpa konfirmasi tambahan dari API.
