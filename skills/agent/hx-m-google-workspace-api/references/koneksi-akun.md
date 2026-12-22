# Koneksi akun

Satu kali hubung per layanan sebelum data mengalir. Jalur auth hanya `status` dan `disconnect`;
jangan menulis berkas kredensial sendiri dan jangan menjalankan `gws auth ...` mentah.

## Hubungkan

1. `hatch_gws_cli <layanan> status` (atau `gws-cli auth status` bila backend itu yang dipakai).
2. `status: unavailable` → katakan layanan tidak tersedia di perangkat ini, berhenti.
3. `status: not_connected` + `connect_url` → kirim persis sebagai tautan markdown
   `[Connect <Layanan>](<connect_url>)`, jangan tempel URL mentah terpisah. Tunggu user menekan.
4. `connected` → lanjut.
5. Galat auth di tengah alur → ulangi `status`, ikuti tautan yang ia balas. `403` /
   `insufficientPermissions` / "insufficient authentication scopes" pada Gmail → jalur scope di
   bawah, jangan ulang perintah membabi buta.

Jangan pernah mengarang URL, mengirim user ke Settings, atau meminta kredensial.

## Akun kedua

`hatch_gws_cli <layanan> status` lalu kirim `add_account_url` sebagai
`[Add <Layanan> account](<add_account_url>)`. Jangan pakai ulang `connect_url` untuk akun tambahan.
`add_account_url` tidak ada → katakan penambahan akun tidak tersedia. Untuk melepas satu akun saja,
arahkan ke akun itu di Connectors, bukan `disconnect` seluruh layanan.

## Scope Gmail (khusus Gmail)

`hatch_gws_cli gmail status --for-command <perintah>` memvalidasi pemetaan manifest:

- `scope_status: granted` → grant sudah mencakup, jangan tampilkan tautan.
- `scope_status: not_granted` + `scope_add_url` → kirim `[Additional Gmail access](<scope_add_url>)`
  di barisnya sendiri, tunggu, baru ulangi perintah.
- `scope_status: not_required` → tidak ada kebutuhan scope.
- Status gagal karena metadata tidak ada → katakan akses tidak bisa dicek, jangan menebak.
- Pakai `--account` yang sama dengan operasi bila user menunjuk akun tertentu; di layar consent
  suruh pilih akun yang sama (URL sengaja tidak memilih akun).

## Lepaskan

`<layanan> disconnect`, lalu kirim `disconnect_url` sebagai `[Disconnect <Layanan>](<url>)` hanya
bila dikembalikan. Tidak ada URL → ulangi `status` dan laporkan keadaannya.

## Jangan

- Menyimpan token ke berkas buatan sendiri.
- Menyalin `connect_url` antar layanan; tiap layanan punya tautannya.
- Menjanjikan "coba lagi nanti" tanpa memeriksa `status` lebih dulu.
