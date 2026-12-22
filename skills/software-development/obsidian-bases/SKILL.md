---
name: obsidian-bases
description: 'Use when writing Obsidian .base database views.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Obsidian bases

## When to use

- Membuat atau menyunting berkas `.base` di Obsidian: tampilan tabel/kartu seperti database dari catatan markdown.
- Butuh filter (`and`/`or`/`not`), formula (tanggal, aritmetika, label), `groupBy`, `summaries`, `limit`, atau `order` kolom.
- Pengguna bertanya spesifik tentang Obsidian Bases (sintaks YAML, fungsi `file.*`, `date()`, `.matches()`).
- Bukan untuk: Dataview query/DQL, atau mengubah isi catatan itu sendiri (pakai `obsidian` / `obsidian-markdown`).

## Alur kerja

1. Tentukan himpunan catatan (tag, folder, ekstensi) → tulis `filters` tingkat atas. Bungkus kondisi majemuk dengan `and:`/`or:` berupa list; `not:` untuk negasi.
2. Tentukan kolom yang ditampilkan di `views[].order` memakai nama properti polos atau `formula.<nama>`.
3. Tulis `formulas` untuk turunan: tanggal (`(date(due) - today()).days`), label bersyarat (`if(...)`), teks (`toString() + " min"`), regex (`.matches(file.basename)`).
4. Bungkus setiap ekspresi formula Dalam **kutip tunggal** karena berisi kutip ganda dan karakter YAML khusus (`:`, `*`, `[]`).
5. Tambahkan `properties` untuk `displayName` (termasuk `formula.x`) bila nama tampilan perlu dirapikan.
6. Susun `views`: `type: table` atau `cards`, `name`, filter per-view, `groupBy`, `summaries` (`Average`, `Sum`, …), `limit`.
7. Validasi YAML dan referensi silang: setiap `formula.X` yang dipakai harus ada di `formulas`; setiap properti di `order` harus ada di catatan atau formula.
8. Buka di Obsidian untuk memastikan Basis memuat tanpa error; YAML valid belum tentu ekspresi valid.

## Perintah kunci

```yaml
filters:
  and:
    - file.hasTag("task")
    - 'file.ext == "md"'

formulas:
  days_until_due: 'if(due, (date(due) - today()).days, "")'
  is_overdue: 'if(due, date(due) < today() && status != "done", false)'
  priority_label: 'if(priority == 1, "🔴 High", if(priority == 2, "🟡 Medium", "🟢 Low"))'

properties:
  status:
    displayName: Status
  formula.days_until_due:
    displayName: "Days Until Due"
  formula.priority_label:
    displayName: Priority

views:
  - type: table
    name: "Active Tasks"
    filters:
      and:
        - 'status != "done"'
    order:
      - file.name
      - status
      - formula.priority_label
      - due
      - formula.days_until_due
    groupBy:
      property: status
      direction: ASC
    summaries:
      formula.days_until_due: Average

  - type: table
    name: "Completed"
    filters:
      and:
        - 'status == "done"'
    order:
      - file.name
      - completed_date
```

```yaml
filters:
  or:
    - file.hasTag("book")
    - file.hasTag("article")

formulas:
  reading_time: 'if(pages, (pages * 2).toString() + " min", "")'
  status_icon: 'if(status == "reading", "📖", if(status == "done", "✅", "📚"))'
  year_read: 'if(finished_date, date(finished_date).year, "")'

properties:
  author:
    displayName: Author
  formula.status_icon:
    displayName: ""
  formula.reading_time:
    displayName: "Est. Time"

views:
  - type: cards
    name: "Library"
    order:
      - cover
      - file.name
      - author
      - formula.status_icon
    filters:
      not:
        - 'status == "dropped"'

  - type: table
    name: "Reading List"
    filters:
      and:
        - 'status == "to-read"'
    order:
      - file.name
      - author
      - pages
      - formula.reading_time
```

```yaml
filters:
  and:
    - file.inFolder("Daily Notes")
    - '/^\d{4}-\d{2}-\d{2}$/.matches(file.basename)'

formulas:
  word_estimate: '(file.size / 5).round(0)'
  day_of_week: 'date(file.basename).format("dddd")'

properties:
  formula.day_of_week:
    displayName: "Day"
  formula.word_estimate:
    displayName: "~Words"

views:
  - type: table
    name: "Recent Notes"
    limit: 30
    order:
      - file.name
      - formula.day_of_week
      - formula.word_estimate
      - file.mtime
```

```bash
# validasi YAML sebelum dibuka Obsidian (stdlib + pyyaml)
python3 -c "import yaml,sys; d=yaml.safe_load(open('Tasks.base')); print(sorted(d))"
```

## Jebakan

- **Ekspresi tak dikutip** yang berisi `:` atau `*` merusak YAML — selalu kutip tunggal dan pakai kutip ganda di dalam ekspresi.
- **`formula.X` dipakai tanpa definisi**: kolom kosong/error; cek referensi silang.
- **`and:`/`or:` harus list** (pakai `- `), bukan satu string.
- **`filters` per-view menimpa/menyempit filter global** — logika gabungannya global AND view; uji hasilnya.
- **`file.hasTag("task")`** cocok dengan tag `#task` (dan subtag bila ditulis `task/...`); jangan tertukar dengan nama folder.
- **`date()` pada properti kosong** menghasilkan error/null; bungkus dengan `if(prop, ...)`.
- **Regex di dalam string YAML**: escape backslash ganda (`\\d`) bila tidak memakai kutip tunggal.
- **`summaries`** hanya untuk kolom numerik/tanggal yang valid; nama agregator peka huruf.
- **YAML valid ≠ Basis valid**: fungsi yang salah nama baru muncul sebagai error di Obsidian.
- **Jangan menulis `.base` dari ingatan** untuk fungsi baru; cek `references/FUNCTIONS_REFERENCE.md`.
- Perubahan skema catatan (rename properti) tidak memperbarui `.base`; kolom jadi kosong.

## Verifikasi

- `python3 -c "import yaml; yaml.safe_load(open('X.base'))"` exit 0.
- Setiap `formula.<name>` di `order`/`summaries` ada di blok `formulas`; setiap properti ada di catatan contoh.
- Di Obsidian: view memuat, jumlah baris sesuai `limit`, `groupBy` mengelompokkan benar.
- Uji satu berkas sengaja salah (formula tak terdefinisi) — Basis harus menampilkan error, bukan diam.

## Sumber

- https://help.obsidian.md/bases
- https://help.obsidian.md/bases/syntax
- https://help.obsidian.md/bases/functions
