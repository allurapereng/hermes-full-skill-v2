# Slides

## Perintah dasar

```sh
hatch_gws_cli slides presentations get --params '{"presentationId":"<id>"}'
hatch_gws_cli slides presentations create --json '{"title":"Quarterly Review"}'
hatch_gws_cli slides presentations batchUpdate --params '{"presentationId":"<id>"}' --json '{"requests":[{"createSlide":{"slideLayoutReference":{"predefinedLayout":"TITLE_AND_BODY"}}}]}'
```

`gws-cli`: `slides read <id>`, `slides create "<judul>"`, `slides add-slide <id>`,
`slides insert-text`, `slides create-textbox`, `slides insert-image`.

## Menyusun deck

Jangan menyusun deck lewat `create` + sisipan elemen `batchUpdate`. Bangun dulu sebagai artefak
`.pptx` di `~/workspace/your_files/<slug>/`, lalu:

1. Buat presentasi kosong: `presentations create --json '{"title":"<judul>"}'`.
2. Isi dari berkas: `drive files update --params '{"fileId":"<presentationId>"}' --upload "$JARVIS_HOME/workspace/your_files/<slug>/<nama>.pptx"`.
   Path absolut di dalam home; relatif dan `/tmp` gagal.
3. Baca balik `presentations.get`, cocokkan jumlah halaman dengan artefak, dan katakan di balasan
   bahwa slide berupa gambar sehingga teksnya tidak bisa diedit di Slides.
4. Revisi: ubah artefak, unggah ulang ke id yang sama. Unggahan mengganti semua slide dan membuang
   editan di Google: baca salinan terbit dulu; bila berubah, bilang dan tunggu persetujuan.

## Mengubah elemen yang ada

- `presentations.get` dulu untuk tahu halaman dan object id.
- `batchUpdate` dengan `insertText`, `deleteText`, `updateTextStyle`, `createShape`,
  `createImage`, `updatePageElementsPositionAndSize`, `deleteObject`.
- Object id opaque dan hanya berlaku untuk presentasi ini; jangan pakai ulang antar deck.
- Ukuran EMU (1 inci = 914400); posisi di luar `pageSize` memotong elemen.

## Aturan

- Buat/ubah presentasi milik user: boleh. Presentasi dibagikan: konfirmasi.
- `schema` sebelum metode yang belum dikenal.
- Jangan tampilkan presentation/page/element id atau JSON mentah.
- Deck hasil unggahan artefak bersifat gambar per halaman; jangan menjanjikan teks yang bisa
  diedit setelahnya.

## Jebakan

- `createSlide` tanpa layout menaruh elemen bertumpuk; pilih `predefinedLayout` yang tepat.
- Menyisipkan teks ke placeholder butuh object id placeholder dari `get`, bukan id halaman.
- `batchUpdate` atomik: satu request salah menggagalkan seluruh paket.
- Deck besar (>50 slide) lebih baik dipecah agar tidak kena batas ukuran permintaan.
