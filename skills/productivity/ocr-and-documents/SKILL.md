---
name: ocr-and-documents
description: 'Use when extracting text from PDFs and scans.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: productivity
---

# PDF & Document Extraction

## When to Use

- Extract text, tables, metadata, or images from a PDF, EPUB, or scanned document.
- OCR a scanned or image-heavy PDF, including equations or complex layouts (marker-pdf).
- Search across a long PDF, or split/merge pages as part of extraction.

For DOCX: see the `docx` skill (create/edit) or use `python-docx` for structured reads.
For PPTX: see the `powerpoint` skill (full create/read/edit support).
For PDF manipulation (merge, split, forms, watermarks, creation): see the `pdf` skill.
This skill covers **text extraction from PDFs and scanned documents**.

- Bukan untuk: membuat/mengedit DOCX (pakai `docx` di skill `docx`), PPTX (pakai `powerpoint`), atau manipulasi PDF seperti form/tanda air/gabung-pecah (pakai `pdf`).

## Step 0: Dokumen dikirim lewat chat (kasus paling sering)

1. **`read_file(<path>)` dulu** — ia mengekstrak lapisan teks PDF/Office sendiri (hasilnya bertanda
   `extracted_document`) tanpa instalasi apa pun. Jangan meminta user menempelkan isi dokumennya.
2. Kalau lapisan teksnya kosong atau terpotong, baru ekstrak lokal. Urutan paling hemat:
   `pdftotext` (poppler, kalau ada) → `pymupdf` → **`pypdf`**
   (`python3 -m pip install pypdf`, lalu `PdfReader(path).pages` → `extract_text()` per halaman).
   `pypdf` kecil dan cukup untuk PDF berlapis teks — panduan/dokumen biasa tidak perlu `marker-pdf` (~3–5 GB).
3. **Tulis hasil ekstraksi ke berkas teks, lalu cari di berkas itu** (pakai pencarian pola), bukan membuka
   ulang PDF-nya berkali-kali. Pada dokumen panjang (terukur: 118 halaman → ±68 ribu karakter) cara ini yang
   membuat kata kunci penting — nama tombol, pesan galat, alamat surel — ketemu dalam sekali cari, lalu cukup
   baca beberapa puluh baris di sekitar temuan.

## Alur kerja

1. Dokumen dari chat → `read_file(<path>)` dulu; ekstraksi built-in tanpa instalasi.
2. URL → `web_extract` (PDF ke markdown tanpa dependensi lokal).
3. PDF lokal berlapis teks → `pdftotext` → `pymupdf` → `pypdf` (yang tersedia).
4. Scan/gambar/rumus → `python scripts/extract_marker.py --check` lalu `marker-pdf`.
5. Simpan teks ke berkas, cari pola di berkas itu, baca beberapa puluh baris di sekitar temuan.

## Step 1: Remote URL Available?

If the document has a URL, **always try `web_extract` first**:

```
web_extract(urls=["https://arxiv.org/pdf/2402.03300"])
web_extract(urls=["https://example.com/report.pdf"])
```

This handles PDF-to-markdown conversion via Firecrawl with no local dependencies.

Only use local extraction when: the file is local, web_extract fails, or you need batch processing.

## Step 2: Choose Local Extractor

| Feature | pymupdf (~25MB) | marker-pdf (~3-5GB) |
|---------|-----------------|---------------------|
| **Text-based PDF** | ✅ | ✅ |
| **Scanned PDF (OCR)** | ❌ | ✅ (90+ languages) |
| **Tables** | ✅ (basic) | ✅ (high accuracy) |
| **Equations / LaTeX** | ❌ | ✅ |
| **Code blocks** | ❌ | ✅ |
| **Forms** | ❌ | ✅ |
| **Headers/footers removal** | ❌ | ✅ |
| **Reading order detection** | ❌ | ✅ |
| **Images extraction** | ✅ (embedded) | ✅ (with context) |
| **Images → text (OCR)** | ❌ | ✅ |
| **EPUB** | ✅ | ✅ |
| **Markdown output** | ✅ (via pymupdf4llm) | ✅ (native, higher quality) |
| **Install size** | ~25MB | ~3-5GB (PyTorch + models) |
| **Speed** | Instant | ~1-14s/page (CPU), ~0.2s/page (GPU) |

**Decision**: Use pymupdf unless you need OCR, equations, forms, or complex layout analysis.

