# Contacts

Resource `people`. Id kontak adalah `resourceName` opaque (`people/c1234567890`); `people/me` adalah
akun terhubung sendiri.

Bacaan wajib menyebut field: pencarian memakai `readMask`, `get`/`connections list` memakai
`personFields` (daftar berkoma seperti `names,emailAddresses,phoneNumbers`). Jangan mengarang
`resourceName`; teruskan yang dikembalikan bacaan.

## Cari & baca

```sh
hatch_gws_cli people people searchContacts --params '{"query":"alice","readMask":"names,emailAddresses,phoneNumbers","pageSize":10}'
hatch_gws_cli people people connections list --params '{"resourceName":"people/me","personFields":"names,emailAddresses,phoneNumbers","pageSize":50}'
hatch_gws_cli people people get --params '{"resourceName":"people/<id>","personFields":"names,emailAddresses,phoneNumbers"}'
```

`gws-cli`: `contacts list`, `contacts search "<q>"`, `contacts get <id>`.

## Tulis

```sh
hatch_gws_cli people people createContact --json '{"names":[{"givenName":"Alice","familyName":"Smith"}],"emailAddresses":[{"value":"a@b.c"}],"phoneNumbers":[{"value":"+628…"}]}'
hatch_gws_cli people people updateContact --params '{"resourceName":"people/<id>","updatePersonFields":"emailAddresses"}' --json '{"etag":"<etag>","emailAddresses":[<daftar penuh dengan perubahan>]}'
hatch_gws_cli people people deleteContact --params '{"resourceName":"people/<id>"}'
```

`updateContact` mengganti field yang disebut `updatePersonFields`: sertakan seluruh daftar field itu,
bukan hanya nilai baru. Sertakan `etag` dari bacaan.

## Aturan

- Buat/ubah/hapus boleh dari permintaan jelas; resolusi orangnya dulu.
- Baca sebelum ubah/hapus; jangan bertindak pada kontak yang tidak ditemukan.
- Nama, email sendiri, dan nomor telepon tetap ditampilkan; id dan `etag` tidak.
- Hasil baca menambah `contact_source_updated_at` bila Google menyuplai; ulang tahun tetap tanggal.

## Batas

- Grup/label kontak, "other contacts", dan directory domain bukan alur utama. Cek
  `schema people.<resource>.<method>` dan konfirmasi sebelum menulis.
- `batchGet` ada di `gws-cli` (`contacts batch-get`); di `hatch` pakai `get` berulang.
- Hapus kontak tidak bisa dibatalkan lewat API; katakan bila user ragu.

## Jebakan

- Tanpa mask, hasil hanya berisi nama resource — tidak ada email/telepon.
- `readMask` untuk pencarian, `personFields` untuk get/connections; tertukar = `400`.
- `etag` basi (kontak diubah di tempat lain) = `409`; baca ulang lalu ulangi.
