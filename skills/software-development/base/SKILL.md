---
name: base
description: 'Use when LibreOffice Base needs tables, forms, or reports.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [libreoffice, base, odb, uno, database]
triggers:
  - "buat atau ubah database ODB LibreOffice Base"
  - "otomasi form, query, atau laporan Base lewat UNO"
dependencies:
  - libreoffice-base, python3-uno (paket distro)
  - akses socket lokal 127.0.0.1:2002 untuk UNO
metadata:
  hermes:
    category: software-development
---

# LibreOffice Base — ODB, Form, Laporan

## When to Use

- Membuat database `.odb`, tabel, relasi, query, form, atau laporan di Base.
- Menghubungkan Base ke database eksternal (MySQL, PostgreSQL, SQLite via driver).
- Mengotomasi operasi Base lewat Python/UNO atau mode headless.

- Bukan untuk: spreadsheet dan rumus `.xlsx` (`xlsx`), query SQL langsung ke SQLite (`sqlite3`), atau dokumen Word (`skills-docx`).

## Langkah kerja

1. Pasang komponen: `sudo apt install libreoffice-base python3-uno` (di sebagian distro: `libreoffice-sdbc-hsqldb` untuk embedded HSQLDB).
2. Buat file baru lewat GUI (`soffice --base`) atau UNO `private:factory/sdatabase`.
3. Buat tabel dengan primary key, tipe data tepat, dan index untuk kolom filter; simpan sebagai `.odb`.
4. Buat query/form/laporan di Base; uji dengan data contoh.
5. Otomasi: jalankan soffice headless dengan socket, sambungkan `uno`, buka dokumen, jalankan operasi, `storeToURL`, `close(True)`.
6. Verifikasi dengan membuka ulang file atau menjalankan query hitung baris.

```bash
soffice --headless --norestore --nologo \
  --accept="socket,host=127.0.0.1,port=2002;urp;StarOffice.ServiceManager" &
python3 -c "import uno; print('uno ok')"   # pakai python sistem, bukan venv
```

```python
import uno

local = uno.getComponentContext()
resolver = local.ServiceManager.createInstanceWithContext(
    "com.sun.star.bridge.UnoUrlResolver", local)
ctx = resolver.resolve(
    "uno:socket,host=127.0.0.1,port=2002;urp;StarOffice.ComponentContext")
desktop = ctx.ServiceManager.createInstanceWithContext(
    "com.sun.star.frame.Desktop", ctx)
doc = desktop.loadComponentFromURL("private:factory/sdatabase", "_blank", 0, ())
doc.storeToURL("file:///tmp/demo.odb", ())
doc.close(True)
```

```python
# Koneksi database eksternal (contoh MySQL); password diminta saat connect
datasource = doc.getDataSource()
datasource.URL = "sdbc:mysql:jdbc:mysql://host:3306/database"
datasource.User = "user"
datasource.IsPasswordRequired = True
```

```bash
# Ekspor/impor massal lewat CLI
soffice --headless --convert-to csv --outdir /tmp /tmp/data.ods
```

## Jebakan

- `import uno` gagal di venv → modul `uno` hanya tersedia di Python sistem (paket `python3-uno`).
- Dua engine embedded: HSQLDB 1.8.0 (default lama) dan Firebird 3.0.7 (di beberapa rilis masih eksperimental) — untuk produksi pilih database eksternal.
- Base bukan pengganti database server: kunci file, konkurensi, dan backup terbatas.
- Jangan menyimpan password di `.odb`; `IsPasswordRequired = True` lalu minta saat koneksi.
- Koneksi harus ditutup dan soffice dimatikan, kalau tidak file tetap terkunci.
- Jangan menaruh data sensitif/kredensial di repo; backup `.odb` secara privat.

## Kriteria selesai

- [ ] `.odb` bisa dibuka ulang dan tabel muncul.
- [ ] Query mengembalikan jumlah baris yang diharapkan.
- [ ] Form/laporan menyimpan data tanpa error.
- [ ] Script UNO exit 0 dan soffice latar dimatikan.
- [ ] Tidak ada kredensial tersimpan di file.

## Rujukan

- references/asli.md

## Sumber

- https://books.libreoffice.org/en/GS262/GS26208-GettingStartedWithBase.html
- https://books.libreoffice.org/en/BG73/BG7302-CreatingADatabase.html
- https://documentation.libreoffice.org/assets/Uploads/Documentation/en/BG7.2/BG72-BaseGuide.pdf
- https://api.libreoffice.org/docs/idl/ref/namespacecom_1_1sun_1_1star_1_1sdb.html