If the user needs marker capabilities but the system lacks ~5GB free disk:
> "This document needs OCR/advanced extraction (marker-pdf), which requires ~5GB for PyTorch and models. Your system has [X]GB free. Options: free up space, provide a URL so I can use web_extract, or I can try pymupdf which works for text-based PDFs but not scanned documents or equations."

---

## pymupdf (lightweight)

```bash
pip install pymupdf pymupdf4llm
```

**Via helper script**:
```bash
python scripts/extract_pymupdf.py document.pdf              # Plain text
python scripts/extract_pymupdf.py document.pdf --markdown    # Markdown
python scripts/extract_pymupdf.py document.pdf --tables      # Tables
python scripts/extract_pymupdf.py document.pdf --images out/ # Extract images
python scripts/extract_pymupdf.py document.pdf --metadata    # Title, author, pages
python scripts/extract_pymupdf.py document.pdf --pages 0-4   # Specific pages
```

**Inline**:
```bash
python3 -c "
import pymupdf
doc = pymupdf.open('document.pdf')
for page in doc:
    print(page.get_text())
"
```

---

## marker-pdf (high-quality OCR)

```bash
# Check disk space first
python scripts/extract_marker.py --check

pip install marker-pdf
```

**Via helper script**:
```bash
python scripts/extract_marker.py document.pdf                # Markdown
python scripts/extract_marker.py document.pdf --json         # JSON with metadata
python scripts/extract_marker.py document.pdf --output_dir out/  # Save images
python scripts/extract_marker.py scanned.pdf                 # Scanned PDF (OCR)
python scripts/extract_marker.py document.pdf --use_llm      # LLM-boosted accuracy
```

**CLI** (installed with marker-pdf):
```bash
marker_single document.pdf --output_dir ./output
marker /path/to/folder --workers 4    # Batch
```

---

## Arxiv Papers

```
# Abstract only (fast)
web_extract(urls=["https://arxiv.org/abs/2402.03300"])

# Full paper
web_extract(urls=["https://arxiv.org/pdf/2402.03300"])

# Search
web_search(query="arxiv GRPO reinforcement learning 2026")
```

## Split, Merge & Search

pymupdf handles these natively — use `execute_code` or inline Python:

```python
# Split: extract pages 1-5 to a new PDF
import pymupdf
doc = pymupdf.open("report.pdf")
new = pymupdf.open()
for i in range(5):
    new.insert_pdf(doc, from_page=i, to_page=i)
new.save("pages_1-5.pdf")
```

```python
# Merge multiple PDFs
import pymupdf
result = pymupdf.open()
for path in ["a.pdf", "b.pdf", "c.pdf"]:
    result.insert_pdf(pymupdf.open(path))
result.save("merged.pdf")
```

```python
# Search for text across all pages
import pymupdf
doc = pymupdf.open("report.pdf")
for i, page in enumerate(doc):
    results = page.search_for("revenue")
    if results:
        print(f"Page {i+1}: {len(results)} match(es)")
        print(page.get_text("text"))
```

No extra dependencies needed — pymupdf covers split, merge, search, and text extraction in one package.

---

## Notes

- `web_extract` is always first choice for URLs
- pymupdf is the safe default — instant, no models, works everywhere
- marker-pdf is for OCR, scanned docs, equations, complex layouts — install only when needed
- Both helper scripts accept `--help` for full usage
- marker-pdf downloads ~2.5GB of models to `~/.cache/huggingface/` on first use
- For Word docs: `pip install python-docx` (better than OCR — parses actual structure)
- For PowerPoint: see the `powerpoint` skill (uses python-pptx)

## Jebakan

- `read_file` bisa mengembalikan teks kosong untuk PDF scan; jangan langsung menyimpulkan dokumen kosong.
- pymupdf tidak melakukan OCR; halaman scan menghasilkan string kosong tanpa error.
- marker-pdf butuh ~3-5 GB (PyTorch + model) dan mengunduh ~2.5 GB ke `~/.cache/huggingface/`; cek `df -h` dulu.
- `python scripts/...` relatif terhadap direktori skill, bukan cwd; jalankan dari path skill atau pakai path penuh.
- `--pages 0-4` berindeks 0; rentang di luar jumlah halaman dilewati diam-diam.
- PDF terenkripsi melempar error saat dibuka; butuh password atau dekripsi dulu.
- Untuk DOCX jangan OCR: `python-docx` membaca struktur asli dan lebih akurat.

## Sumber

- https://pymupdf.readthedocs.io/en/latest/
- https://github.com/datalab-to/marker
- https://pypi.org/project/pypdf/
- https://poppler.freedesktop.org/

## Verifikasi

- Jalankan `scripts/extract_marker.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
