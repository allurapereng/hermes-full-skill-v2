---
name: writer
description: 'Use when writing ODT and DOCX via LibreOffice Writer.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Writer

## When to use

- Membuat/mengedit dokumen ODT atau DOCX, atau mengonversi antar format lewat LibreOffice Writer.
- Otomatisasi mail merge, template, dan batch konversi dokumen.
- Perlu dokumen dengan heading hierarchy, metadata, dan aksesibilitas rapi.

- Bukan untuk: spreadsheet/Calc (pakai `xlsx`), slide/Impress (pakai `pptx`), atau pengisian form PDF (pakai `skills-pdf`).

## Alur kerja

1. Cek LibreOffice: `soffice --version`. Untuk headless, pakai user profile terpisah bila ada instance lain.
2. Mulai listener UNO bila memakai skrip Python: `soffice --headless --accept="socket,host=127.0.0.1,port=8100;urp;" --norestore --nofirststartwizard &`.
3. Buat dokumen dari template atau dari nol; pakai style bernama (`Heading 1`, `Heading 2`, `Text Body`), bukan format manual.
4. Isi metadata (judul, penulis, deskripsi); subjudul memakai Heading, bukan bold.
5. Konversi: `soffice --headless --convert-to pdf --outdir out file.odt`.
6. Untuk PDF distribusi, cek font ter-embed (`pdffonts out.pdf`) dan jumlah halaman (`pdfinfo out.pdf`).
7. Simpan ODT sumber di VCS; bersihkan temp dan lock `~/.config/libreoffice/*/.lock` yang tertinggal.
8. Batch: satu file per pemanggilan `--convert-to`; LibreOffice headless tidak aman untuk banyak file dalam satu panggilan.

## Perintah kunci

```
soffice --writer template.odt
soffice --headless --convert-to docx --outdir out document.odt
soffice --headless --convert-to pdf --outdir out document.odt
soffice --headless --accept="socket,host=127.0.0.1,port=8100;urp;" --norestore --nofirststartwizard &
```

```python
import uno

def create_document():
    local_ctx = uno.getComponentContext()
    resolver = local_ctx.ServiceManager.createInstanceWithContext(
        "com.sun.star.bridge.UnoUrlResolver", local_ctx
    )
    ctx = resolver.resolve(
        "uno:socket,host=127.0.0.1,port=8100;urp;StarOffice.ComponentContext"
    )
    smgr = ctx.ServiceManager
    desktop = smgr.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
    doc = desktop.loadComponentFromURL("private:factory/swriter", "_blank", 0, ())
    text = doc.Text
    cursor = text.createTextCursor()
    text.insertString(cursor, "Hello from LibreOffice Writer!", 0)
    doc.storeToURL("file:///path/to/document.odt", ())
    doc.close(True)
```

```python
from odf.opendocument import OpenDocumentText
from odf.text import P, H

doc = OpenDocumentText()
h1 = H(outlinelevel='1', text='Document Title')
doc.text.appendChild(h1)
doc.save("document.odt")
```

## Jebakan

- Dua `soffice` dengan user profile sama saling mengunci; pakai `-env:UserInstallation=file:///tmp/lo-profile-<n>` untuk paralel.
- Konversi DOCX ke PDF bisa menggeser layout; periksa visual, bukan hanya exit code.
- Font tidak terpasang di server -> fallback font; install/embed dulu sebelum distribusi.
- `--convert-to` tanpa `--outdir` menaruh hasil di cwd dan bisa menimpa file lama.

## Verifikasi

- `soffice --headless --convert-to pdf` exit 0; `pdfinfo` menunjukkan halaman.
- Buka ulang ODT hasil dengan odfpy (`load()`), pastikan paragraf/heading ada.
- Ulangi dengan file yang sengaja rusak; harus error jelas, bukan sukses palsu.

## Sumber

- https://www.libreoffice.org/discover/writer/
- https://help.libreoffice.org/latest/en-US/text/shared/guide/start_parameters.html
- https://github.com/odfpy/odfpy
- https://api.libreoffice.org/docs/openoffice/DevGuide.html
