---
name: notion-manual-import
description: "Use when guiding a manual Notion CSV import."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [notion, csv, import, database, manual]
triggers: ["upload this to Notion", "I will upload it manually", "create a CSV for Notion", "Notion is not connected", "give me Notion import instructions"]
dependencies: ["tidak perlu koneksi Notion", "berkas CSV sumber", "daftar field modul sumber"]
metadata:
  hermes:
    category: software-development
    related_skills: ["notion", "notion-manual-import"]
---

# Notion manual import

## When to use

- Pengguna meminta CSV siap impor, pemetaan properti, atau langkah klik manual untuk Notion (`upload this to Notion`, `give me a Notion template`, `I will upload it manually`).
- Notion tidak tersambung ke agen (`Notion is not connected`) atau pengguna memang ingin mengunggah sendiri.
- Impor sudah berjalan tetapi semua properti menjadi Text, relasi hilang, duplikat bermunculan, atau pemetaan kolom perlu dikoreksi.
- **Bukan untuk:** mendesain skema database baru tanpa field sumber; otomasi API Notion saat koneksi tersedia; mengubah data di workspace tanpa izin pengguna.

## Alur kerja

1. **Identifikasi intent** — salah satu dari: `manual setup`, `import file`, `mapping`, `fix`, atau `verify`. Jangan mengerjakan semuanya bila pengguna hanya meminta satu keluaran.
   - "just give me the CSV" → keluaran CSV saja.
   - "I already have the CSV, what do I set" → pemetaan properti saja.
   - "show me how to create this database manually" → langkah manual saja.
   - "it imported but everything is Text" → koreksi impor yang ada.
   - "Notion connected" → verifikasi akses tool, lalu lanjutkan permintaan yang tertunda.
2. **Tanya hanya yang hilang** — modul sumber, daftar field, apakah database tujuan sudah ada, dan apakah pengguna ingin menambah atau menggabungkan baris. Simpan fakta terkonfirmasi secara terpisah dari asumsi.
3. **Susun keluaran** sesuai kontrak internal:

```yaml
module: notion-manual-import
intent: null              # manual setup | import file | mapping | fix
source_module: null       # modul yang daftar field-nya dirender
notion_connected: null    # true | false | unknown - jangan diasumsikan
requested_outputs: []     # csv | mapping | instructions | verification
example_rows: false
confirmed_facts: []
open_questions: []
```

4. **Untuk impor baru:** buat CSV dengan baris header di baris pertama, satu kolom per properti, UTF-8, tanpa baris kosong di tengah. Minta pengguna memakai `Settings → Import → CSV` atau mengetik `/csv` di halaman Notion. Satu impor CSV hanya untuk satu berkas.
5. **Untuk database yang sudah ada:** arahkan ke `Merge with CSV` dari halaman database. Header harus cocok persis. Merge **menambah** baris, bukan memperbarui baris yang sudah ada — periksa duplikat sebelum dan sesudah.
6. **Untuk relasi:** impor database dasar lebih dulu, lalu database terkait. CSV tidak mengimpor properti Relation; ID/URL relasi keluar sebagai teks. Pertahankan ID teks hasil impor, tambahkan properti Relation terpisah bila konversi tidak tersedia, petakan record dengan identifier unik, lalu verifikasi setiap tautan dan ID yang tidak cocok/duplikat sebelum menghapus kolom teks.
7. **Tulis instruksi klik** untuk properti yang perlu diubah manual (Select, Multi-select, Date, Relation, Rollup, Formula) dan sebutkan bahwa nama properti di UI Notion dapat berubah antar versi.
8. **Verifikasi** hasil: jumlah baris, tipe properti, nilai kosong, duplikat, dan tautan relasi.

## Perintah nyata

Validasi CSV lokal sebelum diberikan ke pengguna:

```bash
# cek header dan jumlah kolom tiap baris
python3 -c "import csv,sys; r=list(csv.reader(open('import.csv',newline='',encoding='utf-8'))); print('rows',len(r)-1,'cols',len(r[0])); assert all(len(x)==len(r[0]) for x in r), 'kolom tidak konsisten'; print('header:', r[0])"

# cek encoding dan BOM
file import.csv
head -1 import.csv
```

Contoh kerangka header:

```csv
Name,Status,Owner,Source ID
Contoh item,Draft,alice,SRC-001
```

## Jebakan

- Jangan mencampur "buat database baru" dan "merge ke database lama" dalam satu instruksi tanpa menyebut akibat duplikat.
- `Merge with CSV` menambah baris; ia tidak melakukan upsert atau update berdasarkan ID.
- Impor CSV/ZIP tidak bisa beberapa berkas sekaligus; format lain (PDF, HTML, Markdown, DOCX, TXT) bisa.
- Impor Notion belum tersedia di aplikasi mobile.
- CSV tidak membawa Relation, Rollup, atau Formula. Jangan berjanji relasi otomatis terbentuk.
- Jangan mengarang nama properti atau menu UI; jelaskan berdasarkan versi yang terlihat dan minta konfirmasi bila ragu.
- Jangan pernah mengklaim telah mengunggah/membuat apa pun ke Notion; skill ini hanya menghasilkan berkas dan instruksi.

## Verifikasi

- Buka kembali CSV dengan `csv.reader`; pastikan semua baris punya panjang sama dengan header dan tidak ada kolom kosong tak bernama.
- Cocokkan daftar properti di keluaran dengan daftar field modul sumber; setiap field harus muncul tepat sekali.
- Untuk kasus fix, tunjukkan sebelum/sesudah pemetaan dan daftar duplikat yang mungkin muncul.
- Uji satu masukan salah (header duplikat atau baris kolom kurang); validasi harus menolak, bukan lolos.

## Sumber

- https://www.notion.com/help/import-data-into-notion — jenis berkas, jalur Settings → Import, batas impor.
- https://www.notion.com/help/category/databases — FAQ ekspor/impor relasi sebagai URL teks.
- https://www.sparxno.com/blog/notion-csv-import — merge menambah baris, bukan update.
