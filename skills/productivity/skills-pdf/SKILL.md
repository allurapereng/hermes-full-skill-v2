---
name: skills-pdf
description: 'Use when filling PDF forms with validation scripts.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [pdf, acroform, forms, scripts, validation]
triggers:
  - "isi PDF form yang punya field fillable"
  - "check_fillable_fields.py / fill_fillable_fields.py"
  - "form PDF non-fillable perlu anotasi"
dependencies:
  - Python 3 + pypdf, pdfplumber, reportlab (lihat REFERENCE.md)
  - scripts/check_fillable_fields.py, extract_form_field_info.py, convert_pdf_to_images.py
  - scripts/fill_fillable_fields.py, check_bounding_boxes.py, fill_pdf_form_with_annotations.py
metadata:
  hermes:
    category: productivity
---

# PDF Form Filling (suite script)

Suite ini khusus **mengisi formulir PDF** dengan urutan yang wajib diikuti. Sumber
aslinya adalah skill `pdf` Anthropic: alat dipisah per langkah supaya keputusan
"punya field fillable atau tidak" diambil lebih dulu, bukan ditebak.

## When to use

- PDF punya AcroForm fillable (text/checkbox/radio/choice) dan perlu diisi lalu dicek overflow-nya.
- Formulir tidak fillable (hanya garis/tabel) dan harus diisi via anotasi teks yang diposisikan.
- Perlu inventaris field beserta `rect` dan tipenya sebelum mengisi.

Bukan untuk: merge/split/watermark/encrypt/membuat PDF -> `pdf`; mengedit teks bebas via kalimat -> `nano-pdf`; ekstraksi teks scan -> `ocr-and-documents`.

## Langkah kerja

1. **Cek fillable dulu**: `python scripts/check_fillable_fields.py form.pdf`.
   Hasilnya menentukan cabang; jangan lanjut ke penulisan sebelum ini.
2. Cabang fillable:
   a. `python scripts/extract_form_field_info.py form.pdf field_info.json` — daftar
      `field_id`, `page` (1-based), `rect` [kiri, bawah, kanan, atas] dengan y=0 di
      bawah halaman, `type` text|checkbox|radio_group|choice.
   b. `python scripts/convert_pdf_to_images.py form.pdf out_dir` lalu lihat gambar untuk
      tahu maksud tiap field (konversi koordinat PDF -> koordinat gambar).
   c. Tulis `field_values.json`: `field_id` harus **persis** sama dengan keluaran langkah a.
   d. `python scripts/fill_fillable_fields.py form.pdf field_values.json filled.pdf`.
   e. `python scripts/check_bounding_boxes.py filled.pdf` — cek teks tidak keluar kotak.
3. Cabang non-fillable: baca bagian "Non-fillable fields" di `FORMS.md`, pakai
   `scripts/fill_pdf_form_with_annotations.py`, lalu `scripts/create_validation_image.py`
   untuk memeriksa posisi.
4. Bentuk field khusus: checkbox memakai `checked_value`/`unchecked_value` (bukan boolean),
   radio memakai `value` dari `radio_options`, choice memakai `value` dari `choice_options`.

## Contoh

```bash
python scripts/check_fillable_fields.py w9.pdf          # -> fillable / non-fillable
python scripts/extract_form_field_info.py w9.pdf fields.json
python scripts/convert_pdf_to_images.py w9.pdf pages/
python scripts/fill_fillable_fields.py w9.pdf field_values.json w9-filled.pdf
python scripts/check_bounding_boxes.py w9-filled.pdf
```

```json
[
  {"field_id": "last_name", "description": "The user's last name", "value": "Tan"},
  {"field_id": "chapter1", "value": "/Yes"}
]
```

## Edge case

- **Field ID salah ketik** -> field dilewati tanpa error yang jelas; bandingkan jumlah field terisi dengan `fields.json`.
- **Checkbox** butuh nilai `checked_value`; mengirim `true`/`1` tidak mencentang.
- **Radio** butuh salah satu `value` dari `radio_options`.
- **Koordinat**: `rect` memakai sistem PDF (y dari bawah); gambar dari `convert_pdf_to_images.py` memakai y dari atas. Salah konversi = teks nyasar.
- **Teks panjang** meluber: turunkan ukuran font di `field_values.json` atau pendekkan nilai; `check_bounding_boxes.py` yang memutuskan.
- **Form non-fillable** jangan dipaksa lewat `fill_fillable_fields.py`; pakai jalur anotasi.
- Nilai kosong yang sah: jangan mengisi field yang memang harus dibiarkan kosong (mis. field "office use only").

## Guardrail

- Selalu tulis ke berkas baru (`filled.pdf`), jangan menimpa formulir asli.
- Jangan mengarang nilai yang tidak diberikan user; field yang tidak diketahui isinya dibiarkan kosong dan dilaporkan.
- Jangan mengeklaim form terisi tanpa `check_bounding_boxes.py` exit 0 dan gambar validasi diperiksa.
- Urutan langkah tidak boleh dilompati (cek fillable -> inventaris -> isi -> validasi).

## Kriteria selesai

- `check_bounding_boxes.py` exit 0; bila tidak, overflow sudah diperbaiki dan dijalankan ulang.
- Jumlah field terisi = jumlah field yang diminta; daftar field kosong dilaporkan.
- Gambar validasi (atau hasil `create_validation_image.py`) sudah dilihat.
- Berkas output + field yang diisi + field yang sengaja dikosongkan disebutkan.

## Sumber

- https://raw.githubusercontent.com/anthropics/skills/main/skills/pdf/FORMS.md (dibuka 2026-12-21) — urutan wajib, format `field_info.json`, `checked_value`, `radio_options`, `choice_options`, konversi koordinat.
- https://pypdf.readthedocs.io/en/stable/user/forms.html (dibuka 2026-12-21) — `get_fields()` dan `update_page_form_field_values(..., auto_regenerate=False)`; dasar API yang dipakai script.
- https://github.com/anthropics/skills/blob/main/skills/pdf/FORMS.md (terlihat di hasil pencarian, 2026-12-21).
