# Forms

Hanya di backend `hatch_gws_cli`; `gws-cli` 1.8.0 belum punya subperintah `forms`.

## Baca

```sh
hatch_gws_cli forms forms get --params '{"formId":"<id>"}'
hatch_gws_cli forms forms responses list --params '{"formId":"<id>","pageSize":20}'
hatch_gws_cli forms forms responses get --params '{"formId":"<id>","responseId":"<id>"}'
```

`forms.get` sebelum menyajikan respons agar id pertanyaan dipetakan ke struktur yang terbaca.
Paginasi selama user minta semua respons; berhenti saat `nextPageToken` tidak ada.

## Tulis

```sh
hatch_gws_cli forms forms create --json '{"info":{"title":"Feedback Survey","documentTitle":"Feedback Survey"}}'
hatch_gws_cli forms forms batchUpdate --params '{"formId":"<id>"}' --json '{"requests":[{"updateFormInfo":{"info":{"description":"Quarterly survey"},"updateMask":"description"}}]}'
```

Request `batchUpdate` yang lazim: `createItem`, `updateItem`, `deleteItem`, `moveItem`,
`updateFormInfo`, `updateSettings`. Item membawa `itemId` sendiri; ambil dari `get`, jangan mengarang.

## Aturan

- Buat form dan ubah form belum terbit milik user: boleh. Form dibagikan/terbit, atau menerbitkan
  form: konfirmasi.
- Id form, respons, dan pertanyaan opaque.
- Respons membawa cap waktu mentah Google plus bentuk UTC/lokal turunan; pakai yang turunan.
- `schema` sebelum metode yang belum dikenal.

## Jebakan

- `batchUpdate` menimpa item sebagian: sertakan `updateMask` yang tepat agar field lain tidak
  terhapus.
- Urutan `createItem` menentukan index; `moveItem` setelah semua item dibuat.
- `responses.list` tanpa `pageSize` memakai default kecil — set eksplisit untuk ekspor.
- Form terbit mengunci perubahan struktur; jawaban lama tidak ikut berubah bila pertanyaan diubah.
