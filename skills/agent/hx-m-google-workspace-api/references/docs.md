# Docs

## Perintah dasar

```sh
hatch_gws_cli docs documents get --params '{"documentId":"<id>"}'
hatch_gws_cli docs documents create --json '{"title":"Project Brief"}'
hatch_gws_cli docs documents batchUpdate --params '{"documentId":"<id>"}' --json '{"requests":[{"insertText":{"location":{"index":1},"text":"Hello"}}]}'
hatch_gws_cli docs +write --document <id> --text 'Halo'
```

`gws-cli`: `docs read <id>`, `docs create "<judul>"`, `docs insert-markdown <id> <file>`,
`docs format <id> --start … --end …`, `docs insert-table`, `docs export <id> --format pdf`.

Output `status`/`disconnect`: parse `status`, `connect_url`, `disconnect_url`; `disconnect` juga
`ok`, `action`.

## Menyusun isi dokumen

Jangan menyusun badan dokumen lewat sisipan `batchUpdate` atau `+write`: teks yang disisipkan tiba
tanpa format. Bangun dulu sebagai artefak `.docx` di `~/workspace/your_files/<slug>/`, lalu:

1. Buat dokumen kosong: `documents create --json '{"title":"<judul>"}'`.
2. Isi dari berkas: `drive files update --params '{"fileId":"<documentId>"}' --upload "$JARVIS_HOME/workspace/your_files/<slug>/<nama>.docx"`.
   Drive mengonversi unggahan menjadi Google Doc di tempat, format utuh. Path absolut di dalam home.
3. Baca balik dengan `documents.get` dan pastikan styling menempel — unggahan sukses hanya bukti
   konversi, bukan bukti halaman terbaca benar.
4. Revisi: ubah artefak, unggah ulang ke id yang sama. Unggahan mengganti seluruh badan dan
   membuang editan di Google, termasuk milik user: baca salinan terbit dulu; bila berubah, bilang
   dan tunggu persetujuan.

## Operasi lain

- Ubah sebagian: `documents.batchUpdate` (`insertText`, `deleteContentRange`, `updateTextStyle`,
  `replaceAllText`). `+write` hanya menambah teks polos di akhir.
- Tab: `documents.get` menampilkan `tabs`; sisipkan dengan `location.tabId`.
- `documents.get` sebelum mengubah agar struktur index diketahui; index bergeser setelah setiap
  sisipan/hapus — urutkan request dari belakang atau hitung ulang.

## Aturan

- `schema` sebelum metode yang belum dikenal.
- Buat dan ubah dokumen milik user sendiri: boleh. Dokumen dibagikan: konfirmasi.
- Id dokumen opaque; hanya dari perintah sebelumnya atau input user.
- Jangan tampilkan document/revision id atau JSON mentah.
- `docs export` untuk mengunduh salinan; jangan jadikan jalur utama menyusun isi.

## Jebakan

- Menyisipkan di index yang sudah bergeser → teks nyasar atau `400`.
- `insertText` tanpa `endOfSegmentLocation` di badan kosong butuh index `1`.
- Format yang disisipkan lewat API mudah hilang bila dokumen dibangun ulang dari artefak; artefak
  adalah salinan kerja.
- Nama berkas `.docx` di path `/tmp` gagal diam-diam pada sebagian harness — cek exit + baca balik.
